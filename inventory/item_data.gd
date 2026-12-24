class_name ItemData
extends Resource
## One kind of item. Two references to the same file are the same item, so keys match by file.

@export var display_name := ""
@export_multiline var description := ""
@export var icon: Texture2D
## Becomes true when an operative takes the item, for objectives such as stealing plans.
@export var fact: StringName
## What it looks like on the ground. Without one, it is a sheet of paper.
@export var model: PackedScene

@export_group("Use")
## Health it gives back.
@export var heals := 0.0
## How long a guard enjoys it. Things a guard enjoys can be thrown, and lure guards away.
@export var enjoyed_for := 0.0
## Whoever enjoys it falls asleep.
@export var sedates := false


func can_be_used() -> bool:
	return heals > 0.0 or enjoyed_for > 0.0
