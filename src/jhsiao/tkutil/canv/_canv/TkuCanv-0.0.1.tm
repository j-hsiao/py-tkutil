# Wrap existing tk objects for extra functionality.
# These do not automatically create/destroy.
package require Tk
package require TkuPoint

namespace eval tku {
	oo::class create Canvas {
		variable canvas
		constructor {canv} { set canvas $canv }
		method setup {} {
			tku::Point setup $canvas
		}
	}
}
