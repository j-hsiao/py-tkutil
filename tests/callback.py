import tkinter as tk

from jhsiao.tkutil import callback

def check(X, Y, x, y, T):
    pass

subs, cvt = callback.tcl_args(check)
assert subs == list('XYxyT')

c = callback.Callback(check, subs, cvt)
print(c.name)
print(c.script)
print(c)


def check(X, Y, x, y, T, someotherarg):
    pass

subs, cvt = callback.tcl_args(check)
assert subs == list('XYxyT')

c = callback.Callback(check, subs, cvt)
print(c.name)
print(c.script)
print(c)

class Dummy(object):
    info = 'class'
    def __init__(self, info='instance'):
        self.info = info

    @callback.callback('<Button-1>', '.')
    def x(self, x, y, *args):
        print(self.info, x, y, args)
        assert isinstance(x, int)
        assert isinstance(y, int)
        return self.info, x, y, args

    @callback.callback('<Shift-Button-1>', '.')
    @classmethod
    def y(cls, x, y, *args):
        print(cls.info, x, y, args)
        assert isinstance(x, int)
        assert isinstance(y, int)
        return cls.info, x, y, args

    @callback.callback('<Control-Shift-Button-1>', '.')
    @staticmethod
    def z(x, y, *args):
        print(x, y, args)
        assert isinstance(x, int)
        assert isinstance(y, int)
        return 'static', x, y, args

Dummy.info = Dummy.__name__

class Dummy2(Dummy):
    pass
Dummy2.info = Dummy2.__name__

inst = Dummy()

assert Dummy.z is Dummy.z
assert inst.z is Dummy.z

a = inst.x
b = inst.x
assert a is not b
assert str(a) == str(b)
assert a.name == b.name

a = Dummy.y
b = Dummy.y
assert a is not b
assert str(a) == str(b)
assert a.name == b.name

a = Dummy.y
b = Dummy2.y
assert a is not b
assert str(a) != str(b)
assert a.name != b.name

a = Dummy2.y
b = Dummy2.y
assert a is not b
assert str(a) == str(b)
assert a.name == b.name


assert inst.x(1,2) == (inst.info, 1, 2, ())
assert inst.y(1,2) == (Dummy.info, 1, 2, ())
assert inst.z(1,2) == ('static', 1, 2, ())
assert Dummy.x(inst, 1,2) == (inst.info, 1, 2, ())
assert Dummy.y(1,2) == (Dummy.info, 1, 2, ())
assert Dummy.z(1,2) == ('static', 1, 2, ())
assert str(inst.x) == str(inst.x)

r = tk.Tk()
r.withdraw()

r << inst.x << Dummy.y << Dummy2.y << Dummy.z

# empty tuple python return is parsed as empty string by r.call.
assert r.call(inst.x, 1, 2) == (inst.info, 1, 2, '')
assert r.call(Dummy.y, 1, 2, 'extra1') == (Dummy.info, 1, 2, ('extra1',))
assert r.call(Dummy2.y, 1, 2, 'extra1', 'extra 2') == (Dummy2.info, 1, 2, ('extra1', 'extra 2'))
assert r.call(Dummy.z, 1, 2, 'extra1', 'extra 2', 'extra3') == ('static', 1, 2, ('extra1', 'extra 2', 'extra3'))

r.deiconify()
r.bind('<Escape>', 'destroy .')

inst.x.bind(r)
inst.y.bind(r)
inst.z.bind(r)
Dummy2.y.bind(r, '<Control-Button-1>')

@callback.callback('<Control-Button-1>', '.')
def before(time, serial, button):
    print('before action!', (time, serial, button))

@callback.callback('<Control-Button-1>', '.')
def after(time, serial, button):
    print('after action!', (time, serial, button))

assert r.bind('<Control-Button-1>') == Dummy2.y.bscript
after.bind(r, op='+')
assert r.bind('<Control-Button-1>') == ' '.join([Dummy2.y.bscript, after.bscript])

after.unbind(r)
assert r.bind('<Control-Button-1>') == Dummy2.y.bscript

Dummy2.y.unbind(r, '<Control-Button-1>')
assert r.bind('<Control-Button-1>') == ''

Dummy2.y.bind(r, '<Control-Button-1>')
assert r.bind('<Control-Button-1>') == Dummy2.y.bscript

after.bind(r, op='+')
assert r.bind('<Control-Button-1>') == ' '.join([Dummy2.y.bscript, after.bscript])

after.bind(r, op='9')
assert r.bind('<Control-Button-1>') == ' '.join([Dummy2.y.bscript, after.bscript])

before.bind(r, op='[')
assert r.bind('<Control-Button-1>') == ' '.join([before.bscript, Dummy2.y.bscript, after.bscript])

before.bind(r, op='0')
assert r.bind('<Control-Button-1>') == ''

Dummy2.y.bind(r, '<Control-Button-1>')
before.bind(r, op='[')
after.bind(r, op='+')
assert r.bind('<Control-Button-1>') == ' '.join([before.bscript, Dummy2.y.bscript, after.bscript])


# fewer converters than args
# remainders should remain as strs.
@callback.Function.wrap(int, int)
def checkit(*args):
    return args
r << checkit
assert r.call(checkit, 1, 2, 3) == (1,2,'3')


l = tk.Label(r, text='Escape to finish\nrawclick: instance\nshift+click: Dummy\ncontrol+click: Dummy2\nshift+control+click: static')
l.grid(row=0, column=0, sticky='nsew')


@callback.validator()
def numonly(before, after, change):
    print(repr(before), '-->', repr(after))
    return change.isdigit()
r << numonly
e = tk.Entry(r, validatecommand=numonly.script, validate='all')
e.grid(row=1, column=0, sticky='nsew')

r.minsize(300,300)
r.call('after', 10000, 'destroy .')
r.mainloop()
print('pass')
