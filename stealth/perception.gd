class_name Perception
extends Node3D
## The eyes and ears of a guard. Place it at eye height, facing +Z.
##
## Seeing an operative builds up suspicion, faster when they are close. At 1 they are recognised.

signal heard_noise(point: Vector3)
signal saw_body(body: Enemy)
signal saw_lure(lure: Pickup)
signal missed_guard(colleague: Enemy)

## Who a guard would see at a place: nobody, only someone who stands, or also someone who crouches.
enum View { NOTHING, STANDING, EVERYONE }

const CHECK_SECONDS := 0.1
## Physics layers that block sight: world and sight_blockers.
const SIGHT_MASK := 0b10001
const WORLD_MASK := 0b1
const MAX_ELEVATION := deg_to_rad(45.0)
## Crouching and swimming operatives take this much longer to recognise.
const LOW_FACTOR := 1.5

var data: EnemyData
var suspicion := 0.0
var sharpness := 1.0
## Raised during an alarm.
var alertness := 1.0
## The operative in view, or null.
var target: Operative
var last_seen := Vector3.ZERO

@onready var guard: Enemy = owner

# Spreads the checks of many guards over different frames.
var _until_check := randf() * CHECK_SECONDS


func _ready() -> void:
	Events.noise_made.connect(_on_noise_made)


func set_enabled(enabled: bool) -> void:
	set_physics_process(enabled)
	target = null
	suspicion = 0.0


func _physics_process(delta: float) -> void:
	_until_check -= delta
	if _until_check <= 0.0:
		_until_check += CHECK_SECONDS
		_look()
		_look_for_bodies()
		_look_for_lures()
		_look_for_empty_posts()


func _look() -> void:
	target = null
	var quickest := INF
	for operative: Operative in get_tree().get_nodes_in_group("operatives"):
		if operative.is_down() or guard.is_fooled_by(operative):
			continue
		var seconds := _seconds_to_recognise(operative)
		if seconds < quickest:
			quickest = seconds
			target = operative
	if target:
		last_seen = target.global_position
		suspicion = minf(suspicion + CHECK_SECONDS * sharpness * alertness / quickest, 1.0)
	else:
		suspicion = maxf(suspicion - CHECK_SECONDS / data.forget_seconds, 0.0)


## Bodies on the ground are only noticed in the near part of the cone.
func _look_for_bodies() -> void:
	for body: Enemy in get_tree().get_nodes_in_group("bodies"):
		var point := body.global_position + Vector3.UP * 0.3
		if not body.discovered and body.carrier == null \
				and _is_in_cone(point, data.vision_range * data.near_part) \
				and not _is_blocked(point, SIGHT_MASK):
			saw_body.emit(body)


## Only one guard goes for each.
func _look_for_lures() -> void:
	for lure: Pickup in get_tree().get_nodes_in_group(Pickup.LURES):
		var point := lure.global_position + Vector3.UP * 0.2
		if lure.wanted_by == null and _is_in_cone(point, data.vision_range) and not _is_blocked(point, SIGHT_MASK):
			saw_lure.emit(lure)


## A guard who stands at a fixed post is missed once, by whoever passes and does not see him.
func _look_for_empty_posts() -> void:
	for colleague: Enemy in get_tree().get_nodes_in_group("enemies"):
		if colleague.route or not colleague.is_down() or colleague.missed:
			continue
		var point := colleague.duty_point() + Vector3.UP
		if _is_in_cone(point, data.vision_range * data.near_part) and not _is_blocked(point, SIGHT_MASK):
			missed_guard.emit(colleague)


## Whether the guard would see someone at a place.
func view_of(place: Vector3) -> View:
	if not is_physics_processing():
		return View.NOTHING
	var low := place + Vector3.UP * (Operative.CROUCHING_HEIGHT - 0.15)
	var high := place + Vector3.UP * (Operative.STANDING_HEIGHT - 0.15)
	if _is_in_cone(low, data.vision_range * data.near_part) and not _is_blocked(low, SIGHT_MASK):
		return View.EVERYONE
	if _is_in_cone(high, data.vision_range) and not _is_blocked(high, SIGHT_MASK):
		return View.STANDING
	return View.NOTHING


## Returns INF when the operative cannot be seen.
func _seconds_to_recognise(operative: Operative) -> float:
	var is_low := operative.is_low()
	var max_distance := data.vision_range * (data.near_part if is_low else 1.0)
	if not _is_in_cone(operative.head_position(), max_distance):
		return INF
	if visible_point(operative) == Vector3.INF:
		return INF
	var distance := global_position.distance_to(operative.head_position())
	var seconds := lerpf(data.recognise_seconds_near, data.recognise_seconds_far,
			minf(distance / data.vision_range, 1.0))
	return seconds * LOW_FACTOR if is_low else seconds


func _is_in_cone(point: Vector3, max_distance: float) -> bool:
	var offset := point - global_position
	var flat := Vector3(offset.x, 0.0, offset.z)
	return flat.length() <= max_distance \
			and flat.angle_to(global_basis.z) <= deg_to_rad(data.vision_angle_degrees / 2.0) \
			and absf(atan2(offset.y, flat.length())) <= MAX_ELEVATION


## The part of the operative that is not behind cover, or INF when all of them is.
func visible_point(operative: Operative) -> Vector3:
	for point: Vector3 in [operative.chest_position(), operative.head_position()]:
		if not _is_blocked(point, SIGHT_MASK):
			return point
	return Vector3.INF


func _on_noise_made(point: Vector3, radius: float) -> void:
	if not is_physics_processing():
		return
	var reach := radius * data.hearing
	var distance := global_position.distance_to(point)
	if distance > reach:
		return
	# Walls and floors muffle noise.
	if distance > reach / 2.0 and _is_blocked(point, WORLD_MASK):
		return
	heard_noise.emit(point)


func _is_blocked(point: Vector3, mask: int) -> bool:
	var query := PhysicsRayQueryParameters3D.create(global_position, point, mask)
	return not get_world_3d().direct_space_state.intersect_ray(query).is_empty()
