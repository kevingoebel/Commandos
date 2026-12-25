extends MissionTest
## The second mission from start to finish: every way in, and every way to silence the guns.

const MISSION := "res://missions/mission_02.tres"


func test_win_by_jamming_the_gun() -> void:
	await _win_with("GunBreech")


func test_win_by_wrecking_the_hoist() -> void:
	await _win_with("AmmunitionHoist")


func test_win_by_blinding_the_guns() -> void:
	await _win_with("FireControl")


func test_the_ivy_leads_to_the_terrace() -> void:
	await _start(true)
	_operative.global_position = Vector3(-4.0, 0, 21)
	await _go(_operative, Vector3(-2.6, 3.2, 16))
	assert(_operative.global_position.x < -1.0 and _operative.global_position.y > 3.0)


func test_a_swimmer_can_enter_at_every_ladder() -> void:
	await _start(true)
	# From the beach into the sea.
	_operative.global_position = Vector3(9, -1.5, 32)
	await _wait(5)
	_operative.order_move(Vector3(31, -1.6, 14))
	while not _operative.is_idle():
		await get_tree().physics_frame
		assert(_operative.global_position.y < -1.0, "Walking to a ladder instead of swimming")
	assert(_operative.states.current == _operative.swim_state)
	# Then to each ladder, where walking is not an option.
	for route: Array in [[Vector3(21, -1.6, 12), Vector3(16.8, 0, 11.8)], [Vector3(21, -1.6, -21), Vector3(16.8, 0, -20.6)], [Vector3(16, -1.6, -35), Vector3(8.4, 0, -35)], [Vector3(25.5, -1.6, 6), Vector3(26, 0, 3.4)]]:
		_operative.global_position = route[0]
		_operative.states.change_to(_operative.swim_state)
		await _wait(5)
		_operative.order_move(route[1], true)
		var strayed := 0.0
		while not _operative.is_idle():
			await get_tree().physics_frame
			strayed = maxf(strayed, absf(_operative.global_position.z - route[1].z))
		assert(strayed < 3.0, "%.0f m around instead of the ladder" % strayed)
		assert(_operative.global_position.distance_to(route[1]) < 0.8, str(_operative.global_position))


func test_the_pen_opens_for_a_swimmer() -> void:
	await _start(true)
	var pen: Building = _level.get_node("Navigation/SubmarinePen")
	var above := Vector3(17, 7, -38)
	assert(not pen.hides(above))
	_operative.global_position = Vector3(16, -1.6, -40)
	await _wait(10)
	assert(_operative.states.current == _operative.swim_state)
	assert(pen.hides(above), "The roof hides the swimmer")


func test_the_officer_has_the_key_to_the_back_door() -> void:
	await _start()
	var door: Door = _level.get_node("Navigation/SubmarinePen/GroundFloor/NorthDoor")
	assert(door.locked)
	door.interact(_spy)
	assert(door.locked, "Opened without the key")
	var officer: Enemy = _level.get_node("Enemies/OfficerGuard")
	assert(officer.carries.has(door.key))
	_spy.inventory.add(door.key)
	door.interact(_spy)
	assert(not door.locked)


func test_lock_picks_open_the_back_door() -> void:
	await _start(true)
	var door: Door = _level.get_node("Navigation/SubmarinePen/GroundFloor/NorthDoor")
	_spy.inventory.add(Door.LOCK_PICKS)
	_spy.order_interact(door)
	_spy.global_position = door.to_global(Vector3(0, 0, -1))
	await _wait(200)
	assert(door.locked, "It takes a while")
	await _wait(300)
	assert(not door.locked and door.is_open)


func test_wire_cutters_open_the_fence() -> void:
	await _start(true)
	var fence: WireFence = _level.get_node("Navigation/YardFence")
	var outside := fence.to_global(fence.near_end)
	_spy.global_position = outside
	await _wait(5)
	fence.interact(_spy)
	await _wait(300)
	assert(not fence.cut, "Not with bare hands")
	_spy.inventory.add(WireFence.WIRE_CUTTERS)
	fence.interact(_spy)
	await _wait(300)
	assert(fence.cut)
	fence.interact(_spy)
	await _wait(200)
	assert(_spy.global_position.distance_to(fence.to_global(fence.far_end)) < 0.5)
	assert(fence.save_state()["cut"])


