@tool
class_name Climbable
extends TraversalLink
## A ladder or climbable wall. Stretches its looks and click area to reach the top.
## Its local +Z axis points away from the wall.


func _update() -> void:
	super()
	if not is_node_ready():
		return
	var height := maxf(near_end.y, far_end.y) + over_height
	($Mesh as Node3D).scale.y = height
	var collision: CollisionShape3D = $CollisionShape3D
	(collision.shape as BoxShape3D).size.y = height
	collision.position.y = height / 2.0
