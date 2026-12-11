import os
def pkgpath(r, modpath, relname, *packages):
    """Add a package to Tcl auto_path."""
    tclpkg = os.path.join(os.path.dirname(modpath), relname)
    r.call('pkg_mkIndex', tclpkg)
    r.call('lappend', 'auto_path', tclpkg)
    for pkg in packages:
        r.call('package', 'require', pkg)
