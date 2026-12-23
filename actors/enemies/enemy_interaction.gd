class_name EnemyInteraction
extends Interactable
## Lets operatives attack a guard, or pick him up when he is down.

@onready var enemy: Enemy = owner


func prompt() -> String:
	return "Pick up body" if enemy.is_down() else "Attack"


func focus_point(_operative: Operative) -> Vector3:
	return enemy.global_position + Vector3.UP * (0.4 if enemy.is_down() else 1.0)


func interact(operative: Operative) -> void:
	if operative.carrying:
		operative.notice.emit("My hands are full.")
	elif enemy.is_down():
		if operative.has_ability(&"carry_bodies"):
			operative.pick_up(enemy)
		else:
			operative.notice.emit("I can't carry him.")
	elif operative.has_ability(&"takedown") and not enemy.is_watching(operative):
		operative.attack_state.start(enemy, true)
	elif operative.has_ability(&"melee"):
		operative.attack_state.start(enemy, false)
	else:
		operative.notice.emit("I can't fight him.")
