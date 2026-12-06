import tkinter as tk
import inspect
import weakref
import types

class BoundCallback(object):
    def __init__(self, func, pre, parent):
        self.func = func
        self.pre = pre
        self.parent = parent

    def __call__(self, *args, **kwargs):
        """Forward arguments to wrapped func."""
        return self.func(*self.pre, *args, **kwargs)

    def __str__(self):
        """Tcl script"""
        pass


class Callback(object):
    """Wrap a function as a callback.

    Callback can be a staticmethod, a classmethod, a function
    """
    def __init__(self, keys):
        self.func = func
        self.insts = None
        self.convert = []
        self.bindclass = isinstance(func, classmethod)
        if isinstance(func, types.FunctionType):
            self.convert.append(self.get_inst)
        elif isinstance(func, (classmethod, staticmethod)):
            self.func = self.func.__class__
        for arg in inspect.signature(
            list(inspect.signature(self.func).parameters)
        ):
            # calculate the conversion function per argname
            # and add to self.convert
            pass
            # TODO

        self.name = 'Callback_{}_{}'.format(
            getattr(self.func, '__name__', 'Unknown'),
            id(self.func))

    def __get__(self, inst, cls):
        r = tk._get_default_root()
        # TODO register callback

        if self.bindclass:
            self.func = classmethod(self.func).__get__(inst, cls)
            self.bindclass = False
        return BoundCallback(self.func)


    def get_inst(self, inst):
        pass

    def __call__(self, func):
        """Wrap a function."""
        pass

    def call(self, *args):
        """Convert str args from tcl interpreter to args.

        Target for tk.createcommand
        """
        return self.func(*[c(a) for c, a in zip(self.convert, args)])

