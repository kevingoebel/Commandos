class_name WeaponData
extends Resource
## One kind of weapon.

@export var display_name := ""
@export var damage := 20.0
@export var attack_range := 9.0
@export var seconds_between_attacks := 1.2
## How far the sound of an attack carries.
@export var sound: AudioStream
@export var noise := 18.0
