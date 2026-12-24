class_name ItemData
extends Resource
## One kind of item. Two references to the same file are the same item, so keys match by file.

@export var display_name := ""
@export_multiline var description := ""
@export var icon: Texture2D
## Becomes true when an operative takes the item, for objectives such as stealing plans.
@export var fact: StringName
