import argparse
from .engine import Arena
from .bots import Tracker, Spinner


def gui(arena):
    import tkinter as tk
    root = tk.Tk()
    root.title('Python Robocode')
    canvas = tk.Canvas(root,width=arena.width,height=arena.height,bg='#17202a',highlightthickness=0)
    canvas.pack()
    label = tk.Label(root,anchor='w')
    label.pack(fill='x')
    from math import cos,sin,radians
    def frame():
        arena.step()
        canvas.delete('all')
        for i,t in enumerate(arena.tanks):
            if not t.alive: continue
            color = ['#58a6ff','#f78166','#56d364'][i%3]
            r = arena.radius
            canvas.create_oval(t.x-r,t.y-r,t.x+r,t.y+r,outline=color,width=3)
            for heading,length,stroke in [(t.heading,16,color),(t.gun,28,'white'),(t.radar,38,'#e3b341')]:
                canvas.create_line(t.x,t.y,t.x+length*cos(radians(heading)),t.y+length*sin(radians(heading)),fill=stroke,width=2)
            canvas.create_text(t.x,t.y+32,text=f'{t.name} {t.energy:.0f}',fill=color)
        for b in arena.bullets:
            canvas.create_oval(b.x-3,b.y-3,b.x+3,b.y+3,fill='#ffd33d',outline='')
        label.config(text=f'Tick {arena.tick} | '+('Winner: '+(arena.winner or 'Draw') if arena.finished else 'Battle running'))
        if not arena.finished: root.after(20,frame)
    frame()
    root.mainloop()


def main():
    p=argparse.ArgumentParser(description='Python Robocode tank battle')
    p.add_argument('--gui',action='store_true')
    p.add_argument('--seed',type=int,default=0)
    p.add_argument('--ticks',type=int,default=3000)
    args=p.parse_args()
    arena=Arena({'Tracker':Tracker(),'Spinner':Spinner()},seed=args.seed,max_ticks=args.ticks)
    if args.gui:
        gui(arena)
    else:
        arena.run()
        print(f'Winner: {arena.winner or "Draw"}; ticks: {arena.tick}')
        for tank in arena.tanks:
            print(f'{tank.name}: {tank.energy:.2f} energy')


if __name__=='__main__': main()
