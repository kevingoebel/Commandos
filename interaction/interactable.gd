@abstract
class_name Interactable
extends StaticBody3D
## Anything an operative can walk up to and use. Extend it, and put it on the
## "interactables" physics layer so the mouse can find it.

## Permanent and unique within a level. Saved games use it, so never change it after release.
@export var save_id: StringName
## Height of the point an operative reaches for.
@export var focus_height := 0.5


## Short text shown next to the mouse, such as "Open door".
@abstract func prompt() -> String


## Called once, when the operative is within reach.
@abstract func interact(operative: Operative) -> void


func focus_point() -> Vector3:
	return global_position + Vector3.UP * focus_height
