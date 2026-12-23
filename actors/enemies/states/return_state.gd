class_name ReturnState
extends CalmState
## Walking back to the post or route.


func enter() -> void:
	super()
	enemy.go_to(enemy.duty_point())


func update(delta: float) -> void:
	enemy.follow_path(enemy.data.walk_speed, delta)
	if enemy.has_arrived():
		enemy.states.change_to(enemy.duty_state())
