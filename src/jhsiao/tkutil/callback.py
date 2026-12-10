import functools
import inspect
import itertools
import logging
import platform
import tkinter as tk
import types

from jhsiao.tkutil.function import Function

lg = logging.getLogger(__name__)

class BoundCallback(object):
    def __init__(self, func, parent):
        self.func = func
        self.parent = parent

    def __call__(self, *args, **kwargs):
        return self.func(*args, **kwargs)

    def __str__(self):
        """Tcl script"""
        pass

def hexint(s):
    return int(s, 16)

class State(object):
    flags = {
        'shift': 1,
        'caps': 1<<1,
        'control': 1<<2,
        'mod1': 1<<3,
        'mod2': 1<<4,
        'mod3': 1<<5,
        'mod4': 1<<6,
        'mod5': 1<<7,
        'b1': 1<<8,
        'b2': 1<<9,
        'b3': 1<<10,
        'b4': 1<<11,
        'b5': 1<<12,
        'alt': 1<<17,
    }
    if platform.system() != 'Windows':
        flags['alt'] |= flags['mod1']

    def __init__(self, val):
        if val.isdigit():
            self.val = int(val)
        else:
            self.val = val

    def __getattr__(self, attr):
        v = self.flags.get(attr)
        if v is None:
            ret = self.val == attr
        else:
            ret = self.attr & v
        setattr(self, attr, ret)
        return ret

    def __str__(self):
        if isinstance(self.val, int):
            return '|'.join([k for k,v in self.flags.items() if self.val & v])
        else:
            return self.val

class EvType(object):
    EVENTS = {
        'KeyPress': 2,
        'Key': 2,
        'KeyRelease': 3,
        'ButtonPress': 4,
        'Button': 4,
        'ButtonRelease': 5,
        'Motion': 6,
        'Enter': 7,
        'Leave': 8,
        'FocusIn': 9,
        'FocusOut': 10,
        'Keymap': 11,
        'Expose': 12,
        'GraphicsExpose': 13,
        'NoExpose': 14,
        'Visibility': 15,
        'Create': 16,
        'Destroy': 17,
        'Unmap': 18,
        'Map': 19,
        'MapRequest': 20,
        'Reparent': 21,
        'Configure': 22,
        'ConfigureRequest': 23,
        'Gravity': 24,
        'ResizeRequest': 25,
        'Circulate': 26,
        'CirculateRequest': 27,
        'Property': 28,
        'SelectionClear': 29,
        'SelectionRequest': 30,
        'Selection': 31,
        'Colormap': 32,
        'ClientMessage': 33,
        'Mapping': 34,
        'VirtualEvent': 35,
        'Activate': 36,
        'Deactivate': 37,
        'MouseWheel': 38,
    }

    def __init__(self, val):
        self.val = int(val)

    def __eq__(self, other):
        if isinstance(other, EvType):
            return self.val == other.val
        else:
            return self.val == other or self.val == self.EVENTS.get(other, -1)

def tkbool(s):
    return (s in ('0', 'no', 'false')) or bool(s)

# percent subs, argnames: (sub, convert)
subs = {
    ('serial', 'serialnum', ): ('#', int),
    ('A', 'chr', ): ('A', str),
    ('a', 'above', ): ('a', str),
    ('B', 'border', 'borderwidth'): ('B', int),
    ('b', 'button', 'mousebutton'): ('b', int),
    ('c', 'count'): ('c', int),
    ('D', 'delta'): ('D', int),
    ('d', 'data'): ('d', str),
    ('E', 'sendevent'): ('E', int),
    ('f', 'focus'): ('f', tkbool),
    ('h', 'height'): ('h', int),
    ('i', 'hex'): ('i', hexint),
    ('k', 'keycode'): ('k', int),
    ('K', 'keysym'): ('K', str),
    ('M', 'matched_binds'): ('M', int),
    ('m', 'mode'): ('m', str),
    ('N', 'keynum'): ('N', int),
    ('o', 'override'): ('o', tkbool),
    ('P', 'property'): ('P', str),
    ('p', 'place'): ('p', str),
    ('R', 'root'): ('R', str),
    ('s', 'state'): ('s', State),
    ('S', 'subwindow'): ('S', hexint),
    ('T', 'evtype'): ('T', EvType),
    ('t', 'time', 'msec'): ('t', int),
    ('W', 'widget'): ('W', str),
    ('w', 'width'): ('w', int),
    ('X', 'rootx'): ('X', int),
    ('Y', 'rooty'): ('Y', int),
    ('x',): ('x', int),
    ('y',): ('y', int),
}
subs = {
    name: info
    for names, info in subs.items()
    for name in names
}

try:
    inspect.signature
    def args(f):
        return list(inspect.signature(f).parameters)
except AttributeError:
    def args(f):
        if isinstance(f, functools.partial):
            return args(f.func)[len(f.args):]
        else:
            offset = getattr(f, '__self__', None) is not None
            try:
                return inspect.getargspec(f).args[offset:]
            except Exception:
                return inspect.getargspec(f.__call__).args[1:]

def identity(x):
    return x
