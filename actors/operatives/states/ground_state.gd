class_name GroundState
extends OperativeState
## Standing, crouching, walking and running.

const STEP_SECONDS := 0.4
const CARRY_HEIGHT := 1.3
## Players hear steps from further away than guards do.
const EXTRA_REACH := 12.0

var _until_step := 0.0


func stance() -> String:
	if operative.carrying:
		return "Carrying a body"
	return "Crouching" if operative.crouching else "Standing"


func enter() -> void:
	operative.set_pose(operative.standing_height(), 0.0)


func animate(model: CharacterModel) -> void:
	var speed := operative.ground_velocity()
	var moves := speed > 0.1
	if operative.carrying:
		model.play(&"carry_walk" if moves else &"carry_idle", speed / 1.54 if moves else 1.0)
	elif operative.crouching:
		model.play(&"crouch_walk" if moves else &"crouch_idle", speed / 1.2 if moves else 1.0)
	elif not moves:
		model.play(&"turn" if operative.is_turning() else operative.gesture)
	elif operative.running:
		model.play(&"run", speed / 5.0)
	else:
		model.play(&"walk", speed / 2.2)


func physics_update(delta: float) -> void:
	if operative.water_here():
		operative.states.change_to(operative.swim_state)
		return
	operative.update_search()
	operative.update_interaction()
	var direction := operative.path_direction()
	# Using an object or following the path can start a climb.
	if operative.states.current != self:
		return

	operative.walk(direction, operative.eased(operative.ground_speed(), direction, delta), delta)
	if operative.carrying:
		operative.carrying.global_transform = \
				operative.global_transform.translated(Vector3.UP * CARRY_HEIGHT)
	operative.face(-operative.peek_eye.basis.z if operative.peeking else direction, delta)
	if direction:
		_make_footsteps(delta)


func _make_footsteps(delta: float) -> void:
	_until_step -= delta
	if _until_step <= 0.0:
		_until_step = STEP_SECONDS
		if operative.footstep_noise() > 0.0:
			operative.make_noise(operative.footstep_noise())
			operative.play_footstep(operative.footstep_noise() + EXTRA_REACH)
