class_name AttackState
extends OperativeState
## Attacking a guard: a silent takedown from outside his view, or a fist fight.

const TAKEDOWN_SECONDS := 1.0
const PUNCH_SECONDS := 0.6
const PUNCH_DAMAGE := 35.0
const FIGHT_NOISE := 5.0
const FIGHT_REACH := 1.8
const BOXING_DISTANCE := 0.8
const GRABBING_DISTANCE := 0.4
const CLOSING_SPEED := 3.0
const PUNCH: AudioStream = preload("res://assets/audio/punch.tres")
const STRUGGLE: AudioStream = preload("res://assets/audio/rustle.tres")

var _victim: Enemy
var _is_takedown := false
var _elapsed := 0.0


func stance() -> String:
	return "Attacking"


func start(victim: Enemy, is_takedown: bool) -> void:
	_victim = victim
	_is_takedown = is_takedown
	_elapsed = 0.0
	operative.states.change_to(self)


func enter() -> void:
	operative.crouching = false
	if _is_takedown:
		_victim.states.change_to(_victim.held_state)
		Sound.play(operative, STRUGGLE, 15.0)


func exit() -> void:
	# The operative was shot before finishing.
	if _is_takedown and not _victim.is_down():
		_victim.point_of_interest = operative.global_position
		_victim.states.change_to(_victim.alert_state)


func animate(model: CharacterModel) -> void:
	model.play(&"takedown" if _is_takedown else &"punch")


## New orders end a fist fight. A takedown is always finished.
func can_be_interrupted() -> bool:
	return not _is_takedown


func physics_update(delta: float) -> void:
	_elapsed += delta
	_close_in(delta)
	var to_victim := _victim.global_position - operative.global_position
	operative.face(Vector3(to_victim.x, 0.0, to_victim.z).normalized(), delta)
	if _is_takedown:
		if _elapsed >= TAKEDOWN_SECONDS:
			_victim.down_state.falls_forward = true
			_victim.health.kill()
			operative.states.change_to(operative.ground_state)
	elif _victim.is_down():
		operative.states.change_to(operative.ground_state)
	elif to_victim.length() > FIGHT_REACH:
		operative.order_interact(_victim.interaction, true)
	elif _elapsed >= PUNCH_SECONDS:
		_elapsed = 0.0
		operative.make_noise(FIGHT_NOISE)
		Sound.play(operative, PUNCH)
		operative.model.replay(&"punch")
		_victim.health.take_damage(PUNCH_DAMAGE, operative.global_position, false)


## Steps up to the victim: right behind them for a takedown, at arm's length for a fight.
func _close_in(delta: float) -> void:
	var spot := _victim.global_position
	if _is_takedown:
		spot -= _victim.global_basis.z * GRABBING_DISTANCE
	else:
		spot += (operative.global_position - spot).normalized() * BOXING_DISTANCE
	var offset := spot - operative.global_position
	offset.y = 0.0
	operative.walk(offset.normalized(), minf(offset.length() / delta, CLOSING_SPEED), delta)
