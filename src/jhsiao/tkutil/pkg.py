import os
def pkgpath(r, modpath, relname, *packages):
    """Add a package to Tcl auto_path."""
    tclpkg = os.path.join(os.path.dirname(modpath), relname)
    r.call('::tcl::tm::add', tclpkg)
    for pkg in packages:
        r.call('package', 'require', pkg)
