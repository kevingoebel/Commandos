@abstract
class_name OperativeState
extends State
## Base for the states of an operative.

@onready var operative: Operative = owner


## Shown to the player, such as "Crouching".
@abstract func stance() -> String
