class_name CharacterData
extends Resource
## Everything that makes one operative different from another.

## Permanent and unique. Saved games use it, so never change it after release.
@export var id: StringName
@export var display_name := ""
@export var model: PackedScene
@export var portrait: Texture2D
## Stands for what this operative is best at.
@export var emblem: Texture2D

## What they carry at the start of a mission.
@export var items: Array[ItemData] = []
## Becomes true when they die. For people a mission must keep alive.
@export var death_fact: StringName

@export_group("Movement speed (m/s)")
@export var walk_speed := 2.2
@export var run_speed := 5.0
@export var crouch_speed := 1.2
@export var climb_speed := 1.5
@export var swim_speed := 1.3

@export_group("Noise (m)")
## How far footsteps carry. Crouching is silent.
@export var walk_noise := 2.5
@export var run_noise := 9.0

@export_group("Equipment")
@export var inventory_slots := 8

@export_group("Abilities")
@export var abilities: Array[PackedScene] = []
