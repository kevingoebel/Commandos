@tool
class_name Water
extends StaticBody3D
## A rectangle of water that operatives with the swim ability can cross. Place it at the height
## of the surface, at most 0.2 m below its banks, and bake the level's navigation mesh again.

const DEPTH := 3.0
## Matches the agent radius of the level's navigation mesh, so the two meshes meet at the bank.
const BANK_MARGIN := 0.4
## Baked navigation meshes float this far above the ground. Meshes only join at similar heights.
const MESH_HEIGHT := 0.2
## Keeps ordinary orders out of the water when there is any way around.
const AVOIDED_COST := 1000.0

@export var size := Vector2(4.0, 4.0):
	set(value):
		size = value
		_update()


func _ready() -> void:
	set_process(not Engine.is_editor_hint())
	_update()


func _process(_delta: float) -> void:
	# The river is heard from its nearest point.
	var camera := get_viewport().get_camera_3d() as TacticalCamera
	if camera:
		var focus := to_local(camera.focus)
		var half := size / 2.0
		($Flow as Node3D).position = Vector3(
				clampf(focus.x, -half.x, half.x), 0.0, clampf(focus.z, -half.y, half.y))


func contains(point: Vector3) -> bool:
	return distance_inside(point) > 0.0 and absf(point.y - global_position.y) < 0.5


## Horizontal distance to the nearest bank. Negative outside the water.
func distance_inside(point: Vector3) -> float:
	var local := to_local(point)
	return minf(size.x / 2.0 - absf(local.x), size.y / 2.0 - absf(local.z))


## While someone swims here, routes across are as good as any. Otherwise a swimmer would return
## to the nearest bank and walk around.
# shortcut: affects every swimmer, so give each their own region once two operatives can swim.
func set_occupied(occupied: bool) -> void:
	($SwimArea as NavigationRegion3D).travel_cost = 1.0 if occupied else AVOIDED_COST


func _update() -> void:
	if not is_node_ready():
		return
	var box := BoxShape3D.new()
	box.size = Vector3(size.x, 0.1, size.y)
	($CollisionShape3D as CollisionShape3D).shape = box
	($Surface as Node3D).scale = Vector3(size.x, 1.0, size.y)

	# Removes the bed from the level's navigation mesh, which adds the bank margin itself.
	var half := size / 2.0
	var obstacle: NavigationObstacle3D = $Bed
	obstacle.position.y = -DEPTH
	obstacle.height = DEPTH + 0.5
	obstacle.vertices = _rectangle(half)

	var mesh := NavigationMesh.new()
	mesh.cell_size = ProjectSettings.get_setting("navigation/3d/default_cell_size")
	mesh.cell_height = ProjectSettings.get_setting("navigation/3d/default_cell_height")
	mesh.vertices = _rectangle(half + Vector2(BANK_MARGIN, BANK_MARGIN))
	mesh.add_polygon(PackedInt32Array([0, 1, 2, 3]))
	var swim_area: NavigationRegion3D = $SwimArea
	swim_area.position.y = MESH_HEIGHT
	swim_area.navigation_mesh = mesh


func _rectangle(half: Vector2) -> PackedVector3Array:
	return PackedVector3Array([
		Vector3(-half.x, 0, -half.y), Vector3(half.x, 0, -half.y),
		Vector3(half.x, 0, half.y), Vector3(-half.x, 0, half.y),
	])
