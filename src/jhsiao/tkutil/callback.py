import functools
import inspect
import itertools
import logging
import platform
import tkinter as tk
import types

from jhsiao.tkutil import function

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

class Callback(function.Function):
    def __init__(self, tags, events, func, codes, cvt):
        super(Callback, self).__init__(func, cvt)
        self.tags = tags
        self.events = events
        self.codes = codes

    def bind(self, tk, *specs):
        """Bind this callback to each of combination of tags/events.

        tk: the tk instance.
        specs: specs to override current ones.  If an event sequence
        begins with +, then add to the binding, else overwrite.
        """
        self.register(tk)

        tags, events, _ = parse_specs(specs)
        tags = tags if tags else self.tags
        events = events if events else self.events
        for tag in tags:
            for event in events:
                if event.startswith('+'):
                    event = event[1:]
                    orig = tk.bind_class(tag, event)
                    if orig and orig.strip():
                        if orig.rstrip().endswith(';'):
                            tk.bind_class(tag, event,  ' '.join([orig, self.bscript]))
                        else:
                            tk.bind_class(tag, event,  '; '.join([orig, self.bscript]))
                        continue
                    else:
                        print('add but orig was empty')
                tk.bind_class(tag, event, self.bscript)

    def unbind(self, tk, *specs):
        """Unbind this callback from tk instance.

        specs is same as `self.bind()`
        If an event sequence begins with '+', then remove only this
        binding. Otherwise remove all.
        """
        tags, events, _ = parse_specs(specs)
        tags = tags if tags else self.tags
        events = events if events else self.events
        for tag in tags:
            for event in events:
                if event.startswith('+'):
                    event = event[1:]
                    cur = tk.bind_class(tag, event)
                    if self.bscript in cur:
                        before, after = cur.split(self.bscript, 1)
                        tk.bind_class(
                            tag, event, ' '.join([before.rstrip(), after.lstrip()])
                        )
                else:
                    tk.unbind_class(tag, event)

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
                ret = self.bscript = 'if {{"[{}]" == "break"}} {{break}}'.format(self.script)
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

def _callback(tags, events, cvt, func):
    _func = func
    if isinstance(func, (staticmethod, classmethod)):
        _func = func.__func__
    subs, cvts = tcl_args(_func)
    return Callback(tags, events, func, subs, (cvt if cvt else cvts))

def parse_specs(specs):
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
    """Create a decorator for a function.

    spec can be:
    * a bind tag string
    * an event binding sequence
    * a conversion function for an argument.
    Items are classified sequentially and placed into corresponding list.
    Sequence of conversion functions will replace the auto-parsed one.
    """
    return functools.partial(_callback, *parse_specs(specs))
