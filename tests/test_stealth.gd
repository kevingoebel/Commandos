extends "res://tests/guard_test.gd"
## What guards see, hear and do about it.


func test_guard_recognises_operative_in_view() -> void:
	await _start(Vector3(-6, 0, 14))
	await _wait(120)
	assert(_guard.perception.target == _operative)
	assert(_state() == "Combat", _state())


func test_guard_does_not_see_behind_or_beyond_range() -> void:
	await _start(POST + Vector3(-3, 0, 0))
	await _wait(120)
	assert(_guard.perception.suspicion == 0.0)
	_operative.global_position = POST + Vector3(_guard.data.vision_range + 1.0, 0, 0)
	await _wait(120)
	assert(_guard.perception.suspicion == 0.0)
	assert(_state() == "Idle", _state())


func test_far_part_of_the_cone_misses_crouching_operatives() -> void:
	await _start(POST + Vector3(11, 0, 0))
	_operative.crouching = true
	await _wait(180)
	assert(_guard.perception.suspicion == 0.0)
	_operative.crouching = false
	await _wait(30)
	assert(_guard.perception.suspicion > 0.0)


func test_near_part_of_the_cone_sees_crouching_operatives() -> void:
	await _start(POST + Vector3(4, 0, 0))
	_operative.crouching = true
	await _wait(120)
	assert(_state() == "Combat", _state())


func test_low_wall_hides_only_crouching_operatives() -> void:
	# The low wall runs from x -12 to -6 at z 6. Guard and operative are on opposite sides.
	await _start(Vector3(-9, 0, 5.2), Vector3(-9, 0, 9), Vector3.FORWARD)
	_operative.crouching = true
	await _wait(120)
	assert(_guard.perception.suspicion == 0.0)
	_operative.crouching = false
	await _wait(120)
	assert(_state() == "Combat", _state())


func test_buildings_block_sight() -> void:
	await _start(Vector3(6.5, 0, -4), Vector3(-6.5, 0, -4))
	await _wait(120)
	assert(_guard.perception.suspicion == 0.0)


func test_recognising_takes_longer_at_a_distance() -> void:
	await _start(POST + Vector3(3, 0, 0))
	var near := await _frames_until_recognised()
	_level.free()
	await _start(POST + Vector3(12, 0, 0))
	var far := await _frames_until_recognised()
	assert(far > near * 2, "%d near, %d far" % [near, far])


func test_running_is_heard_and_crouching_is_not() -> void:
	await _start(POST + Vector3(-2, 0, 4))
	_operative.crouching = true
	_operative.order_move(POST + Vector3(-2, 0, -3))
	await _wait(200)
	assert(_state() == "Idle", _state())
	_operative.order_move(POST + Vector3(-2, 0, 4), true)
	await _wait(40)
	# The guard turns around, and may recognise the operative straight away.
	assert(not _guard.states.current is CalmState, _state())


func test_whistle_draws_a_guard_away_and_back() -> void:
	await _start(POST + Vector3(-4, 0, -9))
	var whistled_at := _operative.global_position
	for ability: Ability in _operative.abilities.get_children():
		if ability.id == &"whistle":
			ability.activate(_operative)
	assert(_state() == "Suspicious", _state())
	_operative.global_position = Vector3(14, 0, -14)
	var closest := INF
	for i in 1500:
		await get_tree().physics_frame
		closest = minf(closest, _guard.global_position.distance_to(whistled_at))
		if _state() == "Idle":
			break
	assert(closest < 1.0, "Closest %s" % closest)
	assert(_state() == "Idle", _state())
	await _wait(60)
	assert(_guard.global_position.distance_to(POST) < 0.5)
	assert(_guard.global_basis.z.dot(Vector3.RIGHT) > 0.95, "Looks the way it did before")


func test_walls_muffle_noise() -> void:
	await _start(Vector3(0, 0, -10), Vector3(0, 0, 2), Vector3.BACK)
	Events.noise_made.emit(Vector3(0, 1, -10), 14.0)
	assert(_state() == "Idle", _state())
	Events.noise_made.emit(Vector3(0, 1, 13), 14.0)
	assert(_state() == "Suspicious", _state())


func test_escaping_ends_in_search_and_return() -> void:
	await _start(POST + Vector3(8, 0, 0))
	await _wait(120)
	assert(_state() == "Combat", _state())
	_operative.global_position = Vector3(14, 0, -14)
	var seen: Array[String] = []
	_guard.states.changed.connect(func() -> void: seen.append(_state()))
	await _until_state("Idle", 3600)
	assert(seen == ["Search", "Return", "Idle"], str(seen))
	assert(_guard.global_position.distance_to(POST) < 0.5)


func test_guard_chases() -> void:
	await _start(POST + Vector3(6, 0, 0))
	await _wait(90)
	_operative.order_move(Vector3(14, 0, 14))
	await _wait(300)
	assert(_state() == "Combat", _state())
	assert(_guard.global_position.distance_to(_operative.global_position) < _guard.data.weapon.attack_range + 1.0)


