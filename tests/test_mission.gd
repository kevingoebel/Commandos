extends MissionTest
## The first mission from start to finish, without guards in the way.

const MISSION := "res://missions/mission_01.tres"


func test_win_by_smashing_the_radio() -> void:
	await _win_with("Navigation/House/UpperFloor/Radio")


func test_win_by_cutting_the_antenna() -> void:
	await _win_with("Navigation/House/Roof/Antenna")


func test_win_by_wrecking_the_generator() -> void:
	await _win_with("Navigation/Barn/GroundFloor/Generator")


func test_leaving_too_early_does_not_win() -> void:
	await _start(true)
	_operative.global_position = _exit()
	await _wait(5)
	assert(not MissionManager.facts.has(&"escaped"), "Nobody is left behind")
	_spy.global_position = _exit()
	await _wait(5)
	assert(MissionManager.facts.has(&"escaped"))
	assert(MissionManager.status == MissionManager.Status.RUNNING)
	_operative.global_position = Vector3(26, 0, 27)
	await _wait(5)
	assert(not MissionManager.facts.has(&"escaped"))


func test_a_swimmer_reaches_the_far_bank() -> void:
	await _start(true)
	# Closer to the bank they came from, with a bridge further south.
	_operative.global_position = Vector3(-10.6, -0.1, -22)
	await _wait(10)
	_operative.order_move(Vector3(-18, 0, -22))
	for i in 900:
		await get_tree().physics_frame
		assert(_operative.global_position.z < -15.0, "Walking around by the bridge")
		if _operative.is_idle():
			break
	assert(_operative.global_position.x < -17.0, str(_operative.global_position))


func test_stealing_the_codes_through_the_storeroom_window() -> void:
	await _start(true)
	_operative.global_position = Vector3(7, 0, 0)
	var crate: ItemContainer = _level.get_node("Navigation/House/GroundFloor/StoreroomCrate")
	await _use(crate)
	assert(_operative.searching == crate.inventory)
	assert(crate.inventory.move_to(_operative.inventory, crate.inventory.items[0]))
	assert(MissionManager.facts.has(&"codes_stolen"))


func test_cover_hides_from_guards() -> void:
	await _start()
	await _check_cover("YardGuard", ["HedgeStart2", "HedgeSouth2", "HedgeNorth2", "CrateYard", "CrateField", "CrateNorth"],
			["LowWallYard", "LowWallBarn", "LowWallSouth", "LowWallNorth", "LowWallBank"])


func test_the_alarm_fails_only_the_optional_objective() -> void:
	await _start(true)
	(get_tree().get_first_node_in_group("alarm") as Alarm).raise(Vector3.ZERO)
	var quiet: ObjectiveData = MissionManager.mission.objectives[3]
	assert(MissionManager.is_failed(quiet))
	assert(MissionManager.status == MissionManager.Status.RUNNING)
	assert(_objectives_text().contains(quiet.description + " (optional) (failed)"))


func test_a_required_objective_can_fail_the_mission() -> void:
	var objective := ObjectiveData.new()
	objective.fact = &"alarm_raised"
	objective.avoid = true
	MissionManager.mission = MissionData.new()
	MissionManager.mission.objectives = [objective]
	Events.alarm_changed.emit(true)
	assert(MissionManager.status == MissionManager.Status.LOST)


func test_death_opens_the_menu() -> void:
	await _start(true)
	var menu: Control = _main.get_node("UI/MissionMenu")
	_spy.health.kill()
	assert(MissionManager.status == MissionManager.Status.RUNNING)
	_operative.health.kill()
	assert(MissionManager.status == MissionManager.Status.LOST)
	assert(not menu.visible, "First show what happened")
	await _wait(120)
	assert(menu.visible and get_tree().paused)
	assert(not (menu.get_node("%Resume") as Control).visible)
	assert(not (menu.get_node("%Next") as Control).visible)
	get_tree().paused = false


