extends Node
## Shared set-up and helpers for tests that play in the two-storey test house.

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


func _load_main() -> void:
	_main = (load("res://core/main.tscn") as PackedScene).instantiate()
	# The house without guards, whichever level the main scene shows.
	_main.get_node("World").get_child(0).free()
	_main.get_node("World").add_child((load("res://levels/test/house.tscn") as PackedScene).instantiate())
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
	for i in 900:
		await get_tree().physics_frame
		if _operative.is_idle():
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
