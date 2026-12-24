class_name IdleState
extends CalmState
## Standing guard at a fixed post.


func update(delta: float) -> void:
	enemy.stand_still(delta)
	enemy.face(enemy.duty_direction(), delta)


func standing_animation() -> StringName:
	return &"sit" if enemy.sits else super()
