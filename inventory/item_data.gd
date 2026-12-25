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
## Nobody can wake whoever fell asleep from it.
@export var sleeps_on := false
## How far it can be heard once it has been thrown, a while later. Zero: it makes no noise.
@export var rings := 0.0
## Mixing the two turns them into another item, such as pills and wine.
@export var goes_into: ItemData
@export var makes: ItemData


func can_be_used() -> bool:
	return heals > 0.0 or enjoyed_for > 0.0 or rings > 0.0 or goes_into != null
