class_name Grass
extends MultiMeshInstance3D
## Scatters grass over a level, wherever its earth map is dark. Only for looks.

@export var tuft: PackedScene
## The picture the ground uses: black is grass, white is bare earth.
@export var earth_map: Texture2D
## Metres covered by the picture, which is centred on this node.
@export var size := 60.0
@export var count := 14000


func _ready() -> void:
	var model := tuft.instantiate()
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = (model.get_child(0) as MeshInstance3D).mesh
	model.free()
	var map := earth_map.get_image()
	if map.is_compressed():
		map.decompress()
	var random := RandomNumberGenerator.new()
	random.seed = 1
	var places: Array[Transform3D] = []
	for i in count:
		var spot := Vector2(random.randf(), random.randf())
		var pixel := Vector2i(spot * Vector2(map.get_size()))
		if map.get_pixelv(pixel).r > 0.3:
			continue
		var turned := Basis(Vector3.UP, random.randf() * TAU).scaled(Vector3.ONE * random.randf_range(0.6, 1.2))
		places.append(Transform3D(turned, Vector3(spot.x - 0.5, 0.0, spot.y - 0.5) * size))
	multimesh.instance_count = places.size()
	for i in places.size():
		multimesh.set_instance_transform(i, places[i])
