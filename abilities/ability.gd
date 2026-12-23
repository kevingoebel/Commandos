class_name Ability
extends Node
## Something only some operatives can do. Add its scene to a character's data to grant it.

@export var id: StringName
@export var display_name := ""
## Routes this ability opens up for pathfinding.
@export_flags_3d_navigation var navigation_layers := 0
