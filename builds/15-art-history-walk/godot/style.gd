# The base of a style. Each style changes the geometry, the brush, the colours, the light and the letters.
extends "res://kit.gd"
var file := "grey"; var name := "Grey"; var caption := "Grey box."; var key := Vector3(.62, .62, .25); var sun := Vector3(.40, .35, -1); var ssaa := 1.0; var fxaa := true; var dabs = null; var capfont := [["Georgia"], 600, false, 30, "fff8e8", "14100c", 9]
func build(g): terrain(g); sea(g); shore(g); mountain(g); house(g); town(g); bushes(g); pine(g, PINE1); pine(g, PINE2, { seed = 9, lean = -.7, h = 6.4 }); olive(g); cypresses(g); boats(g); rocks(g); person(g, 2.9, -33)
func gate(g): frame(g)
func extra_dabs(_add: Callable, _w: Callable, _R): pass
