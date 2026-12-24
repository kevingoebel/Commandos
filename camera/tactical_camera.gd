class_name TacticalCamera
extends Camera3D
## Elevated camera that orbits a focus point on the ground. It looks from far away through a long
## lens, so people and buildings do not lean outwards at the edges of the screen.

const EAR_HEIGHT := 2.0
const FIELD_OF_VIEW := 26.0

## Area the focus point may move in, on the X and Z axes.
@export var bounds := Rect2(-50.0, -50.0, 100.0, 100.0)

@export_group("Feel")
## Pan speed per second, as a fraction of the distance to the focus point.
@export var pan_speed := 0.35
@export var rotate_speed_degrees := 120.0
@export var drag_degrees_per_pixel := 0.25
@export var zoom_step := 1.15
@export var smoothing := 12.0

@export_group("Limits")
@export var min_distance := 18.0
@export var max_distance := 105.0
@export var min_pitch_degrees := 25.0
@export var max_pitch_degrees := 80.0
## Space kept between the camera and geometry.
@export var clearance := 0.5
@export_flags_3d_physics var collision_mask := 1

## Where the camera is heading. The visible position follows smoothly.
var focus := Vector3.ZERO
## Seen from a corner, so walls and streets run diagonally across the screen.
var yaw := deg_to_rad(45.0)
var pitch := deg_to_rad(41.0)
var distance := 50.0

## The game is heard from the middle of the view, not from the camera high above.
var _ears := AudioListener3D.new()
var _smooth_focus := focus
var _smooth_yaw := yaw
var _smooth_pitch := pitch
var _smooth_distance := distance


func _ready() -> void:
	fov = FIELD_OF_VIEW
	_ears.top_level = true
	add_child(_ears)
	_ears.make_current()


func focus_on(point: Vector3) -> void:
	focus = point


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("camera_zoom_in"):
		distance = maxf(distance / zoom_step, min_distance)
	elif event.is_action_pressed("camera_zoom_out"):
		distance = minf(distance * zoom_step, max_distance)
	elif event is InputEventMouseMotion and Input.is_action_pressed("camera_drag"):
		var drag := (event as InputEventMouseMotion).relative * deg_to_rad(drag_degrees_per_pixel)
		yaw -= drag.x
		pitch = clampf(pitch + drag.y, deg_to_rad(min_pitch_degrees), deg_to_rad(max_pitch_degrees))


func _process(delta: float) -> void:
	yaw += Input.get_axis("camera_rotate_left", "camera_rotate_right") \
			* deg_to_rad(rotate_speed_degrees) * delta
	var pan := Input.get_vector("camera_left", "camera_right", "camera_forward", "camera_back")
	focus += Vector3(pan.x, 0.0, pan.y).rotated(Vector3.UP, yaw) * pan_speed * distance * delta
	focus.x = clampf(focus.x, bounds.position.x, bounds.end.x)
	focus.z = clampf(focus.z, bounds.position.y, bounds.end.y)

	var weight := 1.0 - exp(-smoothing * delta)
	_smooth_focus = _smooth_focus.lerp(focus, weight)
	_smooth_yaw = lerpf(_smooth_yaw, yaw, weight)
	_smooth_pitch = lerpf(_smooth_pitch, pitch, weight)
	_smooth_distance = lerpf(_smooth_distance, distance, weight)

	basis = Basis.from_euler(Vector3(-_smooth_pitch, _smooth_yaw, 0.0))
	var clear_distance := _clear_distance(_smooth_distance)
	position = _smooth_focus + basis.z * clear_distance
	# After being pulled in, ease back out instead of jumping.
	_smooth_distance = minf(_smooth_distance, clear_distance)
	_ears.global_transform = Transform3D(basis, _smooth_focus + Vector3.UP * EAR_HEIGHT)


## Keeps the camera out of solid geometry. It only reacts when the camera itself would be
## under something, so buildings between the camera and the focus point cause no jumps.
func _clear_distance(wanted: float) -> float:
	var camera_point := _smooth_focus + basis.z * wanted
	var roof := _cast(camera_point + Vector3.UP * 100.0, camera_point)
	if roof.is_empty():
		return wanted
	var above_focus := Vector3(_smooth_focus.x, camera_point.y, _smooth_focus.z)
	var wall := _cast(above_focus, camera_point)
	if not wall.is_empty():
		var fraction := above_focus.distance_to(wall["position"]) / above_focus.distance_to(camera_point)
		var pulled_in := wanted * fraction - clearance
		if pulled_in > min_distance * 0.5:
			return pulled_in
	# The focus point is under the same roof or right beside the wall, so stop above the roof.
	var roof_point: Vector3 = roof["position"]
	return (roof_point.y + clearance - _smooth_focus.y) / basis.z.y


func _cast(from: Vector3, to: Vector3) -> Dictionary:
	return VisibleRay.cast(get_world_3d(), from, to, collision_mask, false)
