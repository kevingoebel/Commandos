@abstract
class_name HelplessState
extends EnemyState
## Base for the states in which a guard notices nothing.


func enter() -> void:
	super()
	enemy.perception.set_enabled(false)


func exit() -> void:
	enemy.perception.set_enabled(true)


func react() -> bool:
	return false


func warn(_point: Vector3) -> void:
	pass
