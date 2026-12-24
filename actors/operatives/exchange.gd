class_name Exchange
extends Interactable
## What operatives can do with each other: swap items. It is not on a physics layer, because
## clicking an operative selects them.

@onready var operative: Operative = owner


func prompt(_operative: Operative) -> String:
	return "Select %s" % operative.data.display_name


func look_prompt(_operative: Operative) -> String:
	return "" if operative.is_down() else "Swap items"


func look(other: Operative) -> void:
	other.searching = operative.inventory


func interact(_operative: Operative) -> void:
	pass
