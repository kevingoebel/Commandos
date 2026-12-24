extends Ability
## Guards who are down can be picked up. Triggering the ability puts the body down again.


func activate(operative: Operative) -> void:
	if operative.put_down() == null:
		super(operative)
