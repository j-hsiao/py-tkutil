# Wrap existing tk objects for extra functionality.
# These do not create/destroy.

package require Tk
package provide tku:canv 0.0.1

package require tku:canv:point

namespace eval tku {
	oo::class create WidgetWrapper {
		variable _name
		constructor {name} { set _name $name }
		method name {} {return $_name}
	}

	oo::class create Canvas {
		superclass tku::WidgetWrapper
		variable {*}[info class variables tku::WidgetWrapper]

		method setup {} {
			tku::Point setup $_name
		}

	}
}
