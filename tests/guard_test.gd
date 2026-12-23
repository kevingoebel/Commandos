extends Node
## Shared set-up and helpers for tests that place an operative and a guard in the courtyard.

const POST := Vector3(-14, 0, 14)

var _level: Node3D
var _operative: Operative
var _guard: Enemy


## Places the operative and one guard, who looks along +X by default.
func _start(operative_at: Vector3, guard_at := POST, facing := Vector3.RIGHT) -> void:
	_level = (load("res://levels/test/courtyard.tscn") as PackedScene).instantiate()
	add_child(_level)
	_level.get_node("Operatives/SecondOperative").free()
	_operative = _level.get_node("Operatives/GreenBeret")
	_operative.global_position = operative_at
	_guard = _add_guard(guard_at, facing)
	await _wait(5)


func _add_guard(at: Vector3, facing: Vector3) -> Enemy:
	var guard: Enemy = (load("res://actors/enemies/enemy.tscn") as PackedScene).instantiate()
	guard.position = at
	guard.rotation.y = atan2(facing.x, facing.z)
	_level.add_child(guard)
	return guard


func _state() -> String:
	return _guard.states.current.name


func _wait(physics_frames: int) -> void:
	for i in physics_frames:
		await get_tree().physics_frame


func _until_state(state: String, physics_frames: int) -> void:
	for i in physics_frames:
		if _state() == state:
			return
		await get_tree().physics_frame
	assert(false, "Still %s" % _state())


func _frames_until_recognised() -> int:
	for i in 600:
		if _guard.perception.suspicion >= 1.0:
			return i
		await get_tree().physics_frame
	assert(false, "Never recognised")
	return 0
