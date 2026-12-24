class_name Building
extends Node3D
## A building made of Storey children, ordered from the ground up. The roof is the last storey.

## Actors this far below a floor already count as standing on it, so stairs switch in time.
const FLOOR_TOLERANCE := 0.4
const WALL_THICKNESS := 0.5

## Area covered by the building, on its local X and Z axes.
@export var footprint := Rect2(-5.0, -5.0, 10.0, 10.0)

## The highest storey being shown.
var _top_storey := 0
var _is_open := false


## Opens the building up when the viewer is inside it, and closes it otherwise.
func update_view(viewer: Vector3, to_camera: Vector3) -> void:
	var storeys := _storeys()
	var viewer_storey := _storey_at(viewer)
	_is_open = viewer_storey >= 0
	_top_storey = viewer_storey if _is_open else storeys.size() - 1
	for i in storeys.size():
		var is_open := i == viewer_storey
		storeys[i].update_view(i > _top_storey, to_camera if is_open else Vector3.ZERO)


## True when the point is on a storey that is currently hidden.
func hides(point: Vector3) -> bool:
	return _storey_at(point) > _top_storey


## True when the point is inside a building that the player cannot look into. The roof and the
## doorways can always be seen.
static func is_secret(tree: SceneTree, point: Vector3) -> bool:
	return tree.get_nodes_in_group("buildings").any(
			func(building: Building) -> bool: return not building._is_open and building._encloses(point))


## True when the point is under or on the roof of any building.
static func is_built_up(tree: SceneTree, point: Vector3) -> bool:
	return tree.get_nodes_in_group("buildings").any(
			func(building: Building) -> bool: return building._storey_at(point) >= 0)


## Index of the storey the point is on, or -1 when it is outside. Whoever is below the ground floor
## swims in the dock of the building, and counts as on the ground floor.
func _storey_at(point: Vector3) -> int:
	var local := to_local(point)
	if not footprint.has_point(Vector2(local.x, local.z)):
		return -1
	var result := 0
	var storeys := _storeys()
	for i in storeys.size():
		if local.y >= storeys[i].position.y - FLOOR_TOLERANCE:
			result = i
	return result


func _encloses(point: Vector3) -> bool:
	var local := to_local(point)
	return footprint.grow(-WALL_THICKNESS).has_point(Vector2(local.x, local.z)) \
			and _storey_at(point) < _storeys().size() - 1


func _storeys() -> Array[Storey]:
	var result: Array[Storey] = []
	for child: Node in get_children():
		if child is Storey:
			result.append(child)
	return result
