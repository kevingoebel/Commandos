class_name DeadState
extends OperativeState
## Out of the game for the rest of the mission.


func stance() -> String:
	return "Dead"


func enter() -> void:
	operative.set_pose(Operative.STANDING_HEIGHT, 0.0)
	operative.lie_down()


func physics_update(delta: float) -> void:
	operative.walk(Vector3.ZERO, 0.0, delta)
