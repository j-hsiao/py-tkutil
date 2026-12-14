import tkinter as tk

from jhsiao.tkutil.canv import canv

r = tk.Tk()
canv.load(r)
c = tk.Canvas(r)
c.grid()

o1 = c.create_oval(50, 50, 70, 70, tags=('a', 'b', 'c'), outline='green')
r.eval(
    f'''
    set pt [tku::Point new {c} {o1}]
    set pt2 [tku::Point new {c}]
    tku::Point setup {c}
    $pt setup

    puts "radius: [$pt radius]"
    puts "position: [$pt x] [$pt y]"
    '''
)

c.addtag('tkuPoint', 'withtag', o1)

c.tag_bind(o1, '<Double-Button-1>', '''
set pt [tku::Point new %W current]
try {
    puts "point is at [$pt "
} finally {
    $pt destroy
}
''')

r.bind('<Escape>', 'destroy .')
r.call('after', 1000, '$pt moveto 100 100')

r.mainloop()
