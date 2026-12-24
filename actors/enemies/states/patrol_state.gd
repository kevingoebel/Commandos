class_name PatrolState
extends CalmState
## Walking a route, with stops.

## Counts the points visited. See PatrolRoute.point().
var index := 0
var _waited := 0.0


func current_point() -> PatrolPoint:
	return enemy.route.point(index)


func update(delta: float) -> void:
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