def tcl_args(f):
    """Return substitution code list and conversion func list.

    Codes and funcs are determined by the argument name which should match
    a key in `subs`, one of the %* script substitutions in a tk binding.
    On the first non-match, stop parsing args.  All remaining args are
    assigned no code and the identity conversion function.

    Trailing sequence of unrecognized arguments will have no corresponding
    codes/funcs.
    Any other unrecognized arg will have None as code and identity as
    conversion function.
    """
    codes = []
    funcs = []
    for arg in args(f):
        code, func = subs.get(arg, (None, identity))
        codes.append(code)
        funcs.append(func)
    while codes and codes[-1] is None:
        funcs.pop()
        codes.pop()
    return codes, funcs

class Callback(Function):
    def __init__(self, tags, events, func, codes, cvt):
        super(Callback, self).__init__(func, cvt)
        self.tags = tags
        self.events = events
        self.codes = codes

    def bind(self, tk, *specs, **kwargs):
        """Bind this callback to each of combination of tags/events.

        tk: the tk instance.
        specs: specs to override current ones.  If an event sequence
        begins with +, then add to the binding, else overwrite.

        kwargs:
        op: str
            ''  overwrite any existing bindings (the default).
            '+' Add at end of existing bindings.
            '[' Add at beginning of existing bindings.
            '-' Remove the first instance of this binding.
                NOTE: This is a dumb removal.  Generally, it should work,
                but if the bind script has been manipulated to be more complex,
                it might not work.
            '0' Delete entire binding, leaving it empty.
        register: bool, default True.  Call self.register() if the default
                  operation is not removal.
        """
        tags, events, _ = parse_specs(specs)
        tags = tags if tags else self.tags
        events = events if events else self.events
        default = str(kwargs.get('op', ''))
        if kwargs.get('register', True) and default != '-':
            self.register(tk)
        for tag in tags:
            for event in events:
                mid = event.find('<')
                if mid > 0:
                    op = event[:mid]
                    event = event[mid:]
                else:
                    op = default
                if op in ('+', '['):
                    orig = tk.bind_class(tag, event)
                    if orig and orig.strip():
                        if op == '+':
                            sep = ' ' if orig.rstrip().endswith(';') else '; '
                            tk.bind_class(tag, event,  sep.join([orig, self.bscript]).strip())
                        else:
                            tk.bind_class(tag, event,  ' '.join([self.bscript, orig]).strip())
                        continue
                elif op == '-':
                    orig = tk.bind_class(tag, event)
                    if self.bscript in orig:
                        newscript = ' '.join(filter(
                            None, [_.strip() for _ in orig.split(self.bscript, 1)]))
                        tk.bind_class(tag, event, newscript)
                    continue
                elif op == '0':
                    tk.unbind_class(tag, event)
                    continue
                elif op:
                    lg.warning(
                        'Unknown bind operation %r. Ignore binding %r for %r',
                        op, event, tag)
                    continue
                tk.bind_class(tag, event, self.bscript)
        return self

    def unbind(self, tk, *specs, **kwargs):
        """Same as self.bind(), but default operation is '-'."""
        kwargs.setdefault('op', '-')
        return self.bind(tk, *specs, **kwargs)

    def __getattr__(self, attr):
        try:
            if attr == 'script':
                parts = [self.name]
                codes = self.codes
                if None in codes:
                    codes = codes[:codes.index(None)]
                parts.extend(codes)
                ret = self.script = ' %'.join(parts)
                return ret
            elif attr == 'bscript':
                ret = self.bscript = self.script.join(['if {"[', ']" == "break"} {break};'])
                return ret
        except Exception:
            lg.exception('Callback attr calculation error: %s', attr)
        return super(Callback, self).__getattr__(attr)

    def __get__(self, inst, tp):
        try:
            nfunc = self.func.__get__(inst, tp)
        except Exception:
            return self
        if getattr(nfunc, '__self__', None) is not None:
            return Callback(self.tags, self.events, nfunc, self.codes[1:], self.cvt[1:])
        else:
            return self

    @staticmethod
    def wrap(*specs):
        return callback(*specs)

def _callback(tags, events, cvt, func):
    _func = func
    if isinstance(func, (staticmethod, classmethod)):
        _func = func.__func__
    subs, cvts = tcl_args(_func)
    return Callback(tags, events, func, subs, (cvt if cvt else cvts))

def parse_specs(specs):
    """Parse specs and return (tags, events, cvts)

    tags: str items in spec that are not events.
    events: str items in spec that match '[op]<...>' where op is a
            `Callback.bind` op and <...> is a tk bind event sequence.
    cvts: conversion functions.  There should generally be 1 per
          argument of a wrapped function.
    """
    tags = []
    events = []
    cvts = []
    for spec in specs:
        if callable(spec):
            cvts.append(spec)
        elif spec.endswith('>') and '<' in spec:
            events.append(spec)
        else:
            tags.append(spec)
    return tags, events, cvts

def callback(*specs):
    """Return a decorator for a function.

    This works with instance methods, `classmethod`,
    and `staticmethod` in classes.

    Each spec can be:
    * a bind tag string
    * an event binding sequence ('<event>')
    * a conversion function for an argument.

    Items are classified sequentially and placed into a corresponding
    list maintaining order.  Any provided sequence of conversion
    functions will replace the default one generated from the argnames
    of the decorated function.

    By default, function arguments matching the Tcl bind script
    substitutions or longer name in `subs` will have a default
    conversion function assigned to it.
    Unknown arguments will be left as is and assigned an identity
    function.
    """
    return functools.partial(_callback, *parse_specs(specs))
