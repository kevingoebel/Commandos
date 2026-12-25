class_name EnemyData
extends Resource
## Everything that makes one kind of enemy different from another.

@export var display_name := ""
@export var model: PackedScene
## A uniform only fools guards of the same rank or lower. Officers have rank 1.
@export var rank := 0

@export var weapon: WeaponData

@export_group("Movement speed (m/s)")
@export var walk_speed := 1.6
@export var run_speed := 4.2

@export_group("Vision")
@export var vision_range := 14.0
@export_range(10, 180) var vision_angle_degrees := 70.0
## Part of the range in which crouching and swimming operatives are seen too.
@export_range(0, 1) var near_part := 0.5
## Seconds of looking needed to recognise an operative, right in front and at full range.
@export var recognise_seconds_near := 0.25
@export var recognise_seconds_far := 2.0
## Seconds until full suspicion has faded.
@export var forget_seconds := 5.0

@export_group("Hearing")
## Multiplies the radius of every noise. Zero is deaf.
@export var hearing := 1.0

@export_group("Reactions")
## Other guards within this distance come to help.
@export var shout_range := 15.0
@export var search_seconds := 15.0

@export_group("Voice")
## Suspicious, recognising someone, finding a body, and calling everybody.
@export var asking_voice: AudioStream = preload("res://assets/audio/voice_was_ist_das.ogg")
@export var halt_voice: AudioStream = preload("res://assets/audio/voice_halt.ogg")
@export var help_voice: AudioStream = preload("res://assets/audio/voice_hilfe.ogg")
@export var alarm_voice: AudioStream = preload("res://assets/audio/voice_alarm.ogg")
