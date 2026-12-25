class_name WorkState
extends OperativeState
## Busy with the hands for a moment, such as tying someone up or throwing something. New orders
## end it.

## Someone who kneels is as hard to see as someone who crouches.
var kneeling := false

var _animation: StringName
var _seconds := 0.0
var _finished: Callable


func stance() -> String:
	return "Busy"


## Calls finished at the end, unless an order comes first.
func start(animation: StringName, seconds: float, finished := Callable()) -> void:
	_animation = animation
	_seconds = seconds
	_finished = finished
	kneeling = animation == &"kneel"
	operative.states.change_to(self)
	if kneeling:
		operative.set_pose(Operative.CROUCHING_HEIGHT, 0.0)


func animate(model: CharacterModel) -> void:
	model.play(_animation)


func physics_update(delta: float) -> void:
	operative.walk(Vector3.ZERO, 0.0, delta)
	_seconds -= delta
	if _seconds <= 0.0:
		operative.states.change_to(operative.ground_state)
		if _finished:
			_finished.call()