func test_shouting_brings_nearby_guards_only() -> void:
	await _start(POST + Vector3(6, 0, 0))
	var near := _add_guard(POST + Vector3(0, 0, -8), Vector3.LEFT)
	var far := _add_guard(Vector3(14, 0, -14), Vector3.RIGHT)
	await _wait(90)
	assert(not near.states.current is CalmState, String(near.states.current.name))
	assert(far.states.current == far.idle_state)


func test_patrol_visits_every_point_and_resumes() -> void:
	await _start(Vector3(14, 0, -14))
	var route := PatrolRoute.new()
	for position: Vector3 in [Vector3(-14, 0, 12), Vector3(-10, 0, 12), Vector3(-10, 0, 16)]:
		var point := PatrolPoint.new()
		point.position = position
		point.wait_seconds = 0.2
		route.add_child(point)
	_level.add_child(route)
	_guard.route = route
	_guard.states.change_to(_guard.patrol_state)
	assert(await _visits(route))
	Events.noise_made.emit(_guard.global_position + Vector3(0, 0, -3), 8.0)
	assert(_state() == "Suspicious", _state())
	await _until_state("Patrol", 1200)
	assert(await _visits(route))


func test_doors_block_sight_until_opened() -> void:
	await _start(Vector3(14, 0, -14))
	_level.free()
	_level = (load("res://levels/test/house.tscn") as PackedScene).instantiate()
	add_child(_level)
	_operative = _level.get_node("Operatives/GreenBeret")
	_operative.global_position = Vector3(-1.5, 0, 5)
	_level.get_node("Operatives/SecondOperative").free()
	_guard = _add_guard(Vector3(-1.5, 0, -3), Vector3.BACK)
	await _wait(120)
	assert(_guard.perception.suspicion == 0.0)
	(_level.get_node("Navigation/House/GroundFloor/FrontDoor") as Door).set_open(true)
	await _until_state("Combat", 240)


func test_an_empty_post_is_noticed() -> void:
	await _start(Vector3(14, 0, -14))
	var colleague := _add_guard(POST + Vector3(5, 0, 0), Vector3.RIGHT)
	await _wait(2)
	colleague.health.kill()
	# Someone carried him away.
	colleague.hide_away()
	await _until_state("Suspicious", 60)
	await _until_state("Investigate", 200)
	await _until_state("Idle", 1200)
	await _wait(120)
	assert(_state() == "Idle", "He is only missed once")


func test_a_patrol_walks_in_line() -> void:
	await _start(Vector3(14, 0, -14), POST, Vector3.BACK)
	var route := PatrolRoute.new()
	for place: Vector3 in [Vector3(-14, 0, 14), Vector3(14, 0, 14)]:
		var point := PatrolPoint.new()
		point.position = place
		route.add_child(point)
	_level.add_child(route)
	var line: Array[Enemy] = [_guard, _add_guard(POST + Vector3(0, 0, -2), Vector3.BACK), _add_guard(POST + Vector3(0, 0, -4), Vector3.BACK)]
	for i in line.size():
		line[i].route = route
		line[i].leader = line[i - 1] if i else null
		line[i].states.change_to(line[i].patrol_state)
	await _wait(400)
	assert(line[0].global_position.x > -10.0, "The first follows the route")
	for i in [1, 2]:
		var gap := line[i].global_position.distance_to(line[i - 1].global_position)
		assert(gap > 1.0 and gap < 2.5, "%.1f m behind" % gap)
	# Out of sight of the others, so nobody raises the alarm.
	line[1].health.kill()
	line[1].hide_away()
	assert(line[2].guard_ahead() == line[0])
	line[0].health.kill()
	line[0].hide_away()
	assert(line[2].guard_ahead() == null)
	var before := line[2].global_position
	await _wait(300)
	assert(line[2].global_position.distance_to(before) > 5.0, "The last one takes over")


func test_guards_in_the_stealth_level_stay_on_duty() -> void:
	var main: Node = (load("res://core/main.tscn") as PackedScene).instantiate()
	add_child(main)
	var guards := get_tree().get_nodes_in_group("enemies")
	assert(guards.size() == 4)
	# Long enough to walk every route, with the operatives waiting at the start.
	for i in 3000:
		await get_tree().physics_frame
		for guard: Enemy in guards:
			assert(guard.perception.suspicion < 1.0, "%s sees the start" % guard.name)
	for guard: Enemy in guards:
		if guard.route:
			assert(guard.states.current == guard.patrol_state, "%s: %s" % [guard.name, guard.states.current.name])


func _visits(route: PatrolRoute) -> bool:
	for point: PatrolPoint in route.get_children():
		var reached := false
		for i in 900:
			await get_tree().physics_frame
			if _guard.global_position.distance_to(point.global_position) < 0.5:
				reached = true
				break
		if not reached:
			return false
	return true
