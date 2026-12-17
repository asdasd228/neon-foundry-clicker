"""Neon Foundry: an original Python / Tkinter incremental game."""
import json
import math
import random
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox
from core import Game, UPGRADES, compact

SAVE_PATH = Path.home() / '.neon_foundry' / 'save.json'
BG, PANEL, PANEL2, TEXT, MUTED = '#090f20', '#121c34', '#1b2947', '#eef5ff', '#94a6c2'
CYAN, PURPLE, GOLD, GREEN = '#42dfdb', '#aa87ff', '#ffc66b', '#64e7af'


def load_game():
    try:
        if SAVE_PATH.exists(): return Game.from_dict(json.loads(SAVE_PATH.read_text(encoding='utf-8')))
    except (OSError, ValueError, TypeError): pass
    return Game()


class App:
    def __init__(self, root):
        self.root, self.game = root, load_game()
        self.root.title('NEON FOUNDRY | Idle Clicker')
        self.root.geometry('1100x720')
        self.root.minsize(910, 630)
        self.root.configure(bg=BG)
        self.root.protocol('WM_DELETE_WINDOW', self.close)
        self.last = time.monotonic()
        self.last_save = self.last
        self.particles = []
        self.pulse = 0
        self.make_ui()
        self.loop()

    def label(self, parent, text='', size=11, fg=TEXT, bold=False, bg=BG, **kwargs):
        return tk.Label(parent, text=text, fg=fg, bg=bg, font=('Segoe UI',size,'bold' if bold else 'normal'), **kwargs)

    def make_ui(self):
        top = tk.Frame(self.root, bg=BG)
        top.pack(fill='x', padx=30, pady=(22, 10))
        self.label(top,'NEON / FOUNDRY',21,CYAN,True).pack(side='left')
        self.label(top,'INCREMENTAL ENERGY LAB',10,MUTED).pack(side='left',padx=20)
        tk.Button(top,text='СОХРАНИТЬ',command=self.save, bg=PANEL2,fg=TEXT,activebackground=CYAN,relief='flat',bd=0, padx=14,pady=8,cursor='hand2').pack(side='right')
        self.status = self.label(self.root,'',10,MUTED)
        self.status.pack(anchor='w',padx=32)
        body = tk.Frame(self.root,bg=BG)
        body.pack(fill='both',expand=True,padx=25,pady=16)
        left = tk.Frame(body,bg=PANEL)
        left.pack(side='left',fill='both',expand=True,padx=(0,12))
        right = tk.Frame(body,bg=PANEL,width=360)
        right.pack(side='right',fill='y')
        right.pack_propagate(False)
        self.label(left,'ЭНЕРГИЯ',11,MUTED,True,bg=PANEL).pack(pady=(24,4))
        self.energy_label = self.label(left,'0',34,TEXT,True,bg=PANEL)
        self.energy_label.pack()
        self.rate_label = self.label(left,'+0 / сек · +1 за клик',12,GREEN,bg=PANEL)
        self.rate_label.pack(pady=(0,6))
        self.canvas = tk.Canvas(left,bg=PANEL,highlightthickness=0,height=330,cursor='hand2')
        self.canvas.pack(fill='both',expand=True,padx=20)
        self.canvas.bind('<Button-1>', self.do_click)
        self.canvas.bind('<Configure>', lambda _event:self.draw_orb())
        stats=tk.Frame(left,bg=PANEL)
        stats.pack(fill='x',padx=22,pady=14)
        self.stats_label=self.label(stats,'',10,MUTED,bg=PANEL)
        self.stats_label.pack()
        self.label(right,'УЛУЧШЕНИЯ',16,TEXT,True,bg=PANEL).pack(anchor='w',padx=18,pady=(19,12))
        self.upgrade_buttons = {}
        for key, info in UPGRADES.items():
            row=tk.Frame(right,bg=PANEL2, height=75)
            row.pack(fill='x',padx=12,pady=5)
            row.pack_propagate(False)
            item=self.label(row,'',11,TEXT,True,bg=PANEL2,justify='left',anchor='w')
            item.pack(side='left',fill='both',expand=True,padx=12)
            button=tk.Button(row,text='КУПИТЬ',command=lambda k=key:self.purchase(k), bg=CYAN,fg=BG,activebackground=GREEN,font=('Segoe UI',9,'bold'),relief='flat',bd=0,padx=10,cursor='hand2')
            button.pack(side='right',padx=10)
            self.upgrade_buttons[key]=(item,button)
        tk.Frame(right,height=1,bg='#34425e').pack(fill='x',padx=15,pady=13)
        self.label(right,'ПРЕСТИЖ',15,GOLD,True,bg=PANEL).pack(anchor='w',padx=18)
        self.prestige_text=self.label(right,'',10,MUTED,bg=PANEL,justify='left')
        self.prestige_text.pack(anchor='w',padx=18,pady=6)
        self.prestige_button=tk.Button(right,text='ПЕРЕЗАПУСТИТЬ С БОНУСОМ',command=self.prestige,bg=PURPLE,fg=BG,relief='flat',bd=0,font=('Segoe UI',10,'bold'),pady=11,cursor='hand2')
        self.prestige_button.pack(fill='x',padx=16,pady=5)
        self.achievements=self.label(right,'',9,MUTED,bg=PANEL,justify='left',wraplength=310)
        self.achievements.pack(anchor='w',padx=18,pady=(15,5))
        self.draw_orb()
        self.refresh()

    def draw_orb(self):
        c=self.canvas
        if c.winfo_width()<20:return
        c.delete('all')
        x,y=c.winfo_width()/2,c.winfo_height()/2
        r=min(c.winfo_width(),c.winfo_height())*.28
        c.create_oval(x-r*1.35,y-r*1.35,x+r*1.35,y+r*1.35,outline='#26485a',width=3)
        c.create_oval(x-r*1.17,y-r*1.17,x+r*1.17,y+r*1.17,outline='#2b7087',width=3)
        c.create_oval(x-r,y-r,x+r,y+r,fill='#125d80',outline=CYAN,width=4)
        c.create_oval(x-r*.77,y-r*.77,x+r*.77,y+r*.77,fill='#167ca0',outline='#72f8ee',width=2)
        c.create_oval(x-r*.42,y-r*.44,x+r*.42,y+r*.40,fill=CYAN,outline='')
        c.create_text(x,y,text='⚡',font=('Segoe UI Symbol', min(72,round(r*.75)),'bold'),fill=BG)
        c.create_text(x,y+r*1.53,text='НАЖМИ, ЧТОБЫ ЗАРЯДИТЬ',fill=MUTED,font=('Segoe UI',10,'bold'))
        for p in self.particles:
            c.create_text(p[0],p[1],text=f'+{compact(p[2])}',fill=GOLD,font=('Segoe UI',14,'bold'))

    def do_click(self,event):
        amount=self.game.click()
        self.particles.append([event.x + random.randint(-15,15),event.y,amount,time.monotonic()])
        self.particles=self.particles[-12:]
        self.refresh()

    def purchase(self,key):
        if self.game.buy(key): self.refresh()

    def prestige(self):
        gain=self.game.prestige_gain
        if not gain:return
        if messagebox.askyesno('Престиж',f'Сбросить текущую энергию и улучшения ради +{gain} кристаллов?\nКаждый кристалл даёт +10% к доходу.'):
            self.game.prestige()
            self.save()
            self.refresh()

    def refresh(self):
        game=self.game
        self.energy_label.config(text=compact(game.energy))
        self.rate_label.config(text=f'+{compact(game.cps)} / сек  ·  +{compact(game.click_power)} за клик')
        self.stats_label.config(text=f'Всего кликов: {game.total_clicks}     Получено энергии: {compact(game.lifetime_energy)}     Кристаллы: {game.shards}')
        self.status.config(text=f'Множитель дохода ×{game.multiplier:.1f}  ·  Сохранение локально')
        for key,(item,button) in self.upgrade_buttons.items():
            info=UPGRADES[key]
            price=game.price(key)
            bonus=f'+{info["cps"]}/сек' if info['cps'] else '+1 за клик'
            item.config(text=f'{info["name"]}  [ур. {game.levels[key]}]\n{bonus}  ·  Цена: {compact(price)}')
            button.config(state='normal' if game.energy>=price else 'disabled',bg=CYAN if game.energy>=price else '#506078')
        self.prestige_text.config(text=f'Кристаллов: {game.shards}  ·  Доступно получить: +{game.prestige_gain}\nПервый кристалл после 100 000 энергии за всё время')
        self.prestige_button.config(state='normal' if game.prestige_gain else 'disabled')
        self.achievements.config(text=f'Достижения: {len(game.achievements)} из 5  ·  '+', '.join(game.achievements))

    def loop(self):
        now=time.monotonic()
        dt=now-self.last
        self.last=now
        self.game.tick(dt)
        self.particles=[p for p in self.particles if now-p[3]<0.8]
        for p in self.particles:p[1]-=1.6
        self.draw_orb()
        self.refresh()
        if now-self.last_save>15:
            self.save()
            self.last_save=now
        self.root.after(70,self.loop)

    def save(self):
        try:
            SAVE_PATH.parent.mkdir(parents=True,exist_ok=True)
            temp=SAVE_PATH.with_suffix('.tmp')
            temp.write_text(json.dumps(self.game.to_dict(),ensure_ascii=False,indent=2),encoding='utf-8')
            temp.replace(SAVE_PATH)
        except OSError as exc:
            messagebox.showwarning('Сохранение',f'Не удалось сохранить игру: {exc}')

    def close(self):
        self.save()
        self.root.destroy()


if __name__=='__main__':
    root=tk.Tk()
    App(root)
    root.mainloop()
