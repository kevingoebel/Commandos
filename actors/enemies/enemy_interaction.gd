class_name EnemyInteraction
extends Interactable
## What operatives can do with a guard. It depends on their abilities, and on whether the guard
## is down.

const TYING_SECONDS := 1.5

@onready var enemy: Enemy = owner


func prompt(operative: Operative) -> String:
	if _can_be_tied():
		return "Tie up"
	if enemy.is_down():
		return "Take uniform" if _wants_uniform(operative) else "Pick up body"
	return "Talk to guard" if _prefers_talking(operative) else "Attack"


func look_prompt(_operative: Operative) -> String:
	return "Search body" if enemy.is_down() else ""


func look(operative: Operative) -> void:
	operative.searching = enemy.inventory


func focus_point(_operative: Operative) -> Vector3:
	return enemy.global_position + Vector3.UP * (0.4 if enemy.is_down() else 1.0)


func interact(operative: Operative) -> void:
	if operative.carrying:
		operative.notice.emit("My hands are full.")
	elif enemy.is_down():
		_handle_body(operative)
	elif _prefers_talking(operative):
		if enemy.is_fooled_by(operative):
			enemy.talk_to(operative)
		else:
			operative.notice.emit("I need a uniform that fools him, and he must not be on edge.")
	elif operative.has_ability(&"takedown") and not enemy.is_watching(operative):
		operative.attack_state.start(enemy, true)
	elif operative.has_ability(&"melee"):
		operative.attack_state.start(enemy, false)
	else:
		operative.notice.emit("I can't fight him.")


func _can_be_tied() -> bool:
	return enemy.health.condition == Health.Condition.UNCONSCIOUS \
			and not enemy.tied and not enemy.drugged


func _handle_body(operative: Operative) -> void:
	if _can_be_tied():
		# The guard may wake up first, or be found.
		operative.work_on(enemy.global_position, TYING_SECONDS, func() -> void:
			if _can_be_tied():
				enemy.tied = true
				Sound.play(enemy, Operative.RUSTLE, 15.0))
	elif _wants_uniform(operative):
		if enemy.uniform_taken:
			operative.notice.emit("Someone has already taken his uniform.")
		else:
			enemy.lose_uniform()
			(operative.get_ability(&"disguise") as Disguise).put_on(operative, enemy.data)
	elif operative.has_ability(&"carry_bodies"):
		operative.pick_up(enemy)
	else:
		operative.notice.emit("I can't carry him.")


func _wants_uniform(operative: Operative) -> bool:
	var disguise := operative.get_ability(&"disguise") as Disguise
	return disguise != null and disguise.wants(enemy)


## Operatives who can fight never talk.
func _prefers_talking(operative: Operative) -> bool:
	return operative.has_ability(&"distract") and not operative.has_ability(&"melee")


## Keeps the clickable shape where the body is: on its back, or on its belly in front of where
## the guard stood.
func lie_down(on_belly := false) -> void:
	rotation.x = PI / 2.0 if on_belly else -PI / 2.0
	position.y = 0.35


func get_up() -> void:
	rotation.x = 0.0
	position.y = 0.0
