extends Node
## Doors, containers, items and storey hiding in the two-storey test house.

const HALL := Vector3(-1, 0, -2)
const STOREROOM := Vector3(3, 0, -1)
const BEDROOM := Vector3(3, 3, -4)
const KEY: ItemData = preload("res://inventory/items/storeroom_key.tres")
const ROSTER: ItemData = preload("res://inventory/items/guard_roster.tres")
const MANIFEST: ItemData = preload("res://inventory/items/supply_manifest.tres")

var _main: Node
var _house: Node3D
var _camera: TacticalCamera
var _controller: PlayerController
var _operative: Operative
var _notices: Array[String] = []


func test_searching_the_whole_house() -> void:
	await _load_main()
	# The storeroom is locked and the key is upstairs.
	await _use("GroundFloor/StoreroomDoor")
	assert(_notices == ["The door is locked."], str(_notices))
	await _use("UpperFloor/BedroomChest")
	_press_item_button("Storeroom key")
	assert(_operative.inventory.has(KEY))
	await _use("GroundFloor/StoreroomDoor")
	await _use("GroundFloor/StoreroomCrate")
	_press_item_button("Supply manifest")
	assert(_operative.inventory.has(MANIFEST))
	await _use("UpperFloor/GuardRoster")
	assert(_operative.inventory.has(ROSTER))
	assert(not _house.has_node("UpperFloor/GuardRoster"))


func test_walking_through_opens_the_door() -> void:
	await _load_main()
	var door: Door = _house.get_node("GroundFloor/FrontDoor")
	assert(not door.is_open)
	await _go(HALL)
	assert(door.is_open)
	assert(_operative.global_position.distance_to(HALL) < 0.4, str(_operative.global_position))


func test_locked_door_keeps_operatives_out() -> void:
	await _load_main()
	await _go(STOREROOM)
	assert(_operative.global_position.distance_to(STOREROOM) > 1.0)
	_operative.inventory.add(KEY)
	await _use("GroundFloor/StoreroomDoor")
	await _go(STOREROOM)
	assert(_operative.global_position.distance_to(STOREROOM) < 0.4, str(_operative.global_position))


func test_door_closes_again() -> void:
	await _load_main()
	var door: Door = _house.get_node("GroundFloor/FrontDoor")
	var closed_shape := (door.get_node("CollisionShape3D") as Node3D).global_position
	await _use("GroundFloor/FrontDoor")
	assert(door.is_open)
	assert((door.get_node("CollisionShape3D") as Node3D).global_position.distance_to(closed_shape) > 0.5)
	await _use("GroundFloor/FrontDoor")
	assert(not door.is_open)
	assert((door.get_node("CollisionShape3D") as Node3D).global_position.distance_to(closed_shape) < 0.01)


func test_cannot_reach_through_walls() -> void:
	await _load_main()
	# Directly outside the wall that the storeroom crate stands against.
	_operative.global_position = Vector3(5.5, 0, -5)
	await _use("GroundFloor/StoreroomCrate")
	assert(_operative.searching == null)
	assert(_notices == ["I can't reach that."], str(_notices))


func test_walking_away_ends_the_search() -> void:
	await _load_main()
	await _use("UpperFloor/BedroomChest")
	assert(_operative.searching != null)
	assert(_panel().visible)
	_operative.order_move(HALL)
	assert(_operative.searching == null)
	assert(not _panel().visible)


func test_full_inventory_leaves_items_behind() -> void:
	await _load_main()
	_operative.inventory.capacity = 1
	_operative.inventory.add(KEY)
	await _use("UpperFloor/GuardRoster")
	assert(_house.has_node("UpperFloor/GuardRoster"))
	assert(not _operative.inventory.has(ROSTER))
	var chest: ItemContainer = _house.get_node("UpperFloor/BedroomChest")
	assert(not chest.inventory.move_to(_operative.inventory, KEY))
	assert(chest.inventory.has(KEY))


func test_reloading_the_level_restores_items() -> void:
	await _load_main()
	var chest: ItemContainer = _house.get_node("UpperFloor/BedroomChest")
	chest.inventory.move_to(_operative.inventory, KEY)
	_main.free()
	await _load_main()
	chest = _house.get_node("UpperFloor/BedroomChest")
	assert(chest.inventory.has(KEY))
	assert(_operative.inventory.items.is_empty())


