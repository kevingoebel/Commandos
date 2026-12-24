class_name Sound
extends RefCounted
## Plays one-off sounds in the level. Sounds that never stop are players in their own scenes.

const BUS := &"Effects"

## True while a saved game is put back, so that old events are not heard again.
static var muted := false


## The reach is how far away the sound can still be heard, measured from the middle of the view.
static func play(source: Node3D, stream: AudioStream, reach := 25.0, pitch := 1.0) -> void:
	if muted or not source.is_inside_tree():
		return
	var player := AudioStreamPlayer3D.new()
	player.stream = stream
	player.bus = BUS
	player.max_distance = reach
	player.unit_size = reach / 4.0
	player.pitch_scale = pitch
	player.finished.connect(player.queue_free)
	# Not a child of the source, which may disappear with the sound still playing.
	source.get_parent().add_child(player)
	player.global_position = source.global_position
	player.play()
