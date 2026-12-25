class_name PatrolState
extends CalmState
## Walking a route, with stops, or in line behind the guard who leads the way.

## Distance to the guard ahead.
const GAP := 1.7

## Counts the points visited. See PatrolRoute.point().
var index := 0
var _waited := 0.0


func current_point() -> PatrolPoint:
	return enemy.route.point(index)


func update(delta: float) -> void:
	if enemy.guard_ahead():
		_follow(enemy.guard_ahead(), delta)
		return
	var point := current_point()
	enemy.go_to(point.global_position)
	if not enemy.has_arrived():
		enemy.follow_path(enemy.data.walk_speed, delta, point.wait_seconds > 0.0)
		return
	enemy.stand_still(delta)
	if point.wait_seconds > 0.0:
		enemy.face(point.global_basis.z, delta)
	_waited += delta
	if _waited >= point.wait_seconds:
		_waited = 0.0
		index += 1


func _follow(ahead: Enemy, delta: float) -> void:
	index = ahead.patrol_state.index
	var distance := enemy.global_position.distance_to(ahead.global_position)
	if distance <= GAP:
		enemy.stand_still(delta)
		enemy.face(ahead.global_basis.z, delta)
		return
	enemy.go_to(ahead.global_position)
	# A little faster when he falls behind.
	enemy.follow_path(enemy.data.walk_speed * clampf(distance / GAP, 1.0, 1.4), delta, false)
