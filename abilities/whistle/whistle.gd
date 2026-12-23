extends Ability
## Draws the attention of nearby guards.

@export var radius := 12.0


func activate(operative: Operative) -> void:
	operative.make_noise(radius)
	operative.notice.emit("You whistle.")
