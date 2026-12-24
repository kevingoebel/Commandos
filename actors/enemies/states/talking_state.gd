class_name TalkingState
extends EnemyState
## In conversation with an operative in disguise. The guard looks at them until they walk away,
## but still notices anyone else in view.

const TALKING_DISTANCE := 2.5

## Set before entering this state. Empty after loading a saved game, which ends the talk.
var partner: Operative


func enter() -> void:
	super()
	if partner:
		partner.gesture = &"talk"


func exit() -> void:
	if partner:
		partner.gesture = &"idle"
	partner = null


func update(delta: float) -> void:
	if partner == null or not enemy.is_fooled_by(partner) \
			or partner.global_position.distance_to(enemy.global_position) > TALKING_DISTANCE:
		enemy.states.change_to(enemy.return_state)
		return
	enemy.stand_still(delta)
	enemy.face_point(partner.global_position, delta)


func indicator() -> String:
	return "..."


func standing_animation() -> StringName:
	return &"talk"
