class_name SwimState
extends OperativeState
## Swimming at the surface.

## How deep the feet are below the surface.
const DEPTH := 1.2
## Distance from the bank over which an operative wades in and out.
const WADING_DISTANCE := 0.8
## Banks may be this much higher than the water.
const BANK_HEIGHT := 0.25
const STROKE_SECONDS := 1.1
const SPLASH: AudioStream = preload("res://assets/audio/splash.ogg")
const STROKE: AudioStream = preload("res://assets/audio/swim.tres")

var _water: Water
var _until_stroke := 0.0


func stance() -> String:
	return "Swimming"


func enter() -> void:
	operative.velocity = Vector3.ZERO
	operative.crouching = false
	_water = operative.water_here()
	_water.set_wanted("%s swims" % operative.data.id, true)
	_until_stroke = STROKE_SECONDS
	Sound.play(operative, SPLASH)


func animate(model: CharacterModel) -> void:
	model.play(&"swim" if operative.path_direction() else &"tread_water")


func exit() -> void:
	_water.set_wanted("%s swims" % operative.data.id, false)


# shortcut: ignores collisions, so piers and boats in the water need a hole in its navigation mesh
# before they can be used.
func physics_update(delta: float) -> void:
	var water := operative.water_here()
	if water == null:
		operative.global_position.y += BANK_HEIGHT
		operative.states.change_to(operative.ground_state)
		return
	operative.update_interaction()
	var direction := operative.path_direction()
	if operative.states.current != self:
		return
	operative.global_position += direction * operative.data.swim_speed * delta
	operative.global_position.y = water.global_position.y
	operative.face(direction, delta)
	if direction:
		_until_stroke -= delta
	if _until_stroke <= 0.0:
		_until_stroke = STROKE_SECONDS
		Sound.play(operative, STROKE, 15.0)
	var wading := clampf(water.distance_inside(operative.global_position) / WADING_DISTANCE, 0.0, 1.0)
	operative.set_pose(Operative.STANDING_HEIGHT, DEPTH * wading)
