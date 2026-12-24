@tool
class_name Climbable
extends TraversalLink
## A ladder or climbable wall. Stretches its looks and click area to reach the top.
## Its local +Z axis points away from the wall.

## One metre of the model. Repeated upwards, and stretched a little to end at the right height.
@export var section: PackedScene


func look_prompt(operative: Operative) -> String:
	return "Look beyond" if super(operative) else ""


func _update() -> void:
	super()
	if not is_node_ready():
		return
	var height := maxf(near_end.y, far_end.y) + over_height
	_build(height)
	var collision: CollisionShape3D = $CollisionShape3D
	(collision.shape as BoxShape3D).size.y = height
	collision.position.y = height / 2.0


func _build(height: float) -> void:
	for old: Node in $Mesh.get_children():
		old.free()
	var count := maxi(roundi(height), 1)
	for i in count:
		var piece: Node3D = section.instantiate()
		piece.scale.y = height / count
		piece.position.y = i * height / count
		$Mesh.add_child(piece)
