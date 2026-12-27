# Plays the loops that tools/music.py calculated. Each world has its own piece; the sea is always there.
extends Node
var mute := false; var P := []; var g := []; var sea: AudioStreamPlayer; var up := 0.0
func setup(styles: Array):
	for i in styles.size() + 1:
		var f = "res://baked/music_%s.ogg" % (str(i) if i < styles.size() else "sea"); var a = AudioStreamPlayer.new(); add_child(a); a.volume_db = -80
		if FileAccess.file_exists(f): a.stream = AudioStreamOggVorbis.load_from_file(f); a.stream.loop = true
		if i < styles.size(): P.append(a); g.append(0.0)
		else: sea = a
func tick(k: int, on: bool, dt: float): # k = style that plays
	up = move_toward(up, 1.0 if on and not mute else 0.0, dt * 2)
	if sea == null: return
	if sea.stream and not sea.playing and up > 0: sea.play()
	sea.volume_db = linear_to_db(up * .5 + 1e-4)
	for i in P.size():
		g[i] = move_toward(g[i], 1.0 if i == k else 0.0, dt / (.5 if i == k else 1.2)); var v = g[i] * up; var a = P[i]
		if a.stream == null: continue
		if v > 0 and not a.playing: a.play(); a.stream_paused = false
		if g[i] == 0 and a.playing: a.stop()
		a.volume_db = linear_to_db(v * .9 + 1e-4)
func level() -> float: return AudioServer.get_bus_peak_volume_left_db(0, 0)
