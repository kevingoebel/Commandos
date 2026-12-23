class_name ItemContainer
extends Interactable
## A crate, chest or cupboard that operatives can search. Set its items on the Inventory node.

@export var display_name := "crate"

@onready var inventory: Inventory = $Inventory


func prompt() -> String:
	return "Search %s" % display_name


func interact(operative: Operative) -> void:
	operative.searching = self
