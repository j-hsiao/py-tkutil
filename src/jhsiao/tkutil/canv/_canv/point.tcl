package require Tk
package provide tku:canv:point 0.0.1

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
