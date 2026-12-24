class_name SearchState
extends EnemyState
## Hurrying to the last known position, then checking places around it.

const LOOK_SECONDS := 2.0
const SEARCH_RADIUS := 7.0

var _looked := 0.0
var _facing := Vector3.ZERO


func enter() -> void:
	super()
	_facing = enemy.global_basis.z
	_looked = 0.0
	# The guard must see the operative again before raising a new alert.
	enemy.perception.suspicion = minf(enemy.perception.suspicion, 0.5)
	enemy.go_to(enemy.point_of_interest)


func update(delta: float) -> void:
	if not enemy.has_arrived():
		enemy.follow_path(enemy.data.run_speed, delta)
		_facing = enemy.global_basis.z
		return
	_looked += delta
	InvestigateState.look_around(enemy, _facing, _looked, delta)
	if _looked < LOOK_SECONDS:
		return
	if elapsed >= enemy.data.search_seconds:
		enemy.states.change_to(enemy.return_state)
		return
	_looked = 0.0
	var offset := Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU) * randf_range(3.0, SEARCH_RADIUS)
	enemy.go_to(enemy.point_of_interest + offset)


func hear(point: Vector3) -> void:
	warn(point)


func warn(point: Vector3) -> void:
	elapsed = 0.0
	_looked = 0.0
	enemy.point_of_interest = point
	enemy.go_to(point)


func sharpness() -> float:
	return 3.0


func indicator() -> String:
	return "!"


func standing_animation() -> StringName:
	return &"look_around"
