"""Pure gameplay logic for Neon Foundry (no UI dependencies)."""
from dataclasses import dataclass, field
from math import floor

UPGRADES = {
    'cursor': {'name':'Автокликер', 'base':15, 'growth':1.16, 'cps':0.2, 'click':0},
    'drone': {'name':'Дрон', 'base':100, 'growth':1.17, 'cps':1.5, 'click':0},
    'reactor': {'name':'Реактор', 'base':1100, 'growth':1.18, 'cps':12, 'click':0},
    'lab': {'name':'Лаборатория', 'base':12000, 'growth':1.19, 'cps':85, 'click':0},
    'amplifier': {'name':'Усилитель клика', 'base':50, 'growth':1.35, 'cps':0, 'click':1},
}


def compact(value):
    if value < 1000:
        return f'{value:,.1f}'.replace(',', ' ') if value < 100 else f'{value:,.0f}'.replace(',', ' ')
    for threshold, symbol in [(1e12, 'T'), (1e9, 'B'), (1e6, 'M'), (1e3, 'K')]:
        if value >= threshold:
            return f'{value/threshold:.2f}{symbol}'
    return str(value)


@dataclass
class Game:
    energy: float = 0
    lifetime_energy: float = 0
    total_clicks: int = 0
    shards: int = 0
    total_shards: int = 0
    levels: dict = field(default_factory=lambda: {key:0 for key in UPGRADES})
    achievements: list = field(default_factory=list)

    @property
    def multiplier(self):
        return 1 + self.shards * 0.1

    @property
    def click_power(self):
        return (1 + self.levels['amplifier']) * self.multiplier

    @property
    def cps(self):
        return sum(info['cps'] * self.levels[key] for key, info in UPGRADES.items()) * self.multiplier

    def click(self):
        amount = self.click_power
        self.energy += amount
        self.lifetime_energy += amount
        self.total_clicks += 1
        self.check_achievements()
        return amount

    def price(self, key):
        info = UPGRADES[key]
        return int(floor(info['base'] * (info['growth'] ** self.levels[key])))

    def buy(self, key):
        if key not in UPGRADES:
            return False
        price = self.price(key)
        if self.energy + 1e-8 < price:
            return False
        self.energy -= price
        self.levels[key] += 1
        self.check_achievements()
        return True

    def tick(self, dt):
        if dt < 0: return
        gain = self.cps * min(dt, 1.0)
        self.energy += gain
        self.lifetime_energy += gain
        self.check_achievements()

    @property
    def prestige_gain(self):
        # lifetime energy drives permanent progression; 100k is first milestone
        return max(0, int((self.lifetime_energy / 100000) ** 0.5) - self.total_shards)

    def prestige(self):
        gain = self.prestige_gain
        if gain <= 0: return False
        self.shards += gain
        self.total_shards += gain
        self.energy = 0
        self.levels = {key:0 for key in UPGRADES}
        self.check_achievements()
        return True

    def check_achievements(self):
        checks = [
            ('first_click', self.total_clicks >= 1),
            ('hundred_clicks', self.total_clicks >= 100),
            ('first_upgrade', sum(self.levels.values()) >= 1),
            ('first_thousand', self.lifetime_energy >= 1000),
            ('first_shard', self.total_shards >= 1),
        ]
        for name, unlocked in checks:
            if unlocked and name not in self.achievements: self.achievements.append(name)

    def to_dict(self):
        return {'energy':self.energy,'lifetime_energy':self.lifetime_energy,'total_clicks':self.total_clicks,'shards':self.shards,'total_shards':self.total_shards,'levels':dict(self.levels),'achievements':list(self.achievements)}

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict): return cls()
        def number(key, default=0):
            try: return max(0.0, float(data.get(key, default)))
            except (TypeError, ValueError, OverflowError): return default
        levels = data.get('levels', {})
        if not isinstance(levels, dict): levels = {}
        values = {key:max(0,min(100000,int(levels.get(key,0)))) if str(levels.get(key,0)).isdigit() else 0 for key in UPGRADES}
        achievements = data.get('achievements', [])
        if not isinstance(achievements, list): achievements = []
        return cls(energy=number('energy'), lifetime_energy=number('lifetime_energy'), total_clicks=int(number('total_clicks')), shards=int(number('shards')), total_shards=int(number('total_shards')), levels=values, achievements=[str(x) for x in achievements if isinstance(x,str)][:50])
