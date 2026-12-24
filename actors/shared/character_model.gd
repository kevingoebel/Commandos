class_name CharacterModel
extends Node3D
## Shows an actor: a model from assets/models/characters/, and its animations. All characters
## share one skeleton and use the same animation names. See art_source/characters/.

const BLEND_SECONDS := 0.2
const CLOTHES: Array[StringName] = [&"clothes", &"trousers"]

var _player: AnimationPlayer
var _skeleton: Skeleton3D


func show_model(scene: PackedScene) -> void:
	var model := scene.instantiate()
	add_child(model)
	_player = model.get_node("AnimationPlayer")
	_skeleton = model.find_children("*", "Skeleton3D")[0]
	# Someone with a cap wears the helmet only in disguise.
	if _skeleton.has_node("Cap"):
		show_part("Helmet", false)


## Safe to call every frame: an animation that is already running goes on.
func play(animation: StringName, speed := 1.0, blend := BLEND_SECONDS) -> void:
	_player.speed_scale = speed
	if _player.assigned_animation != animation:
		_player.play(animation, blend)


## Starts from the beginning, also when the same animation was just shown.
func replay(animation: StringName) -> void:
	_player.stop(true)
	_player.play(animation, BLEND_SECONDS / 2.0)


func current() -> StringName:
	return _player.assigned_animation


func is_playing() -> bool:
	return _player.is_playing()


func recolour_clothes(colour: Color) -> void:
	var body: MeshInstance3D = _skeleton.get_node("Body")
	for i in body.mesh.get_surface_count():
		var material := body.mesh.surface_get_material(i) as StandardMaterial3D
		if material.resource_name in CLOTHES:
			material = material.duplicate()
			material.albedo_color = colour
			body.set_surface_override_material(i, material)


## Swaps the clothes and the hat for those of another character. The skeletons are the same, so
## its helmet fits.
func dress_like(scene: PackedScene) -> void:
	var other := scene.instantiate()
	var body := (other.find_child("Body") as MeshInstance3D).mesh
	for i in body.get_surface_count():
		var material := body.surface_get_material(i) as StandardMaterial3D
		if material.resource_name == CLOTHES[0]:
			recolour_clothes(material.albedo_color)
	(_skeleton.get_node("Helmet") as MeshInstance3D).mesh = (other.find_child("Helmet") as MeshInstance3D).mesh
	other.free()
	show_part("Cap", false)
	show_part("Helmet", true)


## Parts are separate meshes, such as "Helmet".
func show_part(part: String, shown: bool) -> void:
	(_skeleton.get_node(part) as Node3D).visible = shown
