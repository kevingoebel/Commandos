extends Node
## Saves a running game to a file, loads it into a fresh level and compares.

var _main: Node
var _level: Node
var _operative: Operative


func test_the_level_comes_back() -> void:
	await _start()
	_node("Navigation/House/GroundFloor/FrontDoor").call("set_open", true)
	var storeroom: Door = _node("Navigation/House/GroundFloor/StoreroomDoor")
	storeroom.locked = false
	var crate: ItemContainer = _node("Navigation/House/GroundFloor/StoreroomCrate")
	assert(crate.inventory.move_to(_operative.inventory, crate.inventory.items[0]))
	_node("Navigation/RadioCodes").call("interact", _operative)
	_operative.global_position = Vector3(12, 0, -14)
	_operative.crouching = true
	_operative.health.take_damage(30.0, Vector3.ZERO)
	await _wait(5)
	var items := _operative.inventory.items.duplicate()
	assert(items.size() == 2)

	await _save_and_load()
	assert((_node("Navigation/House/GroundFloor/FrontDoor") as Door).is_open)
	storeroom = _node("Navigation/House/GroundFloor/StoreroomDoor")
	assert(not storeroom.locked and not storeroom.is_open)
	assert((storeroom.get_node("NavigationLink3D") as NavigationLink3D).enabled)
	crate = _node("Navigation/House/GroundFloor/StoreroomCrate")
	assert(crate.inventory.items.is_empty())
	assert(not _level.has_node("Navigation/RadioCodes"), "Already taken")
	assert(_operative.inventory.items == items)
	assert(_operative.global_position.distance_to(Vector3(12, 0, -14)) < 0.1)
	assert(_operative.crouching)
	assert(_operative.health.current == 70.0)
	assert(MissionManager.facts == [&"codes_stolen"], str(MissionManager.facts))


func test_guards_come_back() -> void:
	await _start()
	var yard := _guard("YardGuard")
	(yard.states.current as EnemyState).warn(Vector3(8, 0, 12))
	_guard("HouseGuard").patrol_state.index = 2
	_guard("RiverGuard").health.kill()
	_guard("IndoorGuard").health.take_damage(1000.0, Vector3.ZERO, false)
	await _wait(60)
	var yard_at := yard.global_position
	var wakes_in := _guard("IndoorGuard").down_state.wakes_in

	await _save_and_load()
	yard = _guard("YardGuard")
	assert(yard.states.current == yard.search_state, String(yard.states.current.name))
	assert(yard.global_position.distance_to(yard_at) < 1.0)
	await _wait(120)
	assert(yard.global_position.distance_to(yard_at) > 3.0, "Still searching, not stuck")
	assert(_guard("HouseGuard").patrol_state.index >= 2)
	assert(_guard("RiverGuard").health.condition == Health.Condition.DEAD)
	assert(_guard("RiverGuard").is_in_group("bodies"))
	var indoor := _guard("IndoorGuard")
	assert(indoor.health.condition == Health.Condition.UNCONSCIOUS)
	assert(indoor.down_state.wakes_in < wakes_in, "Loading does not start the wait again")


func test_bodies_and_the_alarm_come_back() -> void:
	await _start()
	_guard("YardGuard").health.kill()
	_guard("RiverGuard").health.kill()
	_operative.pick_up(_guard("YardGuard"))
	_node("Navigation/HaystackSouth").call("interact", _operative)
	_operative.pick_up(_guard("RiverGuard"))
	(_node("Alarm") as Alarm).raise(Vector3(-5, 0, -14))
	await _wait(30)

	await _save_and_load()
	var haystack: HidingPlace = _node("Navigation/HaystackSouth")
	assert(haystack.bodies == [_guard("YardGuard")])
	assert(_guard("YardGuard").hidden_away)
	assert(not _guard("YardGuard").is_in_group("bodies"))
	assert(_operative.carrying == _guard("RiverGuard"))
	assert(_operative.stance() == "Carrying a body")
	assert(_guard("RiverGuard").global_position.y > 1.0)
	assert((_node("Alarm") as Alarm).active)
	assert(_guard("HouseGuard").perception.alertness == Alarm.ALERTNESS)
	assert(MissionManager.facts.has(&"alarm_raised"))


func test_a_dead_operative_stays_dead() -> void:
	await _start()
	_operative.health.kill()
	assert(_selected() != _operative)
	var second := _selected().save_id
	await _save_and_load()
	assert(_operative.is_down())
	assert(_operative.states.current == _operative.dead_state)
	assert(_selected().save_id == second)
	assert(MissionManager.status == MissionManager.Status.RUNNING)


func test_saving_is_refused_during_an_attack() -> void:
	await _start()
	var notices: Array[String] = []
	Events.notice.connect(notices.append)
	_operative.attack_state.start(_guard("YardGuard"), true)
	_main.call("quicksave")
	assert(notices == ["You can't save during a climb or an attack."], str(notices))


func test_unusable_files_are_ignored() -> void:
	assert(SaveGame.write({"version": -1, "mission": MissionManager.mission.resource_path}))
	assert(SaveGame.read().is_empty(), "Another version")
	DirAccess.remove_absolute(SaveGame.path)
	assert(SaveGame.read().is_empty(), "No file")


func test_loot_and_tied_guards_come_back() -> void:
	await _start()
	var wine: ItemData = load("res://inventory/items/wine.tres")
	Pickup.drop(_level, wine, Vector3(12, 0, -14))
	var guard := _guard("RiverGuard")
	guard.health.take_damage(1000.0, Vector3.ZERO, false)
	guard.tied = true
	guard.inventory.add(wine)

	await _save_and_load()
	var dropped := get_tree().get_nodes_in_group(Pickup.DROPPED)
	assert(dropped.size() == 1 and (dropped[0] as Pickup).item == wine)
	assert((dropped[0] as Pickup).global_position.distance_to(Vector3(12, 0, -14)) < 0.1)
	guard = _guard("RiverGuard")
	assert(guard.tied and guard.is_down() and guard.inventory.has(wine))


func _save_and_load() -> void:
	_main.call("quicksave")
	var state := SaveGame.read()
	assert(not state.is_empty())
	DirAccess.remove_absolute(SaveGame.path)
	_main.free()
	MissionManager.saved_game = state
	await _start()


func _start() -> void:
	_main = (load("res://core/main.tscn") as PackedScene).instantiate()
	add_child(_main)
	_level = _main.get_node("World/Level")
	_operative = _level.get_node("Operatives/GreenBeret")
	await _wait(10)


func _wait(physics_frames: int) -> void:
	for i in physics_frames:
		await get_tree().physics_frame


func _node(path: String) -> Node:
	return _level.get_node(path)


func _guard(guard_name: String) -> Enemy:
	return _level.get_node("Enemies/" + guard_name)


func _selected() -> Operative:
	return (_main.get_node("PlayerController") as PlayerController).selected
