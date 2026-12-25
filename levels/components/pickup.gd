class_name Pickup
extends Interactable
## A single item lying in the level.

const TAKE: AudioStream = preload("res://assets/audio/pickup.ogg")
const RINGING: AudioStream = preload("res://assets/audio/alarm_clock.ogg")
## Time to get away before it rings.
const RINGING_DELAY := 8.0
## Goals of a mission take a moment, so guards who look on are not fooled by a uniform.
const GOAL_SECONDS := 1.5
const FLYING_SECONDS := 0.5
const FLYING_HEIGHT := 1.2
## Things that guards want.
const LURES := &"lures"
## Things that were not in the level at the start.
const DROPPED := &"dropped"

@export var item: ItemData

## The guard on the way to it, if any.
var wanted_by: Enemy


## Puts an item on the ground during the game.
static func drop(parent: Node, dropped: ItemData, place: Vector3) -> Pickup:
	var pickup: Pickup = (load("res://levels/components/pickup.tscn") as PackedScene).instantiate()
	pickup.item = dropped
	pickup.add_to_group(DROPPED)
	parent.add_child(pickup)
	pickup.global_position = place
	return pickup


func _ready() -> void:
	if item.model:
		$Model.free()
		var model := item.model.instantiate()
		model.name = "Model"
		add_child(model)
	if item.enjoyed_for > 0.0:
		add_to_group(LURES)


## Only the model flies, so a game saved now has it where it lands. Guards notice it then.
func fly_from(hand: Vector3) -> void:
	remove_from_group(LURES)
	var place := global_position
	var model: Node3D = $Model
	var flight := create_tween()
	flight.tween_method(func(part: float) -> void:
		model.global_position = hand.lerp(place, part) + Vector3.UP * FLYING_HEIGHT * 4.0 * part * (1.0 - part),
		0.0, 1.0, FLYING_SECONDS)
	flight.tween_callback(func() -> void:
		Sound.play(self, TAKE, 20.0)
		if item.enjoyed_for > 0.0:
			add_to_group(LURES))
	# Taking it back in time stops it.
	# shortcut: a clock that is still waiting stays silent after loading; save the time if players notice.
	if item.rings > 0.0:
		flight.tween_interval(RINGING_DELAY)
		flight.tween_callback(_ring)


func _ring() -> void:
	Sound.play(self, RINGING, 25.0 + item.rings)
	Events.noise_made.emit(global_position + Vector3.UP * 0.2, item.rings)


func prompt(_operative: Operative) -> String:
	return "Take %s" % item.display_name.to_lower()


func interact(operative: Operative) -> void:
	if item.fact:
		operative.work_on(global_position, GOAL_SECONDS, _take.bind(operative))
	else:
		_take(operative)


func _take(operative: Operative) -> void:
	if is_queued_for_deletion():
		return
	if operative.inventory.add(item):
		Sound.play(self, TAKE, 15.0)
		operative.notice.emit("Picked up the %s." % item.display_name.to_lower())
		queue_free()
	else:
		operative.notice.emit("There is no room for the %s." % item.display_name.to_lower())
