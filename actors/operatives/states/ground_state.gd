class_name GroundState
extends OperativeState
## Standing, crouching, walking and running.

const STEP_SECONDS := 0.4
const CARRY_HEIGHT := 1.3

var _until_step := 0.0


func stance() -> String:
	if operative.carrying:
		return "Carrying a body"
	return "Crouching" if operative.crouching else "Standing"


func enter() -> void:
	operative.set_pose(operative.standing_height(), 0.0)


func physics_update(delta: float) -> void:
	if operative.water_here():
		operative.states.change_to(operative.swim_state)
		return
	operative.update_interaction()
	var direction := operative.path_direction()
	# Using an object or following the path can start a climb.
	if operative.states.current != self:
		return

	operative.walk(direction, operative.ground_speed(), delta)
	if operative.carrying:
		operative.carrying.global_transform = \
				operative.global_transform.translated(Vector3.UP * CARRY_HEIGHT)
	operative.face(direction, delta)
	if direction:
		_make_footsteps(delta)


func _make_footsteps(delta: float) -> void:
	_until_step -= delta
	if _until_step <= 0.0:
		_until_step = STEP_SECONDS
		if operative.footstep_noise() > 0.0:
			operative.make_noise(operative.footstep_noise())
