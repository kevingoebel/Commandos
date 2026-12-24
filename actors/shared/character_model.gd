class_name CharacterModel
extends Node3D
## Shows an actor: a model from assets/models/characters/, and its animations. All characters
## share one skeleton and use the same animation names. See art_source/characters/.
##
## A model has a "Body" and one or more heads ("Head1", "Head2"). It can also have a "Kit" (belts
## and pouches), a "Helmet", a "Cap" and a "Rifle".

const BLEND_SECONDS := 0.25
## All of these start with the same foot.
const GAITS: Array[StringName] = [&"walk", &"run", &"crouch_walk", &"carry_walk"]
const UNIFORM: Array[String] = ["Body", "Kit", "Helmet"]
const UNDERWEAR: Material = preload("res://assets/materials/underwear.tres")

var _player: AnimationPlayer
var _skeleton: Skeleton3D


## The number decides which of the heads it gets.
func show_model(scene: PackedScene, number := 0) -> void:
	var model := scene.instantiate()
	add_child(model)
	_player = model.get_node("AnimationPlayer")
	_skeleton = model.find_children("*", "Skeleton3D")[0]
	var heads := _skeleton.find_children("Head*")
	for i in heads.size():
		(heads[i] as Node3D).visible = i == number % heads.size()


## Safe to call every frame: an animation that is already running goes on.
func play(animation: StringName, speed := 1.0, blend := BLEND_SECONDS) -> void:
	_player.speed_scale = speed
	if _player.assigned_animation != animation:
		var is_first := _player.assigned_animation.is_empty()
		var step := -1.0
		if animation in GAITS and _player.assigned_animation in GAITS:
			step = _player.current_animation_position / _player.current_animation_length
		_player.play(animation, blend)
		if step >= 0.0:
			_player.seek(step * _player.current_animation_length)
		# People who stand side by side do not move in step.
		if is_first and animation != &"down":
			_player.seek(randf() * _player.current_animation_length)


## Starts from the beginning, also when the same animation was just shown.
func replay(animation: StringName) -> void:
	_player.stop(true)
	_player.play(animation, BLEND_SECONDS / 2.0)


func current() -> StringName:
	return _player.assigned_animation


func is_playing() -> bool:
	return _player.is_playing()


## Leaves only long underwear.
func undress() -> void:
	show_part("Kit", false)
	show_part("Helmet", false)
	(_skeleton.get_node("Body") as MeshInstance3D).set_surface_override_material(0, UNDERWEAR)


## Swaps the clothes for the uniform of another character. The skeletons are the same, so it fits.
func dress_like(scene: PackedScene) -> void:
	var other := scene.instantiate()
	for part in UNIFORM:
		if _skeleton.has_node(part):
			_skeleton.get_node(part).free()
		var worn := other.find_child(part)
		worn.owner = null
		worn.reparent(_skeleton, false)
	other.free()
	show_part("Cap", false)


## Parts are separate meshes, such as "Helmet".
func show_part(part: String, shown: bool) -> void:
	(_skeleton.get_node(part) as Node3D).visible = shown
