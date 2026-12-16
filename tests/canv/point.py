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
try {
    tku::with [tku::Point new %W current] pt
    puts "point is at [$pt x] [$pt y]"
    puts "  bbox: [$pt bbox]"
    puts "  pt0: [$pt point 0]"
    puts "  pt1: [$pt point 1]"
    $pt move 10 0
    $pt radius [expr [$pt radius]+1]
} on error {e} {
    puts "Error! $e"
} finally {
    $pt destroy
}
''')

r.bind('<Escape>', 'destroy .')
r.call('after', 1000, 'try {$pt moveto 100 100} on error {e} {puts $e}')

r.mainloop()
