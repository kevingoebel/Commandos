class_name SabotagePoint
extends Interactable
## Something an operative can put out of action, once. It makes a fact true, and several points
## can share one fact: the radio falls silent without its power, its antenna or itself.

const INTERACTABLE_LAYER := 4

## Shown next to the mouse, such as "Smash the radio".
@export var action := ""
## Shown afterwards, such as "The radio is dead."
@export var result := ""
@export var fact: StringName
## What it looks like, facing the operative who uses it.
@export var model: PackedScene
## Height of the light that shows it still works.
@export var light_height := 1.2
## Heard once, when the thing is put out of action.
@export var sound: AudioStream
## Heard all the time while the thing still works.
@export var hum: AudioStream
## How far the noise carries, in metres. Zero is silent.
@export var noise := 0.0
## How long it takes. A new order ends the work without a result.
@export var seconds := 3.0

var done := false:
	set(value):
		done = value
		set_collision_layer_value(INTERACTABLE_LAYER, not done)
		# The light shows from a distance whether the thing still works.
		($Light as Node3D).visible = not done
		($Hum as AudioStreamPlayer3D).playing = not done


func _ready() -> void:
	if model:
		add_child(model.instantiate())
	($Light as Node3D).position.y = light_height
	var player: AudioStreamPlayer3D = $Hum
	player.stream = hum
	player.play()


func prompt(_operative: Operative) -> String:
	return action


func interact(operative: Operative) -> void:
	operative.work_on(global_position, seconds, _finish.bind(operative))


func _finish(operative: Operative) -> void:
	# A colleague may have been quicker.
	if done:
		return
	done = true
	operative.notice.emit(result)
	Sound.play(self, sound, 25.0 + noise)
	if noise > 0.0:
		operative.make_noise(noise)
	MissionManager.set_fact(fact)


func save_state() -> Dictionary:
	return {"done": done}


func load_state(state: Dictionary, _nodes: Dictionary[StringName, Node]) -> void:
	done = state["done"]
