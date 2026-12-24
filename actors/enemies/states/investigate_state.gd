class_name InvestigateState
extends EnemyState
## Walking to what was seen or heard, and looking around there.

const LOOK_SECONDS := 4.0

var _looked := 0.0
var _facing := Vector3.ZERO


func enter() -> void:
	super()
	_facing = enemy.global_basis.z
	_go()


func update(delta: float) -> void:
	if enemy.perception.target:
		enemy.point_of_interest = enemy.perception.last_seen
		_go()
	if not enemy.has_arrived():
		enemy.follow_path(enemy.data.walk_speed, delta)
		_facing = enemy.global_basis.z
		return
	_looked += delta
	look_around(enemy, _facing, _looked, delta)
	if _looked >= LOOK_SECONDS:
		enemy.states.change_to(enemy.return_state)


## Turns the head left and right of the given direction.
static func look_around(guard: Enemy, facing: Vector3, seconds: float, delta: float) -> void:
	guard.stand_still(delta)
	guard.face(facing.rotated(Vector3.UP, sin(seconds * 2.0) * 1.2), delta)


func hear(point: Vector3) -> void:
	enemy.point_of_interest = point
	_go()


func sharpness() -> float:
	return 1.5


func indicator() -> String:
	return "?"


func _go() -> void:
	_looked = 0.0
	enemy.go_to(enemy.point_of_interest)


func standing_animation() -> StringName:
	return &"look_around"
