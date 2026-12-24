class_name Minimap
extends Control
## A round map that turns with the camera. Shows where everybody is. Clicking it moves the camera.

const OPERATIVE := Color(0.35, 1.0, 0.25)
const GUARD := Color(0.95, 0.16, 0.10)
const EDGE := Color(0.05, 0.06, 0.04)
const DOT := 4.5
## Radius of the round window in the compass.
const RADIUS := 123.0

## Set by the HUD.
var player_controller: PlayerController

## Pixels for each metre.
var _scale := 1.0
var _area: Rect2
var _picture: ShaderMaterial

@onready var _map: ColorRect = %Map
@onready var _marks: Control = %Marks
@onready var _clock: Label = %Clock


func _ready() -> void:
	_area = MissionManager.mission.map_area
	# The corners of the area are cut off. The dots of people there stay at the edge.
	_scale = RADIUS / (_area.size.length() * 0.37)
	_picture = _map.material
	_picture.set_shader_parameter("picture", MissionManager.mission.map)
	_picture.set_shader_parameter("extent", Vector2.ONE * 2.0 * RADIUS / _scale / _area.size)
	_marks.draw.connect(_draw_marks)
	_map.gui_input.connect(_on_map_input)


func _process(_delta: float) -> void:
	_picture.set_shader_parameter("yaw", player_controller.camera.yaw)
	_marks.queue_redraw()
	var seconds := int(MissionManager.seconds)
	_clock.text = "%02d:%02d:%02d" % [seconds / 3600, seconds / 60 % 60, seconds % 60]


## From a place in the world to a place on the map, seen from the middle of the map.
func to_map(point: Vector3) -> Vector2:
	return (Vector2(point.x, point.z) - _area.get_center()).rotated(player_controller.camera.yaw) * _scale


func to_world(place: Vector2) -> Vector3:
	var flat := (place / _scale).rotated(-player_controller.camera.yaw) + _area.get_center()
	return Vector3(flat.x, 0.0, flat.y)


func _on_map_input(event: InputEvent) -> void:
	if event is InputEventMouse and (event as InputEventMouse).button_mask & MOUSE_BUTTON_MASK_LEFT:
		var place := (event as InputEventMouse).position - _map.size / 2.0
		if place.length() <= RADIUS:
			player_controller.camera.focus_on(to_world(place))


func _draw_marks() -> void:
	_marks.draw_set_transform(_marks.size / 2.0)
	_draw_view()
	for guard: Enemy in get_tree().get_nodes_in_group("enemies"):
		if not guard.is_down() and not Building.is_secret(get_tree(), guard.global_position):
			_draw_dot(guard, GUARD)
	for operative: Operative in get_tree().get_nodes_in_group("operatives"):
		if operative.is_down():
			continue
		_draw_dot(operative, OPERATIVE)
		if operative == player_controller.selected:
			_marks.draw_rect(Rect2(to_map(operative.global_position) - Vector2.ONE * 8.0, Vector2.ONE * 16.0), OPERATIVE, false, 2.0)


func _draw_dot(actor: Actor, colour: Color) -> void:
	var place := to_map(actor.global_position).limit_length(RADIUS - DOT)
	_marks.draw_circle(place, DOT + 1.5, EDGE, true, -1.0, true)
	_marks.draw_circle(place, DOT, colour, true, -1.0, true)


## Outlines the part of the level that is on the screen.
func _draw_view() -> void:
	var camera := player_controller.camera
	var screen := get_viewport_rect().size
	var corners := PackedVector2Array()
	for corner: Vector2 in [Vector2.ZERO, Vector2(screen.x, 0), screen, Vector2(0, screen.y), Vector2.ZERO]:
		var ground: Variant = Plane.PLANE_XZ.intersects_ray(camera.project_ray_origin(corner), camera.project_ray_normal(corner))
		if ground == null:
			return
		corners.append(to_map(ground as Vector3).limit_length(RADIUS - 2.0))
	_marks.draw_polyline(corners, Color(1, 1, 0.9, 0.4), 1.5, true)
