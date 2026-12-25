class_name LuredState
extends CalmState
## Fetching something tempting from the ground, and enjoying it on the spot.

const REACH := 1.2

## Set before entering this state. Empty after loading a saved game, which ends it.
var lure: Pickup

var _item: ItemData
var _enjoyed := 0.0


func enter() -> void:
	super()
	_item = null
	_enjoyed = 0.0
	if lure:
		enemy.go_to(lure.global_position)


func exit() -> void:
	if is_instance_valid(lure):
		lure.wanted_by = null
	lure = null


func update(delta: float) -> void:
	if _item == null:
		_fetch(delta)
		return
	enemy.stand_still(delta)
	_enjoyed += delta
	if _enjoyed < _item.enjoyed_for:
		return
	if _item.sedates:
		enemy.drugged = _item.sleeps_on
		enemy.health.fall_asleep()
	else:
		enemy.states.change_to(enemy.return_state)


## Busy with other things than looking out.
func sharpness() -> float:
	return 0.5


func indicator() -> String:
	return "..." if lure else ""


func standing_animation() -> StringName:
	return &"enjoy" if _item else &"idle"


func _fetch(delta: float) -> void:
	# Someone may have taken it in the meantime.
	if not is_instance_valid(lure) or lure.is_queued_for_deletion():
		enemy.states.change_to(enemy.return_state)
	elif enemy.global_position.distance_to(lure.global_position) <= REACH:
		_item = lure.item
		if not _item.sedates:
			enemy.inventory.add(_item)
		Sound.play(enemy, Pickup.TAKE, 15.0)
		lure.queue_free()
	elif enemy.has_arrived():
		# It lies where nobody can walk. Leave it alone from now on.
		lure.remove_from_group(Pickup.LURES)
		enemy.states.change_to(enemy.return_state)
	else:
		enemy.follow_path(enemy.data.walk_speed, delta)
