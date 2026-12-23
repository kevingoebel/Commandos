class_name PatrolRoute
extends Node3D
## A route made of PatrolPoint children. Several guards can share one.

## Walk back along the same points instead of going around.
@export var back_and_forth := false


## Any index is valid, so guards can simply keep counting.
func point(index: int) -> PatrolPoint:
	var count := get_child_count()
	if back_and_forth and count > 1:
		index = pingpong(index, count - 1)
	return get_child(index % count) as PatrolPoint
