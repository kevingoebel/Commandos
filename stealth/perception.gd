class_name Perception
extends Node3D
## The eyes and ears of a guard. Place it at eye height, facing +Z.
##
## Seeing an operative builds up suspicion, faster when they are close. At 1 they are recognised.

signal heard_noise(point: Vector3)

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
## The operative in view, or null.
var target: Operative
var last_seen := Vector3.ZERO

# Spreads the checks of many guards over different frames.
var _until_check := randf() * CHECK_SECONDS


func _ready() -> void:
	Events.noise_made.connect(_on_noise_made)


func _physics_process(delta: float) -> void:
	_until_check -= delta
	if _until_check <= 0.0:
		_until_check += CHECK_SECONDS
		_look()


func _look() -> void:
	target = null
	var quickest := INF
	for operative: Operative in get_tree().get_nodes_in_group("operatives"):
		var seconds := _seconds_to_recognise(operative)
		if seconds < quickest:
			quickest = seconds
			target = operative
	if target:
		last_seen = target.global_position
		suspicion = minf(suspicion + CHECK_SECONDS * sharpness / quickest, 1.0)
	else:
		suspicion = maxf(suspicion - CHECK_SECONDS / data.forget_seconds, 0.0)


## Returns INF when the operative cannot be seen.
func _seconds_to_recognise(operative: Operative) -> float:
	var offset := operative.head_position() - global_position
	var flat := Vector3(offset.x, 0.0, offset.z)
	var distance := flat.length()
	var is_low := operative.is_low()
	if distance > data.vision_range * (data.near_part if is_low else 1.0):
		return INF
	if flat.angle_to(global_basis.z) > deg_to_rad(data.vision_angle_degrees / 2.0):
		return INF
	if absf(atan2(offset.y, distance)) > MAX_ELEVATION:
		return INF
	if _is_blocked(operative.head_position(), SIGHT_MASK) \
			and _is_blocked(operative.chest_position(), SIGHT_MASK):
		return INF
	var seconds := lerpf(data.recognise_seconds_near, data.recognise_seconds_far,
			distance / data.vision_range)
	return seconds * LOW_FACTOR if is_low else seconds


func _on_noise_made(point: Vector3, radius: float) -> void:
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
