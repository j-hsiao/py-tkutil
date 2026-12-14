package require Tk
package provide tku:canv:point 0.0.1

namespace eval tku {
	oo::class create Point {
		variable canvas _id

		# construct with [canvas [id]].
		# Create a new Point if no id.
		constructor {args} {
			set nargs [llength $args]
			if {$nargs < 1} {
				error "Point requires at least canvas id."
			}
			set canvas [lindex $args 0]
			if {$nargs > 1} {
				set _id [lindex $args 1]
			} else {
				set _id [
					$canvas create oval 0 0 10 10 \
						-tags tkuPoint \
						-activewidth 5 \
						-stipple gray25 \
						-activefill black
				]
			}
		}

		method setup {} {
			$canvas addtag tkuPoint withtag $_id
			set opts {}
			if {![$canvas itemcget $_id -activewidth]} {
				lappend opts -activewidth [expr {[$canvas itemcget $_id -width]+5}]
			}
			set fill [$canvas itemcget $_id -activefill]
			if {![string length $fill]} {
				set fill [$canvas itemcget $_id -fill]
				if {![string length $fill]} {
					set fill [$canvas itemcget $_id -outline]
				}
				lappend opts -activefill $fill
			}
			if {![string length [$canvas itemcget $_id -stipple]]} {
				lappend opts -stipple gray25
			}
			if {[llength $opts]} { $canvas itemconfigure $_id {*}${opts} }
		}

		self method setup {canvas} {
			$canvas bind tkuPoint <Button-1> [subst {
				set [self namespace]::prexy {%x %y}
			}]

			$canvas bind tkuPoint <B1-Motion> [subst -novariables {
				lassign $[self namespace]::prexy x y
				%W move current \[expr {%x-$x}] \[expr {%y-$y}]
				set [self namespace]::prexy {%x %y}
			}]
		}

		method id {} {
			return $_id
		}
		method x {} {
			lassign [$canvas coords $_id] l t r b
			return [expr {($l+$r)/2}]
		}
		method y {} {
			lassign [$canvas coords $_id] l t r b
			return [expr {($t+$b)/2}]
		}
		method radius {} {
			lassign [$canvas coords $_id] l t r b
			return [expr {($b-$t)/2}]
		}

		method moveto {x y} {
			set r [my radius]
			$canvas coords $_id \
			[expr {$x-$r}] \
			[expr {$y-$r}] \
			[expr {$x+$r}] \
			[expr {$y+$r}] \
		}
	}
}

namespace eval tku::point {
	variable ppos

	proc prep {canv} {
		$canv bind tku:canv:point <Button-1> {set tku::point::ppos "%x %y"}
		$canv bind tku:canv:point <B1-Motion> {
			lassign ${tku::point::ppos} x y
			%W move current [expr %x-$x] [expr %y-$y]
			set tku::point::ppos "%x %y"
		}
	}
}
