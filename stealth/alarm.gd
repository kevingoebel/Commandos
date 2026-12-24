class_name Alarm
extends Node
## The alarm of a level. It sends every guard to the trouble and keeps them sharp until things
## have been quiet for a while. A level without this node has no alarm.

## How much faster guards recognise operatives during an alarm.
const ALERTNESS := 2.0
const SIREN: AudioStream = preload("res://assets/audio/siren_loop.ogg")

@export var quiet_seconds := 30.0

var save_id := &"alarm"
var active := false

var _quiet_for := 0.0
var _siren := AudioStreamPlayer.new()


func _ready() -> void:
	add_to_group("alarm")
	_siren.stream = SIREN
	_siren.bus = Sound.BUS
	_siren.volume_db = -10.0
	add_child(_siren)


func raise(point: Vector3) -> void:
	_quiet_for = 0.0
	if active:
		return
	_set_active(true)
	for guard: Enemy in get_tree().get_nodes_in_group("enemies"):
		(guard.states.current as EnemyState).warn(point)


func _physics_process(delta: float) -> void:
	if not active:
		return
	_quiet_for += delta
	for guard: Enemy in get_tree().get_nodes_in_group("enemies"):
		if (guard.states.current as EnemyState).is_hostile():
			_quiet_for = 0.0
	if _quiet_for >= quiet_seconds:
		_set_active(false)


func _set_active(value: bool) -> void:
	active = value
	_siren.playing = active
	for guard: Enemy in get_tree().get_nodes_in_group("enemies"):
		guard.perception.alertness = ALERTNESS if active else 1.0
	Events.alarm_changed.emit(active)


func save_state() -> Dictionary:
	return {"active": active, "quiet_for": _quiet_for}


func load_state(state: Dictionary, _nodes: Dictionary[StringName, Node]) -> void:
	_quiet_for = state["quiet_for"]
	if state["active"]:
		_set_active(true)
