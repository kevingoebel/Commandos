class_name GroundState
extends OperativeState
## Standing, crouching, walking and running.


func stance() -> String:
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

	var speed := operative.ground_speed()
	operative.velocity.x = direction.x * speed
	operative.velocity.z = direction.z * speed
	if not operative.is_on_floor():
		operative.velocity += operative.get_gravity() * delta
	operative.move_and_slide()
	operative.face(direction, delta)
