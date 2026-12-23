extends Node
## Mouse and keyboard input, sent through the real input path.

var _camera: TacticalCamera
var _controller: PlayerController
var _first: Operative
var _second: Operative


func test_starts_with_first_operative_selected_and_shown() -> void:
	await _load_main()
	assert(_controller.selected == _first)
	assert(_label("NameLabel").text == "Green Beret")


func test_click_on_ground_walks_there() -> void:
	await _load_main()
	var destination := Vector3(-5, 0, 12)
	_click(destination)
	await _wait(180)
	assert(not _first.running)
	assert(_first.global_position.distance_to(destination) < 0.4, "Stopped at %s" % _first.global_position)


func test_double_click_runs() -> void:
	await _load_main()
	_click(Vector3(-5, 0, 12), true)
	assert(_first.running)


func test_click_on_operative_selects_it() -> void:
	await _load_main()
	_click(_second.global_position + Vector3.UP)
	assert(_controller.selected == _second)
	assert(_label("NameLabel").text == "Test operative")
	assert((_second.get_node("SelectionRing") as Node3D).visible)
	assert(not (_first.get_node("SelectionRing") as Node3D).visible)


func test_keys_select_and_crouch() -> void:
	await _load_main()
	_press(KEY_2)
	assert(_controller.selected == _second)
	_press(KEY_C)
	assert(_second.crouching and not _first.crouching)
	assert(_label("StanceLabel").text == "Crouching")
	# There is no sixth operative yet, so the selection stays.
	_press(KEY_6)
	assert(_controller.selected == _second)


func test_camera_stays_inside_bounds() -> void:
	await _load_main()
	Input.action_press("camera_right")
	await _wait(300)
	Input.action_release("camera_right")
	assert(is_equal_approx(_camera.focus.x, _camera.bounds.end.x))


func test_zoom_stays_inside_limits() -> void:
	await _load_main()
	for i in 40:
		_send_button(MOUSE_BUTTON_WHEEL_UP, Vector2(500, 500))
	assert(is_equal_approx(_camera.distance, _camera.min_distance))
	for i in 40:
		_send_button(MOUSE_BUTTON_WHEEL_DOWN, Vector2(500, 500))
	assert(is_equal_approx(_camera.distance, _camera.max_distance))


func test_camera_never_enters_the_building() -> void:
	await _load_main()
	var building := AABB(Vector3(-5, 0, -8), Vector3(10, 7, 8))
	_camera.pitch = deg_to_rad(30)
	# Behind the building, inside it and in front of it.
	for focus_z: float in [-10.0, -4.0, 2.0]:
		_camera.focus_on(Vector3(0, 0, focus_z))
		for zoom: float in [6.0, 9.0, 12.0, 18.0]:
			_camera.distance = zoom
			for i in 60:
				await get_tree().process_frame
				assert(not building.has_point(_camera.global_position),
						"Inside at focus z %s, zoom %s" % [focus_z, zoom])


func test_low_walls_do_not_move_the_camera() -> void:
	await _load_main()
	_camera.focus_on(Vector3(-9, 0, 5))
	await _wait(120)
	assert(absf(_camera.global_position.distance_to(_camera.focus) - _camera.distance) < 0.1)


func _load_main() -> void:
	var main: Node = (load("res://core/main.tscn") as PackedScene).instantiate()
	# These tests rely on the layout of the courtyard, whichever level the main scene shows.
	var world: Node = main.get_node("World")
	world.get_child(0).free()
	world.add_child((load("res://levels/test/courtyard.tscn") as PackedScene).instantiate())
	add_child(main)
	_camera = main.get_node("TacticalCamera")
	_controller = main.get_node("PlayerController")
	_first = main.get_node("World/Courtyard/Operatives/GreenBeret")
	_second = main.get_node("World/Courtyard/Operatives/SecondOperative")
	# Long enough for navigation to be ready and the camera to settle.
	await _wait(90)


func _wait(physics_frames: int) -> void:
	for i in physics_frames:
		await get_tree().physics_frame


func _label(label_name: String) -> Label:
	return get_child(0).get_node("UI/HUD").get_node("%" + label_name)


func _click(world_position: Vector3, double := false) -> void:
	_send_button(MOUSE_BUTTON_LEFT, _camera.unproject_position(world_position), double)


func _send_button(button: MouseButton, at: Vector2, double := false) -> void:
	for pressed: bool in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = button
		event.position = at
		event.pressed = pressed
		event.double_click = double and pressed
		get_viewport().push_input(event, true)


func _press(key: Key) -> void:
	for pressed: bool in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = key
		event.pressed = pressed
		get_viewport().push_input(event, true)
