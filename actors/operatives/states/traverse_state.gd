class_name TraverseState
extends OperativeState
## Crossing a ladder, window or climbable wall. Moves along fixed points and ignores collisions,
## and cannot be interrupted. New orders are carried out afterwards.

var _points: Array[Vector3] = []
var _facing := Vector3.ZERO
var _crouched := false


func stance() -> String:
	return "Climbing"


## Goes straight up to the crossing height, across, and down to the exit.
func start(link: TraversalLink, entry: Vector3, exit_point: Vector3) -> void:
	var crossing_height := maxf(entry.y, exit_point.y) + link.over_height
	_points = [
		entry,
		Vector3(entry.x, crossing_height, entry.z),
		Vector3(exit_point.x, crossing_height, exit_point.z),
		exit_point,
	]
	# Face the wall: towards the exit when going up, and away from it when going down.
	_facing = exit_point - entry if exit_point.y >= entry.y - 0.5 else entry - exit_point
	_facing.y = 0.0
	_crouched = link.over_height > 0.0
	operative.states.change_to(self)


func enter() -> void:
	operative.velocity = Vector3.ZERO
	# Openings are lower than a standing person.
	var height := Operative.CROUCHING_HEIGHT if _crouched else Operative.STANDING_HEIGHT
	operative.set_pose(height, 0.0)


func physics_update(delta: float) -> void:
	operative.face(_facing.normalized(), delta)
	var distance := operative.data.climb_speed * delta
	while not _points.is_empty():
		var gap := operative.global_position.distance_to(_points[0])
		operative.global_position = operative.global_position.move_toward(_points[0], distance)
		if gap > distance:
			break
		distance -= gap
		_points.pop_front()
	if _points.is_empty():
		operative.states.change_to(operative.ground_state)
