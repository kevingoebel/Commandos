class_name Disguise
extends Ability
## Wearing the uniform of a guard who is down. It fools guards of the same rank or lower, as long
## as the operative behaves like one of them and nobody is on edge. Sabotage takes a moment, and
## whoever sees that is not fooled. Once a guard is found undressed, his kind of uniform is useless.

## Guards who recognise operatives this much faster than usual look at faces, not uniforms.
## That includes guards who are searching or fighting, and every guard during an alarm.
const ON_EDGE := 2.0
const WALKING_TOLERANCE := 1.2
const RUSTLE: AudioStream = preload("res://assets/audio/rustle.tres")

## Files from before there was a second army do not say which uniform it is.
const FIRST_UNIFORM := "res://actors/enemies/sentry/sentry.tres"

## The kind of guard whose uniform it is, if any.
var uniform: EnemyData
## The guards know that someone wears this uniform.
var known := false

var worn: bool:
	get:
		return uniform != null


func _ready() -> void:
	Events.uniform_missed.connect(_on_uniform_missed)


func put_on(operative: Operative, taken: EnemyData) -> void:
	uniform = taken
	known = false
	display_name = "As %s" % uniform.display_name.to_lower()
	operative.model.dress_like(uniform.model)
	operative.stance_changed.emit()
	Sound.play(operative, RUSTLE, 15.0)


## True when this guard's uniform is of more use than what the operative wears now.
func wants(guard: Enemy) -> bool:
	return not worn or known or guard.data.rank > uniform.rank


func fools(operative: Operative, guard: Enemy) -> bool:
	return worn and not known and uniform.rank >= guard.data.rank \
			and operative.states.current == operative.ground_state \
			and not operative.crouching and not operative.carrying \
			and operative.velocity.length() <= operative.data.walk_speed * WALKING_TOLERANCE \
			and guard.perception.sharpness * guard.perception.alertness < ON_EDGE


func save_state() -> Dictionary:
	return {"worn": worn, "uniform": uniform.resource_path if worn else "", "known": known}


func load_state(state: Dictionary, operative: Operative) -> void:
	if state["worn"]:
		put_on(operative, load(state.get("uniform", FIRST_UNIFORM)) as EnemyData)
		if state.get("known", false):
			_expose(operative)


func _on_uniform_missed(kind: EnemyData) -> void:
	if worn and not known and kind == uniform:
		var operative: Operative = get_parent().owner
		_expose(operative)
		operative.notice.emit("They have found him undressed. This uniform fools nobody any more.")


func _expose(operative: Operative) -> void:
	known = true
	display_name = "Uniform known"
	operative.stance_changed.emit()
