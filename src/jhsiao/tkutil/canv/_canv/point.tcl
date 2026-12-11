package require Tk
package provide tku:canv:point 0.0.1

namespace eval tku {
	oo::class create Point {
		variable canvas id
		constructor {canv id_} {
			set canvas $canv
			set id $id_
			puts "[$canvas gettags $id]"
		}

		method x {} {
			lassign [$canvas coords $id] l t r b
			return [expr {($l+$r)/2}]
		}
		method y {} {
			lassign [$canvas coords $id] l t r b
			return [expr {($t+$b)/2}]
		}
		method radius {} {
			lassign [$canvas coords $id] l t r b
			return [expr {($b-$t)/2}]
		}

		method moveto {x y} {
			set r [my radius]
			$canvas coords $id \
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
