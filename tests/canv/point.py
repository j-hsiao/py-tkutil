import tkinter as tk

from jhsiao.tkutil.canv import canv

r = tk.Tk()
canv.load(r)
c = tk.Canvas(r)
c.grid()

o1 = c.create_oval(50, 50, 70, 70, tags=('a', 'b', 'c'))
r.eval(
    f'''
    set pt [tku::Point new {c} {o1}]
    '''
)

r.bind('<Escape>', 'destroy .')
r.call('after', 1000, '$pt moveto 100 100')

r.mainloop()
