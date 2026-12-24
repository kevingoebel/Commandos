class_name DeadState
extends OperativeState
## Out of the game for the rest of the mission.


func stance() -> String:
	return "Dead"


func enter() -> void:
	operative.set_pose(Operative.STANDING_HEIGHT, 0.0)


func animate(model: CharacterModel) -> void:
	if model.current() != &"down":
		model.play(&"die")


func physics_update(delta: float) -> void:
	# Drowned operatives drift at the surface instead of sinking out of the level.
	if operative.water_here() == null:
		operative.walk(Vector3.ZERO, 0.0, delta)