func test_escape_pauses_and_resumes() -> void:
	await _start(true)
	var menu: Control = _main.get_node("UI/MissionMenu")
	_press("pause")
	assert(menu.visible and get_tree().paused)
	assert((menu.get_node("%Resume") as Control).has_focus())
	_press("pause")
	assert(not menu.visible and not get_tree().paused)


func test_guards_stay_on_duty() -> void:
	await _start()
	var guards := get_tree().get_nodes_in_group("enemies")
	assert(guards.size() == 6)
	for i in 3600:
		await get_tree().physics_frame
		for guard: Enemy in guards:
			assert(guard.perception.suspicion == 0.0, "%s sees the start" % guard.name)
	for guard: Enemy in guards:
		assert(guard.states.current == guard.duty_state(), String(guard.name))
		if guard.route:
			assert(guard.patrol_state.index >= 2, "%s is stuck" % guard.name)


func test_nothing_grows_through_the_floors() -> void:
	await _start(true)
	var house := Rect2(-1, -10, 10, 8)
	var barn := Rect2(16.5, 5.5, 7, 5)
	for scatter: Scatter in _level.find_children("*", "Scatter", true, false):
		var places := scatter.choose_places()
		assert(not places.is_empty())
		for patch: Array in places.values():
			for place: Transform3D in patch:
				var spot := Vector2(place.origin.x, place.origin.z)
				assert(not house.has_point(spot) and not barn.has_point(spot), "%s at %s" % [scatter.name, spot])


func test_the_briefing_offers_every_mission() -> void:
	MissionManager.mission = load(MissionManager.FIRST_MISSION)
	var briefing: Node = (load("res://ui/briefing.tscn") as PackedScene).instantiate()
	add_child(briefing)
	var buttons := briefing.get_node("%Missions").get_children()
	var files := Array(DirAccess.get_files_at("res://missions")).filter(
			func(file: String) -> bool: return file.ends_with(".tres"))
	assert(buttons.size() == files.size(), "A mission is missing from the chain of next missions")
	assert((buttons[0] as Button).disabled and not (buttons[1] as Button).disabled)
	briefing.free()


func test_everything_that_changes_has_a_unique_save_id() -> void:
	for path: String in [MISSION, "res://missions/mission_02.tres", "res://missions/mission_03.tres", "res://levels/test/stealth_mission.tres"]:
		var level: Node = (load((load(path) as MissionData).level) as PackedScene).instantiate()
		add_child(level)
		var seen: Array[StringName] = []
		for node: Node in level.find_children("*", "PhysicsBody3D", true, false):
			if node is Actor or node is Interactable \
					and not node is TraversalLink and not node is EnemyInteraction and not node is Exchange:
				var id: StringName = node.get("save_id")
				assert(id and not seen.has(id), "%s: %s" % [path, node.name])
				seen.append(id)
		assert(seen.size() > 10)
		level.free()


func _win_with(point_path: String) -> void:
	await _start(true)
	var point: SabotagePoint = _level.get_node(point_path)
	await _use(point)
	assert(point.done)
	assert(_objectives_text().contains("[s]1. "))
	assert(MissionManager.status == MissionManager.Status.RUNNING)
	_spy.order_move(_exit(), true)
	_operative.order_move(_exit(), true)
	await _until(func() -> bool: return MissionManager.status == MissionManager.Status.WON)


func _start(without_guards := false) -> void:
	await _start_mission(MISSION, without_guards)


func _use(target: Interactable) -> void:
	_operative.order_interact(target, true)
	await _until(_operative.is_idle)


func _exit() -> Vector3:
	return (_level.get_node("ExtractionZone") as Node3D).global_position


func _objectives_text() -> String:
	return (_main.get_node("UI/HUD").get_node("%List") as ObjectiveList).text


func _press(action: StringName) -> void:
	var event := InputEventAction.new()
	event.action = action
	event.pressed = true
	get_viewport().push_input(event)
