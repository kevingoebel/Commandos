extends Node
## Checks that the project is configured as documented and that everything in it loads.


func test_uses_jolt_physics() -> void:
	assert(ProjectSettings.get_setting("physics/3d/physics_engine") == "Jolt Physics")


func test_main_scene_instantiates() -> void:
	var path: String = ProjectSettings.get_setting("application/run/main_scene")
	var main: Node = (load(path) as PackedScene).instantiate()
	add_child(main)
	assert(main.has_node("World"))


func test_all_scripts_scenes_and_resources_load() -> void:
	_load_all("res://")


func _load_all(directory: String) -> void:
	for entry: String in ResourceLoader.list_directory(directory):
		var path := directory + entry
		if entry.ends_with("/"):
			_load_all(path)
		elif entry.get_extension() in ["gd", "tscn", "tres"]:
			assert(load(path) != null, "Could not load " + path)
