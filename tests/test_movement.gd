extends Node
## Operatives follow orders in the courtyard test level.

var _level: Node3D
var _operative: Operative


func test_idle_operative_stays_put() -> void:
	await _load_level()
	var start := _operative.global_position
	await _wait(60)
	assert(_operative.global_position.distance_to(start) < 0.05)


func test_walks_around_the_building() -> void:
	await _load_level()
	var destination := Vector3(0, 0, -12)
	_operative.order_move(destination, true)
	await _wait(900)
	assert(_distance_to(destination) < 0.3, "Stopped at %s" % _operative.global_position)


func test_climbs_the_ramp() -> void:
	await _load_level()
	_operative.global_position = Vector3(5, 0, 9.5)
	_operative.order_move(Vector3(14, 1.5, 9.5), true)
	await _wait(300)
	assert(absf(_operative.global_position.y - 1.5) < 0.15, "Stopped at %s" % _operative.global_position)


func test_stops_when_destination_is_unreachable() -> void:
	await _load_level()
	_operative.order_move(Vector3(-40, 0, 10), true)
	await _wait(480)
	var stopped_at := _operative.global_position
	await _wait(30)
	assert(stopped_at.x < -18.0 and stopped_at.x > -19.5, "Stopped at %s" % stopped_at)
	assert(_operative.global_position.distance_to(stopped_at) < 0.05)


func test_speed_depends_on_gait() -> void:
	await _load_level()
	var data := _operative.data
	assert(absf(await _measure_speed(false, false) - data.walk_speed) < 0.1)
	assert(absf(await _measure_speed(true, false) - data.crouch_speed) < 0.1)
	assert(absf(await _measure_speed(false, true) - data.run_speed) < 0.1)


func test_nobody_starts_or_stops_at_once() -> void:
	await _load_level()
	_operative.global_position = Vector3(-15, 0, 12)
	_operative.order_move(Vector3(-5, 0, 12), true)
	await _wait(3)
	assert(_operative.ground_velocity() < _operative.data.run_speed * 0.3, "Starts at %s" % _operative.ground_velocity())
	var fastest := 0.0
	var last := 0.0
	for i in 300:
		await _wait(1)
		if _operative.is_idle():
			break
		last = _operative.ground_velocity()
		fastest = maxf(fastest, last)
	assert(fastest > _operative.data.run_speed * 0.95, "Never faster than %s" % fastest)
	assert(last < _operative.data.run_speed * 0.4, "Stops at %s" % last)


func test_running_stands_up() -> void:
	await _load_level()
	_operative.crouching = true
	_operative.order_move(Vector3(0, 0, 14), true)
	assert(not _operative.crouching)


func test_crouching_only_changes_one_operative() -> void:
	await _load_level()
	var other: Operative = _level.get_node("Operatives/SecondOperative")
	_operative.crouching = true
	assert(is_equal_approx(_height(_operative), Operative.CROUCHING_HEIGHT))
	assert(is_equal_approx(_height(other), Operative.STANDING_HEIGHT))


func _load_level() -> void:
	_level = (load("res://levels/test/courtyard.tscn") as PackedScene).instantiate()
	add_child(_level)
	_operative = _level.get_node("Operatives/GreenBeret")
	# The navigation map becomes usable a few physics frames after loading.
	await _wait(10)


func _measure_speed(crouching: bool, run: bool) -> float:
	_operative.global_position = Vector3(-15, 0, 12)
	_operative.crouching = crouching
	_operative.order_move(Vector3(15, 0, 14), run)
	# Time to get up to speed.
	await _wait(60)
	var start := _operative.global_position
	await _wait(60)
	return _operative.global_position.distance_to(start)


func _wait(physics_frames: int) -> void:
	for i in physics_frames:
		await get_tree().physics_frame


func _distance_to(point: Vector3) -> float:
	return _operative.global_position.distance_to(point)


func _height(operative: Operative) -> float:
	var shape: CollisionShape3D = operative.get_node("CollisionShape3D")
	return (shape.shape as CapsuleShape3D).height
