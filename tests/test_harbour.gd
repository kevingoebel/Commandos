extends Node
## The second mission from start to finish: every way in, and every way to silence the guns.

const MISSION := "res://missions/mission_02.tres"

var _main: Node
var _level: Node
var _operative: Operative
var _spy: Operative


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
	var map := _operative.get_world_3d().navigation_map
	for place: Vector3 in places:
		# Without climbing walls or swimming.
		var path := NavigationServer3D.map_get_path(map, _spy.global_position, place, true, 0b101011)
		assert(path[-1].distance_to(place) < 2.0, "%s ends at %s" % [place, path[-1]])


func test_the_mission_can_be_saved() -> void:
	await _start()
	_level.get_node("Navigation/Codebook").call("interact", _spy)
	_level.get_node("Navigation/AmmunitionHoist").call("interact", _operative)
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


func test_guards_stay_on_duty() -> void:
	await _start()
	var guards := get_tree().get_nodes_in_group("enemies")
	assert(guards.size() == 13, str(guards.size()))
	# Every stop of its route that a guard has set out for.
	var seen := {}
	for guard: Enemy in guards:
		seen[guard] = {}
	for i in 7200:
		await get_tree().physics_frame
		for guard: Enemy in guards:
			seen[guard][guard.patrol_state.index % maxi(guard.route.get_child_count(), 1) if guard.route else 0] = true
			assert(guard.perception.suspicion == 0.0, "%s sees the start" % guard.name)
	for guard: Enemy in guards:
		assert(guard.states.current == guard.duty_state(), String(guard.name))
		if guard.route:
			assert(seen[guard].size() == guard.route.get_child_count(), "%s only reaches %s" % [guard.name, seen[guard]])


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
	MissionManager.mission = load(MISSION)
	_main = (load("res://core/main.tscn") as PackedScene).instantiate()
	add_child(_main)
	_level = _main.get_node("World/Level")
	_operative = _level.get_node("Operatives/GreenBeret")
	_spy = _level.get_node("Operatives/Spy")
	if without_guards:
		for guard: Node in get_tree().get_nodes_in_group("enemies"):
			guard.free()
	# Navigation takes longer to be ready in this large level.
	await _wait(30)


func _go(who: Operative, to: Vector3) -> void:
	who.order_move(to, true)
	await _until(who.is_idle)
	assert(who.global_position.distance_to(to) < 0.8, "At %s instead of %s" % [who.global_position, to])


func _until(condition: Callable) -> void:
	for i in 6000:
		await get_tree().physics_frame
		if condition.call():
			return
	assert(false, "Still waiting: Green Beret at %s, Spy at %s, %s" % [_operative.global_position, _spy.global_position, MissionManager.facts])


func _wait(physics_frames: int) -> void:
	for i in physics_frames:
		await get_tree().physics_frame
