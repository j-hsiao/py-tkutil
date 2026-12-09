from jhsiao.tkutil.function import Function
import functools
def add(a, b):
    return a + b

if __name__ == '__main__':
    f = Function(add, [int, int])
    import tkinter as tk
    r = tk.Tk()
    r.createcommand(str(f), f.tcall)
    assert f(1,2) == 3
    assert r.call(f, 3, 4) == 7

    f2 = Function(functools.partial(add, 2), [int])
    r.createcommand(str(f2), f2.tcall)
    assert f2(36) == 38
    assert r.call(f2, 103) == 105
    try:
        print('Expect an error: missing argument')
        r.call(f, 103) == 105
    except Exception:
        pass
    else:
        assert False, 'This should never happen.'
    print('pass')
