import functools
import logging
lg = logging.getLogger(__name__)

class Function(object):
    """A function that can be called in python or tcl."""

    def __init__(self, func, cvt):
        self.func = func
        self.cvt = cvt

    def __str__(self):
        """Return the Tcl command name."""
        return self.name

    def __getattr__(self, attr):
        try:
            if attr == 'name':
                func = self.func
                sf = getattr(func, '__self__', None)
                parts = [
                    getattr(func, '__module__', '__python__'),
                    getattr(func, '__name__', '__unknown__'),
                ]
                if sf is None:
                    parts.append(str(id(func)))
                else:
                    parts.append(str(id(getattr(func, '__func__', func))))
                    parts.append(str(id(sf)))
                ret = self.name = '.'.join(parts)
                return ret
        except Exception:
            lg.exception('Function attr calc error: %s', attr)
        try:
            return super(Function, self).__getattr__(attr)
        except AttributeError:
            raise AttributeError(attr)

    def __call__(self, *args, **kwargs):
        return self.func(*args, **kwargs)

    def tcall(self, *args):
        try:
            it = iter(args)
            args = [cvt(item) for cvt, item in zip(self.cvt, it)]
            args.extend(it)
            return self.func(*args)
        except Exception:
            lg.exception('Error calling %s with %s', self.name, args)
            raise

    def register(self, tk):
        """Register this function with tk instance.

        After registration, str(self) can be used as a Tcl command.
        """
        tk.createcommand(self.name, self.tcall)
    def unregister(self, tk):
        """Unregister this function with tk instance."""
        tk.deletecommand(self.name)

    def __rlshift__(self, tk):
        """Register with tk << Function syntax."""
        self.register(tk)
        return tk
    def __rrshift(self, tk):
        """Unregister with tk >> Function syntax."""
        self.unregister(tk)
        return tk

    @staticmethod
    def _wrap(cvt, func):
        return Function(func, cvt)
    @staticmethod
    def wrap(*cvt):
        """Return a function decorator."""
        return functools.partial(Function._wrap, cvt)
