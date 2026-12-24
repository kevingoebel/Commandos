class_name SuspiciousState
extends EnemyState
## Something was seen or heard. The guard stops and looks towards it.

const LOOK_SECONDS := 1.5


func update(delta: float) -> void:
	if enemy.perception.target:
		enemy.point_of_interest = enemy.perception.last_seen
	enemy.stand_still(delta)
	enemy.face_point(enemy.point_of_interest, delta)
	if elapsed >= LOOK_SECONDS:
		enemy.states.change_to(enemy.investigate_state)


func hear(point: Vector3) -> void:
	enemy.point_of_interest = point


func indicator() -> String:
	return "?"


func standing_animation() -> StringName:
	return &"look_around"
