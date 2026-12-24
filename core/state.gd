@abstract
class_name State
extends Node
## One behaviour of an actor. Only the active state of a StateMachine runs.


func enter() -> void:
	pass


func exit() -> void:
	pass


## Shows the state on the model. Called every frame.
func animate(_model: CharacterModel) -> void:
	pass


@abstract func physics_update(delta: float) -> void
