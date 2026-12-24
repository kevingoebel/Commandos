class_name Scatter
extends Node3D
## Scatters small things over the ground of a level: grass, flowers, stones. Only for looks.
## Nothing grows through the floor of a building.
## The things stand in square patches, so the graphics card skips those outside the picture.

const PATCH := 16.0

## One of these is chosen for each place.
@export var models: Array[PackedScene]
## The picture the ground uses. See assets/materials/terrain.gdshader.
@export var earth_map: Texture2D
## Metres covered by the pictures, which are centred on this node.
@export var map_size := 100.0
## The height of the ground: black is the lowest and white the highest.
@export var height_map: Texture2D
@export var heights := Vector2(-1.0, 4.0)
## The width of the square to fill, in metres.
@export var size := 60.0
## Things per square metre.
@export var density := 4.0
## How bare the ground may be for them: the lowest and highest red in the picture.
@export var bareness := Vector2(0.0, 0.45)
## Zero spreads them evenly. The higher, the more they stand in groups.
@export_range(0.0, 1.0) var grouping := 0.4
@export var group_size := 6.0
@export var scales := Vector2(0.7, 1.25)
@export var shadows := false
## Replaces the material of the models, for grass in the colours of another country.
@export var material: Material
@export var random_seed := 1


func _ready() -> void:
	var patches := choose_places()
	for key: Array in patches:
		_plant(models[key[1]], patches[key] as Array)


## The places of the things, as {[patch, number of the model]: [Transform3D]}.
func choose_places() -> Dictionary:
	var ground := _image(earth_map)
	var height := _image(height_map) if height_map else null
	var random := RandomNumberGenerator.new()
	random.seed = random_seed
	var noise := FastNoiseLite.new()
	noise.seed = random_seed
	noise.frequency = 1.0 / group_size
	var floors := _floors()
	var patches := {}
	for i in int(size * size * density):
		var place := Vector2(random.randf() - 0.5, random.randf() - 0.5) * size
		var red := _look_up(ground, place)
		var group := noise.get_noise_2dv(place) * 1.6 + 0.5
		if red < bareness.x or red > bareness.y or lerpf(1.0, group, grouping) < random.randf() * grouping:
			continue
		var y := lerpf(heights.x, heights.y, _look_up(height, place)) if height else 0.0
		var turned := Basis(Vector3.UP, random.randf() * TAU).scaled(Vector3.ONE * random.randf_range(scales.x, scales.y))
		var key := [Vector2i((place / PATCH).floor()), random.randi() % models.size()]
		var there := to_global(Vector3(place.x, 0.0, place.y))
		if floors.any(func(floor_box: Array) -> bool: return (floor_box[1] as AABB).has_point((floor_box[0] as Transform3D) * there)):
			continue
		if not patches.has(key):
			patches[key] = []
		(patches[key] as Array).append(Transform3D(turned, Vector3(place.x, y, place.y)))
	return patches


## The storeys that stand on the ground, each as [world to storey, the box of its outer walls].
func _floors() -> Array:
	var boxes := {}
	for wall: Node in get_tree().get_nodes_in_group(Storey.OUTER_WALLS):
		var storey := wall.get_parent()
		while storey and not storey is Storey:
			storey = storey.get_parent()
		if storey and wall is VisualInstance3D and absf((storey as Node3D).global_position.y) < 0.3:
			var inside := (storey as Node3D).global_transform.affine_inverse()
			var box := inside * (wall as Node3D).global_transform * (wall as VisualInstance3D).get_aabb()
			boxes[storey] = (boxes[storey] as AABB).merge(box) if boxes.has(storey) else box
	return boxes.keys().map(func(storey: Node3D) -> Array:
		return [storey.global_transform.affine_inverse(), (boxes[storey] as AABB).grow(0.3)])


func _plant(model: PackedScene, places: Array) -> void:
	var original := model.instantiate()
	var many := MultiMeshInstance3D.new()
	many.multimesh = MultiMesh.new()
	many.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	many.multimesh.mesh = (original.get_child(0) as MeshInstance3D).mesh
	original.free()
	many.material_override = material
	many.multimesh.instance_count = places.size()
	for i in places.size():
		many.multimesh.set_instance_transform(i, places[i] as Transform3D)
	many.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(many)


func _image(texture: Texture2D) -> Image:
	var image := texture.get_image()
	if image.is_compressed():
		image.decompress()
	return image


func _look_up(image: Image, place: Vector2) -> float:
	var pixel := Vector2i((place / map_size + Vector2(0.5, 0.5)) * Vector2(image.get_size()))
	return image.get_pixelv(pixel.clamp(Vector2i.ZERO, image.get_size() - Vector2i.ONE)).r
