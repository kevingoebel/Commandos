class_name CombatState
extends EnemyState
## Chasing and shooting an operative. A guard who keeps this up long enough raises the alarm.

## Guards keep running this long to where they last saw the operative.
const GIVE_UP_SECONDS := 4.0
## Time for the player to silence the guard.
const ALARM_SECONDS := 4.0
const AIM_SECONDS := 0.6

var _unseen := 0.0
var _until_shot := 0.0


func enter() -> void:
	super()
	_unseen = 0.0
	_until_shot = AIM_SECONDS


func react() -> bool:
	return false


func update(delta: float) -> void:
	if elapsed >= ALARM_SECONDS:
		enemy.raise_alarm(enemy.point_of_interest)
	_until_shot -= delta
	if enemy.perception.target:
		_unseen = 0.0
		enemy.point_of_interest = enemy.perception.last_seen
		if enemy.global_position.distance_to(enemy.point_of_interest) <= enemy.data.weapon.attack_range:
			enemy.stand_still(delta)
			enemy.face_point(enemy.point_of_interest, delta)
			if _until_shot <= 0.0:
				_until_shot = enemy.data.weapon.seconds_between_attacks
				enemy.shoot(enemy.perception.target)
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


func standing_animation() -> StringName:
	# A shot is shown to its end.
	var is_shooting := enemy.model.current() == &"shoot" and enemy.model.is_playing()
	return &"shoot" if is_shooting else &"aim"
