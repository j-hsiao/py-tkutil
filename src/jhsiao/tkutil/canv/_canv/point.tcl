package require Tk
package provide tku:canv:point 0.0.1

namespace eval tku::canv {
	oo::class create Point {
		variable canvas id
		constructor {canv {x 0} {y 0} args} {
			set opts [dict create {*}${args}]
			if {[dict exists $opts -r]} {
				set radius [dict get $opts -r]
				set opts [dict remove $opts -r]
			} else {
				set radius 5
			}
			dict lappend opts -tags tku::canv::Point
			set l [expr {$x-$radius}]
			set t [expr {$y-$radius}]
			set r [expr {$x+$radius}]
			set b [expr {$y+$radius}]

			set canvas $canv
			set id [ $canvas create oval $l $t $r $b {*}$opts ]
		}
		destructor {
			$canvas delete $id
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

proc tst {a b args} {
	set opts [dict create {*}$args]
	if {[dict exists $opts -a]} {
		puts "-a is [dict get $opts -a]"
	}
	puts "${a} ${b} ${opts}"
}

namespace eval tku::canv::point {
	variable ppos

	proc prep {canv} {
		$canv bind tku:canv:point <Button-1> {set tku::canv::point::ppos "%x %y"}
		$canv bind tku:canv:point <B1-Motion> {
			lassign ${tku::canv::point::ppos} x y
			%W move current [expr %x-$x] [expr %y-$y]
			set tku::canv::point::ppos "%x %y"
		}
	}
}
