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


func test_ladders_grow_to_their_height() -> void:
	var ladder: Climbable = (load("res://levels/components/ladder.tscn") as PackedScene).instantiate()
	add_child(ladder)
	assert(ladder.get_node("Mesh").get_child_count() == 3)
	ladder.far_end = Vector3(0, 6, -0.8)
	assert(ladder.get_node("Mesh").get_child_count() == 6)
	ladder.free()
