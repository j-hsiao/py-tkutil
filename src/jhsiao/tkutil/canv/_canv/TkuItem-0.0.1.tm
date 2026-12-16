namespace eval tku {
	# Set vname to obj.
	# Tie obj to scope of vname.
	# vname auto-generated if not given
	proc with {obj {vname {}}} {
		if {![string length $vname]} {
			set vname [regsub -all {:} "[info object class $obj]$obj" {_}]
		}
		uplevel 1 "set {$vname} {$obj}; trace add variable {$vname} unset {try {${obj} destroy} on error {e} {puts \$e}; #}"
	}

	::oo::class create CanvasItem {
		variable canvas id

		constructor {canv id_} {
			set canvas $canv
			set id $id_
		}

		method get {attr} { return [set "[self]::$attr"] }

		method addtag {tag args} {
			if [llength $args] {
				$canvas addtag $tag {*}$args
			} else {
				$canvas addtag $tag withtag $id
			}
		}
		# Return the nth point in coords.
		method point {idx} {
			return [lrange [$canvas coords $id] [expr {$idx*2}] [expr {$idx*2+1}]]
		}
		method bbox {args} {return [$canvas bbox $id {*}$args]}
		method bind {args} {return [$canvas bind $id {*}$args]}
		method coords {args} {return [$canvas coords $id {*}$args]}
		method dchars {args} {return [$canvas dchars $id {*}$args]}
		method delete {args} {return [$canvas delete $id {*}$args]}
		method dtag {args} {return [$canvas dtag $id {*}$args]}
		method focus {args} {return [$canvas focus $id {*}$args]}
		method gettags {args} {return [$canvas gettags $id {*}$args]}
		method icursor {args} {return [$canvas icursor $id {*}$args]}
		method imove {args} {return [$canvas imove $id {*}$args]}
		method index {args} {return [$canvas index $id {*}$args]}
		method insert {args} {return [$canvas insert $id {*}$args]}
		method lower {args} {return [$canvas lower $id {*}$args]}
		method move {args} {return [$canvas move $id {*}$args]}
		method moveto {args} {return [$canvas moveto $id {*}$args]}
		method raise {args} {return [$canvas raise $id {*}$args]}
		method rchars {args} {return [$canvas rchars $id {*}$args]}
		method scale {args} {return [$canvas scale $id {*}$args]}
		method type {args} {return [$canvas type $id {*}$args]}

		method cget {args} {return [$canvas itemcget $id {*}$args]}
		method configure {args} {return [$canvas itemconfigure $id {*}$args]}
	}
}
