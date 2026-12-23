class_name HeldState
extends HelplessState
## In the grip of an operative.


func update(delta: float) -> void:
	enemy.stand_still(delta)
