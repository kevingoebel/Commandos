class_name Door
extends Interactable
## A hinged door. Operatives open it by clicking it, or by walking through.
##
## The doorway is a gap in the navigation mesh, bridged by a link that is off while the door is
## locked. Bake the navigation mesh again after placing or moving a door.

const OPEN_ANGLE := deg_to_rad(100.0)
const SWING_SECONDS := 0.3
const BREAKING_SECONDS := 3.0
const PICKING_SECONDS := 6.0
const OPEN: AudioStream = preload("res://assets/audio/door_open.ogg")
const CLOSE: AudioStream = preload("res://assets/audio/door_close.ogg")
const LOCKED: AudioStream = preload("res://assets/audio/door_locked.ogg")
const UNLOCK: AudioStream = preload("res://assets/audio/door_unlock.ogg")
const BREAK: AudioStream = preload("res://assets/audio/break_wood.ogg")

## Whoever carries these can open any lock without a sound.
const LOCK_PICKS: ItemData = preload("res://inventory/items/lock_picks.tres")

@export var locked := false
## Item that unlocks the door. Without one, a locked door stays locked.
@export var key: ItemData
## How far the noise carries when someone breaks a lock without the key. Zero: it is too strong.
@export var breaking_noise := 0.0
## Becomes true when the door is opened for the first time.
@export var fact: StringName

var is_open := false

var _swing: Tween

@onready var _hinge: Node3D = $Hinge
@onready var _collision: CollisionShape3D = $CollisionShape3D
@onready var _link: NavigationLink3D = $NavigationLink3D
@onready var _closed_shape := _hinge.transform.affine_inverse() * _collision.transform


func _ready() -> void:
	_link.enabled = not locked


func prompt(operative: Operative) -> String:
	if locked and not _has_key(operative):
		if operative.inventory.has(LOCK_PICKS):
			return "Pick the lock"
		if breaking_noise:
			return "Break the lock (loud)"
	if locked:
		return "Unlock door"
	return "Close door" if is_open else "Open door"


func interact(operative: Operative) -> void:
	if locked:
		if _has_key(operative):
			Sound.play(self, UNLOCK, 15.0)
			operative.notice.emit("Unlocked with the %s." % key.display_name.to_lower())
		elif operative.inventory.has(LOCK_PICKS):
			operative.work_on(global_position, PICKING_SECONDS, _pick_lock)
			return
		elif breaking_noise:
			operative.work_on(global_position, BREAKING_SECONDS, _break_lock.bind(operative))
			return
		else:
			operative.notice.emit("The door is locked.")
			Sound.play(self, LOCKED, 15.0)
			return
		_unlock()
	set_open(not is_open)


func _break_lock(operative: Operative) -> void:
	# A colleague may have had the key.
	if locked:
		Sound.play(self, BREAK, 25.0 + breaking_noise)
		operative.make_noise(breaking_noise)
		_unlock()
		set_open(true)


func _pick_lock() -> void:
	if locked:
		Sound.play(self, UNLOCK, 15.0)
		_unlock()
		set_open(true)


func _unlock() -> void:
	locked = false
	_link.enabled = true


func look_prompt(_operative: Operative) -> String:
	return "Look through"


## Works for locked doors too, through the keyhole.
func look(operative: Operative) -> void:
	var ahead := global_basis.z
	if ahead.dot(global_position - operative.global_position) < 0.0:
		ahead = -ahead
	operative.peek(global_position + ahead * 0.35, ahead)


func _has_key(operative: Operative) -> bool:
	return key != null and operative.inventory.has(key)


func set_open(open: bool) -> void:
	if is_open == open:
		return
	is_open = open
	if fact:
		MissionManager.set_fact(fact)
	Sound.play(self, OPEN if open else CLOSE)
	if _swing:
		_swing.kill()
	_swing = create_tween()
	_swing.tween_method(_set_angle, _hinge.rotation.y, OPEN_ANGLE if open else 0.0, SWING_SECONDS)


func _set_angle(angle: float) -> void:
	_hinge.rotation.y = angle
	_collision.transform = _hinge.transform * _closed_shape


func save_state() -> Dictionary:
	return {"open": is_open, "locked": locked}


func load_state(state: Dictionary, _nodes: Dictionary[StringName, Node]) -> void:
	locked = state["locked"]
	_link.enabled = not locked
	is_open = state["open"]
	_set_angle(OPEN_ANGLE if is_open else 0.0)
