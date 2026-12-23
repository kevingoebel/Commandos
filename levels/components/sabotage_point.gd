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
## How far the noise carries, in metres. Zero is silent.
@export var noise := 0.0

var done := false:
	set(value):
		done = value
		set_collision_layer_value(INTERACTABLE_LAYER, not done)
		# The light shows from a distance whether the thing still works.
		($Light as Node3D).visible = not done


func prompt(_operative: Operative) -> String:
	return action


func interact(operative: Operative) -> void:
	done = true
	operative.notice.emit(result)
	if noise > 0.0:
		operative.make_noise(noise)
	MissionManager.set_fact(fact)


func save_state() -> Dictionary:
	return {"done": done}


func load_state(state: Dictionary, _nodes: Dictionary[StringName, Node]) -> void:
	done = state["done"]
