extends SceneTree
## Takes the pictures of a level that the interface shows: the map from above, and the view behind
## the briefing. Run from the project folder, once for each mission, after changing its level:
##
##     godot --path . --resolution 1600x900 --script art_source/ui/level_pictures.gd -- mission_02

const MAP_PIXELS := 512
## Where the camera looks for the picture behind the briefing: X, Z, distance, and turn in degrees.
const VIEWS := {"mission_01": Vector4(-8, 4, 56, 30), "mission_02": Vector4(-5, 12, 68, 45),
		"mission_03": Vector4(0, -4, 72, 45)}


func _initialize() -> void:
	var mission_name := OS.get_cmdline_user_args()[0]
	var folder := "res://levels/%s/" % mission_name
	var mission: Resource = load("res://missions/%s.tres" % mission_name)
	root.get_node("MissionManager").set("mission", mission)
	var main: Node = (load("res://core/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	(main.get_node("UI") as CanvasLayer).hide()
	var camera: Node3D = main.get_node("TacticalCamera")
	# The game first moves the camera to the operatives.
	await _frames(5)
	var view: Vector4 = VIEWS[mission_name]
	camera.set("focus", Vector3(view.x, 0, view.y))
	camera.set("distance", view.z)
	camera.set("yaw", deg_to_rad(view.w))
	await _frames(90)
	(main.get_node("PlayerController") as Node).process_mode = Node.PROCESS_MODE_DISABLED
	for cone: Node3D in get_nodes_in_group("vision_cones"):
		cone.hide()
	await _frames(3)
	var picture := root.get_texture().get_image()
	picture.save_jpg(folder + "picture.jpg", 0.88)

	for group: String in ["operatives", "enemies", "vision_cones"]:
		for node: Node3D in get_nodes_in_group(group):
			node.hide()
	var area: Rect2 = mission.get("map_area")
	var above := Camera3D.new()
	above.projection = Camera3D.PROJECTION_ORTHOGONAL
	above.size = area.size.y
	above.far = 200.0
	above.rotation.x = -PI / 2.0
	above.position = Vector3(area.get_center().x, 90.0, area.get_center().y)
	main.add_child(above)
	above.make_current()
	main.process_mode = Node.PROCESS_MODE_DISABLED
	await _frames(20)
	var map := root.get_texture().get_image()
	var width := int(map.get_height() * area.size.x / area.size.y)
	map = map.get_region(Rect2i((map.get_width() - width) / 2, 0, width, map.get_height()))
	map.resize(MAP_PIXELS, MAP_PIXELS, Image.INTERPOLATE_LANCZOS)
	map.save_png(folder + "map.png")
	quit()


func _frames(count: int) -> void:
	for i in count:
		await process_frame
	await RenderingServer.frame_post_draw
