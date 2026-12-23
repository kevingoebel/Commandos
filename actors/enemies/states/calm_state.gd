@abstract
class_name CalmState
extends EnemyState
## Base for the states in which a guard suspects nothing.

const SUSPICION_LIMIT := 0.35


func react() -> bool:
	if super():
		return true
	if enemy.perception.suspicion < SUSPICION_LIMIT:
		return false
	hear(enemy.perception.last_seen)
	return true


func hear(point: Vector3) -> void:
	enemy.point_of_interest = point
	enemy.states.change_to(enemy.suspicious_state)
