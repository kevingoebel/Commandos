extends "res://tests/house_test.gd"
## Abilities, and every way into the test house other than walking through an open door.

const ROOF := Vector3(2, 6, -1)
const LANDING := Vector3(-2, 3, 0)
const FAR_BANK := Vector3(-16, 0, 6)


func test_ordinary_orders_use_doors_and_stairs() -> void:
	await _load_main()
	_operative.order_move(BEDROOM, true)
	while not _operative.is_idle():
		await get_tree().physics_frame
		assert(_operative.states.current == _operative.ground_state)
	_assert_at(BEDROOM)
	assert((_house.get_node("GroundFloor/FrontDoor") as Door).is_open)


func test_window_leads_into_the_locked_storeroom() -> void:
	await _load_main()
	await _use("GroundFloor/SouthWindow")
	_assert_at(Vector3(3, 0, 0.05))
	assert((_house.get_node("GroundFloor/StoreroomDoor") as Door).locked)
	# And out again on the other side.
	await _use("GroundFloor/NorthWindow")
	_assert_at(Vector3(3, 0, -7.65))


func test_clicking_a_window_from_behind_a_locked_door_goes_around() -> void:
	await _load_main()
	# In the hall, right next to the storeroom wall.
	_operative.global_position = Vector3(0.4, 0, -1)
	await _use("GroundFloor/SouthWindow")
	_assert_at(Vector3(3, 0, 0.05))
	assert((_house.get_node("GroundFloor/FrontDoor") as Door).is_open)


func test_ordinary_orders_use_a_window_when_there_is_no_other_way() -> void:
	await _load_main()
	await _go(STOREROOM)
	_assert_at(STOREROOM)
	assert((_house.get_node("GroundFloor/StoreroomDoor") as Door).locked)


func test_roof_route() -> void:
	await _load_main()
	await _use("GroundFloor/RoofLadder")
	assert(absf(_operative.global_position.y - 6.0) < 0.15, str(_operative.global_position))
	await _use("UpperFloor/HatchLadder")
	await _go(LANDING)
	_assert_at(LANDING)
	assert(not (_house.get_node("GroundFloor/FrontDoor") as Door).is_open)
	assert(not (_house.get_node("GroundFloor/BackDoor") as Door).is_open)


func test_clicking_the_roof_finds_the_ladder() -> void:
	await _load_main()
	await _go(ROOF)
	_assert_at(ROOF)


func test_only_the_green_beret_climbs_walls() -> void:
	await _load_main()
	await _use("GroundFloor/Ivy")
	_assert_at(Vector3(4.06, 3, -3))

	_operative = _second_operative()
	_operative.notice.connect(_notices.append)
	await _use("GroundFloor/Ivy")
	assert(_operative.global_position.y < 0.5)
	assert(_notices == ["I can't climb that."], str(_notices))


func test_everyone_uses_ladders_and_windows() -> void:
	await _load_main()
	_operative = _second_operative()
	await _use("GroundFloor/SouthWindow")
	_assert_at(Vector3(3, 0, 0.05))
	await _go(ROOF)
	_assert_at(ROOF)


func test_only_the_green_beret_swims() -> void:
	await _load_main()
	var stances: Array[String] = []
	_operative.stance_changed.connect(func() -> void: stances.append(_operative.stance()))
	await _go(FAR_BANK)
	_assert_at(FAR_BANK)
	assert(stances == ["Swimming", "Standing"], str(stances))

	_operative = _second_operative()
	await _go(FAR_BANK)
	assert(_operative.global_position.x > -9.0, str(_operative.global_position))


func test_swimming_rules() -> void:
	await _load_main()
	_operative.crouching = true
	await _go(Vector3(-11, 0, 6))
	assert(_operative.states.current == _operative.swim_state)
	var body := (_operative.get_node("CollisionShape3D") as Node3D).global_position.y
	assert(body < -0.3, "The body floats at %s" % body)
	assert(not _operative.crouching)
	_operative.toggle_crouch()
	assert(not _operative.crouching)
	# Picks up something on the far bank straight from the water.
	_operative.order_interact(_main.get_node("World/Level/Navigation/RadioCodes") as Interactable, true)
	await _until_arrived()
	assert(_operative.inventory.items.size() == _operative.data.items.size() + 1)
	_assert_on_ground()


func test_orders_during_a_climb_are_carried_out_afterwards() -> void:
	await _load_main()
	_operative.order_interact(_house.get_node("GroundFloor/RoofLadder") as Interactable, true)
	while _operative.states.current != _operative.traverse_state:
		await get_tree().physics_frame
	await _wait(30)
	await _go(ROOF)
	_assert_at(ROOF)


func test_abilities_come_from_character_data() -> void:
	await _load_main()
	assert(_operative.has_ability(&"climb") and _operative.has_ability(&"swim"))
	assert(not _second_operative().has_ability(&"climb"))
	var buttons: Node = _main.get_node("UI/HUD").get_node("%Abilities")
	var names := buttons.get_children().map(func(button: Button) -> String: return button.text)
	assert(names == ["Climb", "Swim", "Whistle", "Fight", "Takedown", "Carry"], str(names))
	_controller.select(_second_operative())
	assert(buttons.get_child_count() == 0)


func _second_operative() -> Operative:
	return _main.get_node("World/Level/Operatives/SecondOperative")


func _assert_at(point: Vector3) -> void:
	assert(_operative.global_position.distance_to(point) < 0.45,
			"At %s instead of %s" % [_operative.global_position, point])


func _assert_on_ground() -> void:
	assert(_operative.states.current == _operative.ground_state)
	assert(absf(_operative.global_position.y) < 0.15, str(_operative.global_position))
