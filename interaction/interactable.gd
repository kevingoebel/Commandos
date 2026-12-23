@tool
@abstract
class_name Interactable
extends StaticBody3D
## Anything an operative can walk up to and use. Extend it, and put it on the
## "interactables" physics layer so the mouse can find it.

## Permanent and unique within a level. Saved games use it, so never change it after release.
## Leave it empty only for objects that never change, such as ladders.
@export var save_id: StringName
## Height of the point an operative reaches for.
@export var focus_height := 0.5
## How close the operative's chest must be to that point.
@export var reach := 1.5


## Short text shown next to the mouse, such as "Open door". It says what a click will do for
## this operative.
@abstract func prompt(_operative: Operative) -> String


## Called once, when the operative is within reach.
@abstract func interact(operative: Operative) -> void


## The point this operative should reach for. Asked when the order is given, and again and
## again for things that move.
func focus_point(_operative: Operative) -> Vector3:
	return global_position + Vector3.UP * focus_height


## What a saved game must remember. Extend both for objects that change.
func save_state() -> Dictionary:
	return {}


## The nodes are everything in the level that can be saved, by save_id.
func load_state(_state: Dictionary, _nodes: Dictionary[StringName, Node]) -> void:
	pass
