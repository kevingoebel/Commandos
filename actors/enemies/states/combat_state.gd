class_name CombatState
extends EnemyState
## Chasing an operative and keeping them in sight.
##
## shortcut: guards close in and aim but do no damage, until weapons and health exist in Phase 5.

## Guards keep running this long to where they last saw the operative.
const GIVE_UP_SECONDS := 4.0

var _unseen := 0.0


func enter() -> void:
	super()
	_unseen = 0.0


func react() -> bool:
	return false


func update(delta: float) -> void:
	if enemy.perception.target:
		_unseen = 0.0
		enemy.point_of_interest = enemy.perception.last_seen
		if enemy.global_position.distance_to(enemy.point_of_interest) <= enemy.data.attack_range:
			enemy.stand_still(delta)
			enemy.face_point(enemy.point_of_interest, delta)
			return
	else:
		_unseen += delta
	enemy.go_to(enemy.point_of_interest)
	enemy.follow_path(enemy.data.run_speed, delta)
	if _unseen > 0.0 and (enemy.has_arrived() or _unseen >= GIVE_UP_SECONDS):
		enemy.states.change_to(enemy.search_state)


func warn(_point: Vector3) -> void:
	pass


func sharpness() -> float:
	return 3.0


func indicator() -> String:
	return "!"


func is_hostile() -> bool:
	return true
