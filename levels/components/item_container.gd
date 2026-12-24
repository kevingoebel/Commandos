class_name ItemContainer
extends Interactable
## A crate, chest or cupboard that operatives can search. Set its items on the Inventory node.

@export var display_name := "crate"

@onready var inventory: Inventory = $Inventory


func _ready() -> void:
	inventory.title = display_name


func prompt(_operative: Operative) -> String:
	return "Search %s" % display_name


func interact(operative: Operative) -> void:
	operative.searching = inventory


func save_state() -> Dictionary:
	return {"items": inventory.save_state()}


func load_state(state: Dictionary, _nodes: Dictionary[StringName, Node]) -> void:
	inventory.load_state(state["items"])
