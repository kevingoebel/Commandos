class_name EntryZone
extends Node3D
## A place that counts as reached once any operative has been inside. The area is centred on this
## node, on its local X and Z axes.

@export var size := Vector2(4.0, 4.0)
@export var fact: StringName


func _physics_process(_delta: float) -> void:
	for operative: Operative in get_tree().get_nodes_in_group("operatives"):
		var offset := to_local(operative.global_position)
		if absf(offset.x) <= size.x / 2.0 and absf(offset.z) <= size.y / 2.0:
			MissionManager.set_fact(fact)
