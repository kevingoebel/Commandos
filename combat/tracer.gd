class_name Tracer
extends MeshInstance3D
## A short flash along the path of a bullet.

const SECONDS := 0.07


static func spawn(level: Node, from: Vector3, to: Vector3) -> void:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = Color(1.0, 0.9, 0.5)
	var box := BoxMesh.new()
	box.size = Vector3(0.03, 0.03, from.distance_to(to))
	box.material = material
	var tracer := Tracer.new()
	tracer.mesh = box
	tracer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	level.add_child(tracer)
	tracer.look_at_from_position((from + to) / 2.0, to)
	tracer.create_tween().tween_callback(tracer.queue_free).set_delay(SECONDS)
