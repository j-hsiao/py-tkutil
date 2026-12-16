package require TkuItem

namespace eval tku {
	oo::class create Point {
		superclass tku::CanvasItem
		variable {*}[info class variables tku::CanvasItem]

		# construct with [canvas [id]].
		# Create a new Point if no id.
		constructor {canv {id_ {}}} {
			if {![string length $id_]} {
				set id_ [
					$canv create oval 0 0 10 10 \
					-tags tkuPoint \
					-activewidth 5 \
					-stipple gray25 \
					-activefill black \
				]
			}
			next $canv $id_
		}

		method setup {} {
			$canvas addtag tkuPoint withtag $id
			set opts {}
			if {![$canvas itemcget $id -activewidth]} {
				lappend opts -activewidth [expr {[$canvas itemcget $id -width]+5}]
			}
			set fill [$canvas itemcget $id -activefill]
			if {![string length $fill]} {
				set fill [$canvas itemcget $id -fill]
				if {![string length $fill]} {
					set fill [$canvas itemcget $id -outline]
				}
				lappend opts -activefill $fill
			}
			if {![string length [$canvas itemcget $id -stipple]]} {
				lappend opts -stipple gray25
			}
			if {[llength $opts]} { $canvas itemconfigure $id {*}${opts} }
		}

		self method setup {canvas} {
			$canvas bind tkuPoint <Button-1> [subst -novariable {
				set [self namespace]::prexy {%x %y}
				%W raise current all
			}]

			$canvas bind tkuPoint <B1-Motion> [subst -novariables {
				lassign $[self namespace]::prexy x y
				%W move current \[expr {%x-$x}] \[expr {%y-$y}]
				set [self namespace]::prexy {%x %y}
			}]
		}

		method x {} {
			lassign [$canvas coords $id] l t r b
			return [expr {($l+$r)/2}]
		}
		method y {} {
			lassign [$canvas coords $id] l t r b
			return [expr {($t+$b)/2}]
		}
		method xy {} {
			lassign [$canvas coords $id] l t r b
			return [list [expr {($l+$r)/2}] [expr {($t+$b)/2}]]
		}
		method radius {{r {}}} {
			if [string length $r] {
				lassign [my xy] x y
				$canvas coords $id {*}[lmap e {$x-$r $y-$r $x+$r $y+$r} {expr $e}]
			} else {
				lassign [$canvas coords $id] l t r b
				return [expr {($b-$t)/2}]
			}
		}

		method moveto {x y} {
			set r [my radius]
			$canvas coords $id {*}[lmap e {$x-$r $y-$r $x+$r $y+$r} {expr $e}]
		}
	}
}