func test_the_spy_swims_and_carries() -> void:
	await _start()
	_spy.global_position = Vector3(24, -1.6, 20)
	await _wait(5)
	assert(_spy.states.current == _spy.swim_state)
	var guard: Enemy = _level.get_node("Enemies/WoodsGuard")
	guard.health.kill()
	guard.lose_uniform()
	_spy.global_position = guard.global_position + Vector3(1, 0, 0)
	await _wait(5)
	(_spy.get_ability(&"disguise") as Disguise).put_on(_spy, guard.data)
	guard.interaction.interact(_spy)
	assert(_spy.carrying == guard)


func test_the_dead_stay_at_the_surface() -> void:
	await _start(true)
	_operative.global_position = Vector3(24, -1.6, 20)
	await _wait(5)
	_operative.health.kill()
	await _wait(120)
	assert(_operative.global_position.y > -2.0, str(_operative.global_position))


func test_every_place_on_foot() -> void:
	await _start(true)
	# Hiding places, the tower and the inside of every building.
	var places: Array[Vector3] = [Vector3(-10.4, 5, 5.3), Vector3(-9, 0, -9.5), Vector3(11.5, 0, -18), Vector3(8, 0, -42), Vector3(26, 0, -43.4)]
	for node: Node in _level.find_children("Tarpaulin*", "Interactable", true, false):
		places.append((node as Interactable).focus_point(_spy))
	assert(places.size() == 10, str(places.size()))
	_check_walks(places)


func test_the_mission_can_be_saved() -> void:
	await _start()
	_level.get_node("Navigation/Codebook").call("_take", _spy)
	_level.get_node("Navigation/AmmunitionHoist").call("_finish", _operative)
	_operative.global_position = Vector3(27, -1.6, 20)
	var guard: Enemy = _level.get_node("Enemies/WoodsGuard")
	(guard.states.current as EnemyState).warn(Vector3(-6, 0, 30))
	await _wait(60)
	var facts := MissionManager.facts.duplicate()
	assert(facts.has(&"codebook_stolen") and facts.has(&"guns_silenced"), str(facts))
	assert(_operative.states.current == _operative.swim_state)
	var guard_at := guard.global_position

	_main.call("quicksave")
	var state := SaveGame.read()
	assert(not state.is_empty())
	DirAccess.remove_absolute(SaveGame.path)
	_main.free()
	MissionManager.saved_game = state
	await _start()
	assert(MissionManager.mission.resource_path == MISSION)
	assert(MissionManager.facts == facts, str(MissionManager.facts))
	assert(not _level.has_node("Navigation/Codebook"), "Already taken")
	assert(_operative.states.current == _operative.swim_state)
	assert(_operative.global_position.distance_to(Vector3(27, -1.6, 20)) < 1.0, str(_operative.global_position))
	guard = _level.get_node("Enemies/WoodsGuard")
	assert(guard.states.current == guard.search_state, String(guard.states.current.name))
	assert(guard.global_position.distance_to(guard_at) < 2.0, str(guard.global_position))
	await _wait(180)
	assert(guard.global_position.distance_to(guard_at) > 3.0, "Still searching, not stuck")


func test_cover_hides_from_guards() -> void:
	await _start()
	await _check_cover("CourtyardGuard", ["CrateHeap1", "CrateStack", "CrateSingle", "CrateStack2", "CrateRow"], [],
			["Hazel1", "Hazel2", "HazelWide", "Hawthorn", "Privet"])


func test_guards_stay_on_duty() -> void:
	await _start()
	await _watch_guards(15)


func _win_with(point_name: String) -> void:
	await _start(true)
	var point: SabotagePoint = _level.get_node("Navigation/" + point_name)
	var book: Interactable = _level.get_node("Navigation/Codebook")
	# The Spy can do everything on foot, and the Green Beret helps.
	_spy.order_interact(book, true)
	_operative.order_interact(point, true)
	await _until(func() -> bool: return MissionManager.facts.has(&"codebook_stolen") and point.done)
	assert(MissionManager.facts.has(&"pen_entered") and MissionManager.facts.has(&"guns_silenced"))
	assert(MissionManager.status == MissionManager.Status.RUNNING)
	var boat := (_level.get_node("ExtractionZone") as Node3D).global_position
	_spy.order_move(boat, true)
	_operative.order_move(boat + Vector3(1, 0, 0), true)
	await _until(func() -> bool: return MissionManager.status == MissionManager.Status.WON)


func _start(without_guards := false) -> void:
	await _start_mission(MISSION, without_guards)
