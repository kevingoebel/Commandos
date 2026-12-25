extends MissionTest
## The third mission from start to finish: every way to its goals, and someone to bring home.

const MISSION := "res://missions/mission_03.tres"

var _informant: Operative


func test_win_with_the_key() -> void:
	await _start(true)
	var chest: ItemContainer = _level.get_node("Navigation/KeyChest")
	_spy.order_interact(chest, true)
	await _until(func() -> bool: return _spy.searching == chest.inventory)
	var key: ItemData = load("res://inventory/items/cage_key.tres")
	assert(chest.inventory.has(key))
	chest.inventory.move_to(_spy.inventory, key)
	var noises := _count_noises()
	await _win(["Radio", "BoatEngine"], _spy)
	assert(not noises.has(&"cage"), "The key makes no noise")


func test_win_without_the_key() -> void:
	await _start(true)
	var noises := _count_noises()
	await _win(["JunctionBox", "BoatFuel"], _spy)
	assert(noises.has(&"cage"), "Breaking the lock is loud")


func test_win_by_swimming_to_the_boat() -> void:
	await _start(true)
	await _win(["BoatPropeller", "Radio"], _operative)


func test_the_informant_joins_the_team() -> void:
	await _start(true)
	var controller: PlayerController = _main.get_node("PlayerController")
	var cards := _main.find_child("Cards", true, false)
	assert(not _informant.is_in_group(Operative.TEAM) and cards.get_child_count() == 2)
	controller.select_index(2)
	assert(controller.selected == _operative)
	(_level.get_node("Navigation/CageDoor") as Door).interact(_spy)
	assert(cards.get_child_count() == 2, "Breaking the lock takes a moment")
	await _wait(200)
	assert(cards.get_child_count() == 3)
	controller.select_index(2)
	assert(controller.selected == _informant)
	# Out of the cage and over the bridge.
	await _go(_informant, Vector3(-9, 0, 1))
	await _go(_informant, Vector3(33, 0, 1.4))


func test_the_informant_must_live() -> void:
	await _start(true)
	(_level.get_node("Navigation/CageDoor") as Door).set_open(true)
	_informant.health.kill()
	assert(MissionManager.status == MissionManager.Status.LOST)
	assert(MissionManager.reason.contains("informant"), MissionManager.reason)


func test_guards_leave_the_prisoner_alone() -> void:
	await _start()
	var guard: Enemy = _level.get_node("Enemies/CageGuard")
	guard.global_position = Vector3(-10.5, 0, 2.4)
	guard.rotation.y = -PI / 2.0
	for i in 120:
		await get_tree().physics_frame
		assert(guard.perception.target == null)


func test_a_swimmer_can_land() -> void:
	await _start(true)
	for route: Array in [[Vector3(-36, -1.6, 14), Vector3(-36, 0, 5)], [Vector3(10.8, -1.6, 14), Vector3(10.8, 0, 6)], [Vector3(20, -1.6, -33), Vector3(11, 0, -33)], [Vector3(27, -1.6, 10), Vector3(36, 0, 10)]]:
		_operative.global_position = route[0]
		_operative.states.change_to(_operative.swim_state)
		await _wait(5)
		var from := _operative.global_position
		_operative.order_move(route[1], true)
		var strayed := 0.0
		while not _operative.is_idle():
			await get_tree().physics_frame
			strayed = maxf(strayed, _operative.global_position.distance_to(from))
		assert(strayed < 12.0, "%.0f m away on the way to %s" % [strayed, route[1]])
		assert(_operative.global_position.distance_to(route[1]) < 0.8, str(_operative.global_position))


func test_undergrowth_hides_who_crouches() -> void:
	await _start()
	var guard: Enemy = _level.get_node("Enemies/WestGuard")
	var patch: Node3D = _level.get_node("Navigation/Undergrowth")
	_operative.global_position = patch.global_position
	guard.global_position = patch.global_position + Vector3(4.5, 0, 0)
	guard.states.change_to(guard.idle_state)
	guard.set_physics_process(false)
	guard.look_at(patch.global_position, Vector3.UP, true)
	_operative.toggle_crouch()
	assert(guard.perception.visible_point(_operative) == Vector3.INF)
	await _wait(60)
	assert(guard.perception.target == null)
	_operative.toggle_crouch()
	assert(guard.perception.visible_point(_operative) != Vector3.INF, "Standing up shows the head")


