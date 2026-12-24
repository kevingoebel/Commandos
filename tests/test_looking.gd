extends "res://tests/house_test.gd"
## Looking through openings, and what the player may know about closed buildings.


func test_looking_through_a_door() -> void:
	await _load_main()
	var door: Door = _house.get_node("GroundFloor/FrontDoor")
	await _look("GroundFloor/FrontDoor")
	assert(_operative.peeking)
	assert(not door.is_open, "Nobody notices")
	# The eye is on the other side of the door, and looks away from it.
	var from_door := _operative.peek_eye.origin - door.global_position
	var to_operative := _operative.global_position - door.global_position
	assert(from_door.dot(to_operative) < 0.0)
	assert(-_operative.peek_eye.basis.z.dot(to_operative) < 0.0)
	assert(_view().visible)
	assert(_is_shown("Roof/Slab"), "The building stays closed")
	_operative.order_move(_operative.global_position)
	await _wait(3)
	assert(not _operative.peeking and not _view().visible)


func test_looking_through_locked_doors_and_windows() -> void:
	await _load_main()
	await _go(HALL)
	await _look("GroundFloor/StoreroomDoor")
	assert(_operative.peeking)
	assert((_house.get_node("GroundFloor/StoreroomDoor") as Door).locked)
	await _go(Vector3(-6, 0, 6))
	await _look("GroundFloor/SouthWindow")
	assert(_operative.peeking)
	assert(_operative.states.current == _operative.ground_state, "Looks without climbing")


func test_looking_up_opens_the_floor_above() -> void:
	await _load_main()
	await _go(HALL)
	assert(not _is_shown("UpperFloor/Floor"))
	var building := _house as Building
	assert(building.hides(BEDROOM))
	_operative.peek(BEDROOM, Vector3.FORWARD)
	await _wait(3)
	assert(not building.hides(BEDROOM) and _is_shown("UpperFloor/Floor"))
	_operative.peeking = false
	await _wait(3)
	assert(building.hides(BEDROOM))


func test_closed_buildings_keep_their_secrets() -> void:
	await _load_main()
	await _go(Vector3(-6, 0, 6))
	assert(Building.is_secret(get_tree(), BEDROOM))
	assert(not Building.is_secret(get_tree(), Vector3(-6, 0, 8)), "Outdoors")
	await _go(HALL)
	await _wait(3)
	assert(not Building.is_secret(get_tree(), HALL))


func test_right_click_looks_and_marks() -> void:
	await _load_main()
	_controller.set_process(false)
	var ground := Vector3(-6, 0, 8)
	_click(MOUSE_BUTTON_RIGHT, ground)
	assert(_controller.marker.visible)
	assert(_controller.marker.global_position.distance_to(ground) < 0.3)
	assert(_controller.marker.view == Perception.View.NOTHING)
	_click(MOUSE_BUTTON_RIGHT, ground)
	assert(not _controller.marker.visible, "The second click removes it")
	# The key waits for a click, and that click is no order.
	var key := InputEventAction.new()
	key.action = &"look"
	key.pressed = true
	get_viewport().push_input(key, true)
	assert(_controller.target_text == "Look at")
	_click(MOUSE_BUTTON_LEFT, ground)
	assert(_controller.marker.visible and _controller.target_text.is_empty())
	assert(_operative.is_idle())
	var door: Node3D = _house.get_node("GroundFloor/FrontDoor")
	_click(MOUSE_BUTTON_RIGHT, door.global_position + Vector3.UP)
	await _until_arrived()
	assert(_operative.peeking)
	_click(MOUSE_BUTTON_RIGHT, ground)
	assert(not _operative.peeking)


func test_throwing_with_the_mouse() -> void:
	await _load_main()
	_controller.set_process(false)
	var cigarettes: ItemData = load("res://inventory/items/cigarettes.tres")
	_operative.inventory.add(cigarettes)
	var at := _operative.global_position + Vector3(2, 0, 0)
	_controller.use_item(cigarettes)
	assert(_controller.target_text == "Throw cigarettes")
	_click(MOUSE_BUTTON_RIGHT, at)
	assert(_controller.target_text.is_empty() and not _controller.marker.visible, "Only cancelled")
	_controller.use_item(cigarettes)
	_click(MOUSE_BUTTON_LEFT, at)
	assert(not _operative.inventory.has(cigarettes))
	var thrown: Pickup = get_tree().get_first_node_in_group(Pickup.DROPPED)
	assert(thrown.global_position.distance_to(at) < 0.5, "Saved where it will land")
	assert(not thrown.is_in_group(Pickup.LURES), "Still flying")
	await _wait(60)
	assert(thrown.is_in_group(Pickup.LURES))
	assert((thrown.get_node("Model") as Node3D).position.length() < 0.01)


func test_highlights_can_be_shown() -> void:
	await _load_main()
	var highlights: Highlights = _main.get_node("UI/HUD").get_node("%Highlights")
	for shown: bool in [true, false]:
		var key := InputEventAction.new()
		key.action = &"highlight"
		key.pressed = true
		get_viewport().push_input(key, true)
		assert(highlights.visible == shown)
		await _wait(3)


func _look(path: String) -> void:
	_operative.order_look(_house.get_node(path) as Interactable, true)
	await _until_arrived()


func _view() -> PeekView:
	return _main.get_node("UI/HUD").get_node("%PeekView")


func _click(button: MouseButton, at: Vector3) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = button
	event.position = _camera.unproject_position(at)
	event.pressed = true
	get_viewport().push_input(event, true)
