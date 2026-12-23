class_name DownState
extends HelplessState
## Unconscious or dead. Unconscious guards wake up, unless they are carried or hidden.

const UNCONSCIOUS_SECONDS := 60.0
## A guard who is found wakes up sooner, with help from the finder.
const FOUND_SECONDS := 4.0
const WAKE_HEALTH := 50.0

var _wakes_in := 0.0


func enter() -> void:
	super()
	_wakes_in = UNCONSCIOUS_SECONDS
	enemy.lie_down()
	enemy.add_to_group("bodies")


func exit() -> void:
	super()
	enemy.stand_up()
	enemy.remove_from_group("bodies")
	enemy.discovered = false


func update(delta: float) -> void:
	if enemy.carrier or enemy.hidden_away:
		return
	enemy.stand_still(delta)
	if enemy.health.condition != Health.Condition.UNCONSCIOUS:
		return
	_wakes_in -= delta
	if enemy.discovered:
		_wakes_in = minf(_wakes_in, FOUND_SECONDS)
	if _wakes_in <= 0.0:
		enemy.health.wake_up(WAKE_HEALTH)
		enemy.point_of_interest = enemy.global_position
		enemy.states.change_to(enemy.alert_state)
