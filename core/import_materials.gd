@tool
extends EditorScenePostImport
## Gives imported models the shared materials: a material named "wood" in Blender becomes
## assets/materials/wood.tres. Names without such a file keep the material from the model.
## Set for every model in the project settings, under Import Defaults.

const FOLDER := "res://assets/materials/"


func _post_import(scene: Node) -> Object:
	for node: Node in scene.find_children("*", "MeshInstance3D", true, false):
		var mesh := (node as MeshInstance3D).mesh
		for i in mesh.get_surface_count():
			var path := FOLDER + mesh.surface_get_material(i).resource_name + ".tres"
			if ResourceLoader.exists(path):
				mesh.surface_set_material(i, load(path))
	return scene