func test_storeys_open_around_the_selected_operative() -> void:
	await _load_main()
	var second: Operative = _main.get_node("World/House/Operatives/SecondOperative")
	second.global_position = BEDROOM
	await _wait(5)
	assert(_is_shown("Roof/Slab") and _is_shown("GroundFloor/WallSouth"), "Closed from outside")

	_operative.global_position = HALL
	await _wait(5)
	assert(not _is_shown("Roof/Slab") and not _is_shown("UpperFloor/Floor"))
	assert(not (_house.get_node("UpperFloor/BedroomChest") as Node3D).visible)
	assert(not second.visible, "Actors on hidden storeys are hidden")
	# The camera looks from the south, so only the south wall is in the way.
	assert(not _is_shown("GroundFloor/WallSouth"))
	assert(_is_shown("GroundFloor/WallNorth"))
	assert(_is_shown("GroundFloor/StoreroomWall"))

	_controller.select(second)
	await _wait(5)
	assert(second.visible and _is_shown("UpperFloor/Floor") and not _is_shown("Roof/Slab"))
	assert(_is_shown("GroundFloor/WallSouth"), "Lower storeys stay closed")


func test_clicks_pass_through_hidden_storeys() -> void:
	await _load_main()
	_operative.global_position = Vector3(3, 0, -1)
	_camera.focus_on(_operative.global_position)
	await _wait(60)
	var crate: Node3D = _house.get_node("GroundFloor/StoreroomCrate")
	var screen_position := _camera.unproject_position(crate.global_position + Vector3.UP * 0.6)
	assert(_controller._pick(screen_position)["collider"] == crate)


func test_prompt_follows_the_mouse() -> void:
	await _load_main()
	var prompt: Control = _main.get_node("UI/HUD").get_node("%Prompt")
	var door: Node3D = _house.get_node("GroundFloor/FrontDoor")
	# Headless Godot has no mouse, so hand the controller a position instead.
	_controller.set_process(false)
	_controller._hover(_camera.unproject_position(door.global_position + Vector3.UP))
	await _wait(2)
	assert(_controller.hovered == door)
	assert(prompt.visible)
	assert((prompt.get_node("%PromptLabel") as Label).text == "Open door")
	_controller._hover(_camera.unproject_position(Vector3(-6, 0, 8)))
	await _wait(2)
	assert(_controller.hovered == null and not prompt.visible)


func test_save_ids_are_unique() -> void:
	await _load_main()
	var seen: Array[StringName] = []
	for node: Node in _house.find_children("*", "StaticBody3D", true, false):
		var interactable := node as Interactable
		if interactable:
			assert(interactable.save_id != &"" and not seen.has(interactable.save_id), str(node.name))
			seen.append(interactable.save_id)
	assert(seen.size() == 7)


func _load_main() -> void:
	_main = (load("res://core/main.tscn") as PackedScene).instantiate()
	add_child(_main)
	_house = _main.get_node("World/House/Navigation/House")
	_camera = _main.get_node("TacticalCamera")
	_controller = _main.get_node("PlayerController")
	_operative = _main.get_node("World/House/Operatives/GreenBeret")
	_notices.clear()
	_operative.notice.connect(_notices.append)
	await _wait(10)


func _use(path: String) -> void:
	_operative.order_interact(_house.get_node(path) as Interactable, true)
	await _until_arrived()


func _go(destination: Vector3) -> void:
	_operative.order_move(destination, true)
	await _until_arrived()


func _until_arrived() -> void:
	var agent: NavigationAgent3D = _operative.get_node("NavigationAgent3D")
	for i in 900:
		await get_tree().physics_frame
		if agent.is_navigation_finished():
			# Long enough for a door to finish swinging.
			await _wait(25)
			return
	assert(false, "Still walking at %s" % _operative.global_position)


func _wait(physics_frames: int) -> void:
	for i in physics_frames:
		await get_tree().physics_frame


func _panel() -> InventoryPanel:
	return _main.get_node("UI/HUD").get_node("%InventoryPanel")


func _press_item_button(item_name: String) -> void:
	for button: Button in _panel().find_children("*", "Button", true, false):
		if button.text == item_name:
			button.pressed.emit()
			return
	assert(false, "No button for %s" % item_name)


func _is_shown(path: String) -> bool:
	var geometry: GeometryInstance3D = _house.get_node(path)
	return geometry.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON
