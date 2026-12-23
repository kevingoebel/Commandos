class_name AttackState
extends OperativeState
## Attacking a guard: a silent takedown from outside his view, or a fist fight.

const TAKEDOWN_SECONDS := 1.0
const PUNCH_SECONDS := 0.6
const PUNCH_DAMAGE := 35.0
const FIGHT_NOISE := 5.0
const FIGHT_REACH := 1.8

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


func exit() -> void:
	# The operative was shot before finishing.
	if _is_takedown and not _victim.is_down():
		_victim.point_of_interest = operative.global_position
		_victim.states.change_to(_victim.alert_state)


## New orders end a fist fight. A takedown is always finished.
func can_be_interrupted() -> bool:
	return not _is_takedown


func physics_update(delta: float) -> void:
	_elapsed += delta
	operative.walk(Vector3.ZERO, 0.0, delta)
	var to_victim := _victim.global_position - operative.global_position
	operative.face(Vector3(to_victim.x, 0.0, to_victim.z).normalized(), delta)
	if _is_takedown:
		if _elapsed >= TAKEDOWN_SECONDS:
			_victim.health.kill()
			operative.states.change_to(operative.ground_state)
	elif _victim.is_down():
		operative.states.change_to(operative.ground_state)
	elif to_victim.length() > FIGHT_REACH:
		operative.order_interact(_victim.interaction, true)
	elif _elapsed >= PUNCH_SECONDS:
		_elapsed = 0.0
		operative.make_noise(FIGHT_NOISE)
		_victim.health.take_damage(PUNCH_DAMAGE, operative.global_position, false)
