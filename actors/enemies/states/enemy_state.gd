@abstract
class_name EnemyState
extends State
## Base for the states of a guard. Every state can recognise an operative, unless it opts out.

## Seconds since this state began.
var elapsed := 0.0

@onready var enemy: Enemy = owner


func enter() -> void:
	elapsed = 0.0
	enemy.perception.sharpness = sharpness()


func physics_update(delta: float) -> void:
	elapsed += delta
	if not react():
		update(delta)


@abstract func update(delta: float) -> void


## Changes state because of what the guard sees. Returns true when it did.
func react() -> bool:
	if enemy.perception.suspicion < 1.0:
		return false
	enemy.point_of_interest = enemy.perception.last_seen
	enemy.states.change_to(enemy.alert_state)
	return true


## A noise was heard.
func hear(_point: Vector3) -> void:
	pass


## Another guard called for help.
func warn(point: Vector3) -> void:
	enemy.point_of_interest = point
	enemy.states.change_to(enemy.search_state)


## How much faster than usual the guard recognises an operative.
func sharpness() -> float:
	return 1.0


## Sign shown above the guard.
func indicator() -> String:
	return ""


func is_hostile() -> bool:
	return false
