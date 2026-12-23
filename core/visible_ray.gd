class_name VisibleRay
## Ray cast that passes through anything the player currently cannot see,
## such as the hidden upper storeys of a building.


static func cast(world: World3D, from: Vector3, to: Vector3, mask: int,
		hit_back_faces := true) -> Dictionary:
	var query := PhysicsRayQueryParameters3D.create(from, to, mask)
	query.hit_back_faces = hit_back_faces
	var ignored: Array[RID] = []
	while true:
		query.exclude = ignored
		var hit := world.direct_space_state.intersect_ray(query)
		if hit.is_empty() or not _is_hidden(hit["collider"] as Node3D):
			return hit
		ignored.append(hit["rid"])
	return {}


static func _is_hidden(node: Node3D) -> bool:
	if not node.is_visible_in_tree():
		return true
	while node:
		var geometry := node as GeometryInstance3D
		if geometry and geometry.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			return true
		node = node.get_parent_node_3d()
	return false
