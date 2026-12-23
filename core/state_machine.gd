class_name StateMachine
extends Node
## Runs one of its child states at a time.

signal changed

@export var current: State


func change_to(state: State) -> void:
	if state == current:
		return
	current.exit()
	current = state
	current.enter()
	changed.emit()


func _physics_process(delta: float) -> void:
	current.physics_update(delta)
