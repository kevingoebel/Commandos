class_name Pickup
extends Interactable
## A single item lying in the level.

@export var item: ItemData


func prompt(_operative: Operative) -> String:
	return "Take %s" % item.display_name.to_lower()


func interact(operative: Operative) -> void:
	if operative.inventory.add(item):
		operative.notice.emit("Picked up the %s." % item.display_name.to_lower())
		queue_free()
	else:
		operative.notice.emit("There is no room for the %s." % item.display_name.to_lower())
