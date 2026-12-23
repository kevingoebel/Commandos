class_name CharacterData
extends Resource
## Everything that makes one operative different from another.

@export var display_name := ""

@export_group("Movement speed (m/s)")
@export var walk_speed := 2.2
@export var run_speed := 5.0
@export var crouch_speed := 1.2

@export_group("Equipment")
@export var inventory_slots := 8
