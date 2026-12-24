extends Node
## Checks that the project is configured as documented and that everything in it loads.


func test_uses_jolt_physics() -> void:
	assert(ProjectSettings.get_setting("physics/3d/physics_engine") == "Jolt Physics")


func test_first_screen_opens() -> void:
	var path: String = ProjectSettings.get_setting("application/run/main_scene")
	add_child((load(path) as PackedScene).instantiate())


func test_all_scripts_scenes_and_resources_load() -> void:
	_load_all("res://")


func _load_all(directory: String) -> void:
	for entry: String in ResourceLoader.list_directory(directory):
		var path := directory + entry
		if entry.ends_with("/"):
			_load_all(path)
		elif entry.get_extension() in ["gd", "tscn", "tres"]:
			assert(load(path) != null, "Could not load " + path)


func test_models_use_the_shared_materials() -> void:
	var door := (load("res://assets/models/props/door.glb") as PackedScene).instantiate()
	var mesh := (door.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
	assert(mesh.surface_get_material(0) == load("res://assets/materials/wood_dark.tres"))
	door.free()


## Trees and hiding bushes only have a trunk or a hiding place in their scenes in levels/nature/.
func test_trees_in_reach_are_solid() -> void:
	for path: String in ["mission_01/mission_01", "mission_02/mission_02", "mission_03/mission_03"]:
		var level := (load("res://levels/%s.tscn" % path) as PackedScene).instantiate()
		for thing: Node in level.get_node("Navigation").get_children():
			var model := thing.scene_file_path
			if model.begins_with("res://assets/models/vegetation/"):
				assert(not ResourceLoader.exists("res://levels/nature/%s.tscn" % model.get_file().get_basename()), "%s: %s" % [path, thing.name])
		level.free()


func test_ladders_grow_to_their_height() -> void:
	var ladder: Climbable = (load("res://levels/components/ladder.tscn") as PackedScene).instantiate()
	add_child(ladder)
	assert(ladder.get_node("Mesh").get_child_count() == 3)
	ladder.far_end = Vector3(0, 6, -0.8)
	assert(ladder.get_node("Mesh").get_child_count() == 6)
	ladder.free()


## Without a limit the graphics card draws as fast as it can, which is hot, loud and useless.
func test_frame_rate_is_limited() -> void:
	assert(ProjectSettings.get_setting("application/run/max_fps") == 60)


func test_storeys_hide_and_show() -> void:
	var wall := MeshInstance3D.new()
	var storey := Storey.new()
	storey.add_child(wall)
	add_child(storey)
	storey.update_view(true, Vector3.ZERO)
	assert(wall.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
	storey.update_view(false, Vector3.ZERO)
	assert(wall.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON)
	storey.free()
