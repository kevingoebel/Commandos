class_name Pickup
extends Interactable
## A single item lying in the level.

const TAKE: AudioStream = preload("res://assets/audio/pickup.ogg")

@export var item: ItemData


func prompt(_operative: Operative) -> String:
	return "Take %s" % item.display_name.to_lower()


func interact(operative: Operative) -> void:
	if operative.inventory.add(item):
		Sound.play(self, TAKE, 15.0)
		operative.notice.emit("Picked up the %s." % item.display_name.to_lower())
		queue_free()
	else:
		operative.notice.emit("There is no room for the %s." % item.display_name.to_lower())
