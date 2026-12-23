class_name Ability
extends Node
## Something only some operatives can do. Add its scene to a character's data to grant it.
## Abilities the player triggers extend this script, set an input action and override activate().

@export var id: StringName
@export var display_name := ""
## Routes this ability opens up for pathfinding.
@export_flags_3d_navigation var navigation_layers := 0
## Key that triggers the ability. Empty for abilities that always work, such as swimming.
@export var input_action: StringName


func activate(_operative: Operative) -> void:
	pass