func test_every_place_on_foot() -> void:
	await _start(true)
	# Towers, the hut, the shack, the jetty, hiding places and the way out.
	var places: Array[Vector3] = [Vector3(-19, 5, 0.4), Vector3(6.4, 5, -32.1), Vector3(-10, 1.6, -15), Vector3(12, 0, -26), Vector3(-4, 0, 21), Vector3(-10.6, 0, 2.4), Vector3(41, 0, -4.2)]
	for hiding_place: Node in _level.find_children("*", "HidingPlace", true, false):
		places.append((hiding_place as Interactable).focus_point(_spy))
	assert(places.size() == 10, str(places.size()))
	_check_walks(places)
	# Climbing the hut's ladder ends the disguise, so its stairs must lead to both ends of the verandah.
	for place: Vector3 in [Vector3(-6.4, 1.7, -14), Vector3(-6.4, 1.7, -18.5), Vector3(-10, 1.7, -15)]:
		var path := NavigationServer3D.map_get_path(_spy.get_world_3d().navigation_map, _spy.global_position, place, true, 0b001011)
		assert(path[-1].distance_to(place) < 0.5, "%s by the stairs ends at %s" % [place, path[-1]])


func test_the_mission_can_be_saved() -> void:
	await _start()
	(_level.get_node("Navigation/CageDoor") as Door).set_open(true)
	(_spy.get_ability(&"disguise") as Disguise).put_on(_spy, (_level.get_node("Enemies/YardGuard") as Enemy).data)
	_informant.global_position = Vector3(-36, 0, -8)
	await _wait(30)
	_main.call("quicksave")
	var state := SaveGame.read()
	assert(not state.is_empty())
	DirAccess.remove_absolute(SaveGame.path)
	_main.free()
	MissionManager.saved_game = state
	await _start()
	assert(_informant.is_in_group(Operative.TEAM))
	assert(_informant.global_position.distance_to(Vector3(-36, 0, -8)) < 0.5, str(_informant.global_position))
	assert(_main.find_child("Cards", true, false).get_child_count() == 3)
	assert((_level.get_node("Navigation/CageDoor") as Door).is_open)
	var disguise: Disguise = _spy.get_ability(&"disguise")
	assert(disguise.uniform.display_name == "Camp guard")


func test_guards_stay_on_duty() -> void:
	await _start()
	await _watch_guards(15)


## Someone does the sabotage, then everyone meets at the cage and leaves.
func _win(points: Array[String], saboteur: Operative) -> void:
	for point_name: String in points:
		var point: SabotagePoint = _level.get_node("Navigation/" + point_name)
		saboteur.order_interact(point, true)
		await _until(func() -> bool: return point.done)
	assert(MissionManager.facts.has(&"radio_tapped") and MissionManager.facts.has(&"boat_sabotaged"))
	_spy.order_interact(_level.get_node("Navigation/CageDoor") as Door, true)
	await _until(func() -> bool: return MissionManager.facts.has(&"informant_freed"))
	assert(MissionManager.status == MissionManager.Status.RUNNING)
	var exit := (_level.get_node("ExtractionZone") as Node3D).global_position
	_spy.order_move(exit, true)
	_operative.order_move(exit + Vector3(1, 0, 0), true)
	await _wait(300)
	assert(MissionManager.status == MissionManager.Status.RUNNING, "Nobody leaves the informant behind")
	_informant.order_move(exit + Vector3(0, 0, 1), true)
	await _until(func() -> bool: return MissionManager.status == MissionManager.Status.WON)


## Remembers whether a loud noise came from the cage.
func _count_noises() -> Dictionary:
	var result := {}
	var cage := (_level.get_node("Navigation/CageDoor") as Node3D).global_position
	Events.noise_made.connect(func(point: Vector3, radius: float) -> void:
		if radius > 9.0 and point.distance_to(cage) < 3.0:
			result[&"cage"] = true)
	return result


func _start(without_guards := false) -> void:
	await _start_mission(MISSION, without_guards)
	_informant = _level.get_node("Operatives/Informant")
