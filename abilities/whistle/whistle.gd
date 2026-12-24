extends Ability
## Draws the attention of nearby guards.

const WHISTLE: AudioStream = preload("res://assets/audio/whistle.ogg")

@export var radius := 12.0


func activate(operative: Operative) -> void:
	operative.make_noise(radius)
	Sound.play(operative, WHISTLE, 30.0)
	operative.notice.emit("You whistle.")
