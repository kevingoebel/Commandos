class_name PatrolState
extends CalmState
## Walking a route, with stops.

var _index := 0
var _waited := 0.0


func current_point() -> PatrolPoint:
	return enemy.route.point(_index)


func update(delta: float) -> void:
	var point := current_point()
	enemy.go_to(point.global_position)
	if not enemy.has_arrived():
		enemy.follow_path(enemy.data.walk_speed, delta)
		return
	enemy.stand_still(delta)
	if point.wait_seconds > 0.0:
		enemy.face(point.global_basis.z, delta)
	_waited += delta
	if _waited >= point.wait_seconds:
		_waited = 0.0
		_index += 1
