class_name Ability
extends Node
## Something only some operatives can do. Add its scene to a character's data to grant it.
## Abilities the player triggers extend this script, set an input action and override activate().

@export var id: StringName
@export var display_name := ""
@export var icon: Texture2D
## How to use it, for the player.
@export var hint := ""
## Routes this ability opens up for pathfinding.
@export_flags_3d_navigation var navigation_layers := 0
## Key that triggers the ability. Empty for abilities that always work, such as swimming.
@export var input_action: StringName


## Abilities without a key only explain themselves.
func activate(operative: Operative) -> void:
	operative.notice.emit(hint)


## True when this ability keeps the guard from recognising the operative in plain sight.
func fools(_operative: Operative, _guard: Enemy) -> bool:
	return false


## What a saved game must remember. Extend both for abilities that change.
func save_state() -> Dictionary:
	return {}


func load_state(_state: Dictionary, _operative: Operative) -> void:
	pass
