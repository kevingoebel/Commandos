class_name Health
extends Node
## How hurt an actor is, and whether it can still act.

signal changed
## Damage that did not put the actor down. The point is where it came from.
signal hurt(from: Vector3)
signal went_down

enum Condition { ACTIVE, UNCONSCIOUS, DEAD }

@export var maximum := 100.0

var condition := Condition.ACTIVE

@onready var current := maximum


## Damage that is not lethal knocks out instead of killing.
func take_damage(amount: float, from: Vector3, lethal := true) -> void:
	if condition != Condition.ACTIVE:
		return
	current = maxf(current - amount, 0.0)
	changed.emit()
	if current > 0.0:
		hurt.emit(from)
	else:
		_go_down(Condition.DEAD if lethal else Condition.UNCONSCIOUS)


func heal(amount: float) -> void:
	if condition == Condition.ACTIVE:
		current = minf(current + amount, maximum)
		changed.emit()


func fall_asleep() -> void:
	if condition == Condition.ACTIVE:
		_go_down(Condition.UNCONSCIOUS)


func kill() -> void:
	current = 0.0
	changed.emit()
	_go_down(Condition.DEAD)


## Brings an unconscious actor back.
func wake_up(health: float) -> void:
	if condition == Condition.UNCONSCIOUS:
		current = minf(health, maximum)
		condition = Condition.ACTIVE
		changed.emit()


## Puts back a saved condition.
func restore(health: float, saved_condition: Condition) -> void:
	current = health
	changed.emit()
	if saved_condition != Condition.ACTIVE:
		_go_down(saved_condition)


func _go_down(new_condition: Condition) -> void:
	condition = new_condition
	went_down.emit()
