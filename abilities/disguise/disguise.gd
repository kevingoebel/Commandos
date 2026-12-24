class_name Disguise
extends Ability
## Wearing the uniform of a guard who is down. It fools guards as long as the operative behaves
## like one of them, and nobody is on edge.

## Guards who recognise operatives this much faster than usual look at faces, not uniforms.
## That includes guards who are searching or fighting, and every guard during an alarm.
const ON_EDGE := 2.0
const WALKING_TOLERANCE := 1.2
const RUSTLE: AudioStream = preload("res://assets/audio/rustle.tres")

## Files from before there was a second army do not say which uniform it is.
const FIRST_UNIFORM := "res://actors/enemies/sentry/sentry.tres"

## The kind of guard whose uniform it is, if any.
var uniform: EnemyData

var worn: bool:
	get:
		return uniform != null


func put_on(operative: Operative, taken: EnemyData) -> void:
	uniform = taken
	display_name = "In uniform"
	operative.model.dress_like(uniform.model)
	operative.stance_changed.emit()
	Sound.play(operative, RUSTLE, 15.0)


func fools(operative: Operative, guard: Enemy) -> bool:
	return worn and operative.states.current == operative.ground_state \
			and not operative.crouching and not operative.carrying \
			and operative.velocity.length() <= operative.data.walk_speed * WALKING_TOLERANCE \
			and guard.perception.sharpness * guard.perception.alertness < ON_EDGE


func save_state() -> Dictionary:
	return {"worn": worn, "uniform": uniform.resource_path if worn else ""}


func load_state(state: Dictionary, operative: Operative) -> void:
	if state["worn"]:
		put_on(operative, load(state.get("uniform", FIRST_UNIFORM)) as EnemyData)
