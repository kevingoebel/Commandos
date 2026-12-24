class_name AlertState
extends EnemyState
## An operative or a body was found. The guard is startled for a moment and calls for help.
## A dead body raises the alarm.

const REACTION_SECONDS := 0.6

## Set before entering this state because of a body.
var found_body: Enemy


func enter() -> void:
	super()
	Events.guard_shouted.emit(enemy, enemy.point_of_interest)


func exit() -> void:
	found_body = null


func react() -> bool:
	return false


func update(delta: float) -> void:
	if enemy.perception.target:
		enemy.point_of_interest = enemy.perception.last_seen
	enemy.stand_still(delta)
	enemy.face_point(enemy.point_of_interest, delta)
	if elapsed >= REACTION_SECONDS:
		if found_body and found_body.health.condition == Health.Condition.DEAD:
			enemy.raise_alarm(found_body.global_position)
		enemy.states.change_to(enemy.combat_state if enemy.perception.target else enemy.search_state)


func warn(_point: Vector3) -> void:
	pass


func sharpness() -> float:
	return 3.0


func indicator() -> String:
	return "!"


func is_hostile() -> bool:
	return true


func standing_animation() -> StringName:
	return &"aim"
