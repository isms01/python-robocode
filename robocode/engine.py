"""Deterministic, tick-based 2D tank battle engine."""
from dataclasses import dataclass, field
from math import atan2, cos, sin, radians, degrees, hypot
from random import Random
from typing import Protocol


def angle_diff(target: float, current: float) -> float:
    return (target - current + 180) % 360 - 180


def clamp(value: float, limit: float) -> float:
    return max(-limit, min(limit, value))


@dataclass(frozen=True)
class Command:
    move: float = 0
    turn: float = 0
    gun_turn: float = 0
    radar_turn: float = 0
    fire: float = 0


@dataclass(frozen=True)
class Scan:
    name: str
    distance: float
    bearing: float  # absolute degrees, +x = 0, +y = 90
    energy: float


@dataclass(frozen=True)
class Observation:
    tick: int
    x: float
    y: float
    heading: float
    gun: float
    radar: float
    energy: float
    heat: float
    scans: tuple[Scan, ...]
    width: int
    height: int


class Bot(Protocol):
    def step(self, obs: Observation) -> Command: ...


@dataclass
class Tank:
    name: str
    bot: Bot
    x: float
    y: float
    heading: float = 0
    gun: float = 0
    radar: float = 0
    energy: float = 100
    heat: float = 0
    scans: tuple[Scan, ...] = field(default_factory=tuple)

    @property
    def alive(self) -> bool:
        return self.energy > 0


@dataclass
class Bullet:
    owner: str
    x: float
    y: float
    heading: float
    power: float


def segment_hit(x1, y1, x2, y2, x, y, radius):
    dx, dy = x2-x1, y2-y1
    d = dx*dx + dy*dy
    if d == 0:
        return 0 if hypot(x-x1,y-y1) <= radius else None
    t = ((x-x1)*dx + (y-y1)*dy)/d
    t = max(0, min(1, t))
    if hypot(x-(x1+t*dx), y-(y1+t*dy)) <= radius:
        return t
    return None


class Arena:
    radius = 18

    def __init__(self, bots: dict[str, Bot], width=800, height=600, seed=0, max_ticks=3000):
        if len(bots) < 2 or width < 120 or height < 120 or max_ticks < 1:
            raise ValueError('Need 2+ bots, arena at least 120x120, and positive max_ticks')
        self.width, self.height, self.max_ticks = width, height, max_ticks
        self.tick = 0
        self.bullets: list[Bullet] = []
        self.tanks: list[Tank] = []
        self.finished = False
        self.winner: str | None = None
        rng = Random(seed)
        for name, bot in bots.items():
            for _ in range(1000):
                x, y = rng.uniform(40,width-40), rng.uniform(40,height-40)
                if all(hypot(x-t.x,y-t.y) >= 2*self.radius for t in self.tanks):
                    break
            else:
                raise ValueError('Cannot place all tanks without overlap')
            h = rng.uniform(0,360)
            self.tanks.append(Tank(name,bot,x,y,h,h,h))
        self._scan()

    def _scan(self):
        for tank in self.tanks:
            tank.scans = tuple(Scan(other.name, hypot(other.x-tank.x,other.y-tank.y), bearing, other.energy)
                for other in self.tanks if other is not tank and other.alive
                for bearing in [degrees(atan2(other.y-tank.y,other.x-tank.x)) % 360]
                if tank.alive and abs(angle_diff(bearing,tank.radar)) <= 25)

    def step(self):
        if self.finished:
            return
        # All bots observe the same pre-action state.
        commands = [(t,t.bot.step(Observation(self.tick,t.x,t.y,t.heading,t.gun,t.radar,t.energy,t.heat,t.scans,self.width,self.height))) for t in self.tanks if t.alive]
        previous = {t.name:(t.x,t.y) for t,_ in commands}
        for t,c in commands:
            t.heading = (t.heading+clamp(c.turn,10))%360
            t.gun = (t.gun+clamp(c.gun_turn,20))%360
            t.radar = (t.radar+clamp(c.radar_turn,45))%360
            speed = clamp(c.move,8)
            x,y = t.x+speed*cos(radians(t.heading)),t.y+speed*sin(radians(t.heading))
            t.x = max(self.radius,min(self.width-self.radius,x))
            t.y = max(self.radius,min(self.height-self.radius,y))
            if (x,y) != (t.x,t.y):
                t.energy = max(0,t.energy-0.5)
            t.heat = max(0,t.heat-0.1)
        # Reject overlapping movement; iterate until no new rejections.
        changed = True
        while changed:
            changed = False
            for i,(a,_) in enumerate(commands):
                for b,_ in commands[i+1:]:
                    if hypot(a.x-b.x,a.y-b.y) < 2*self.radius:
                        for t in (a,b):
                            if (t.x,t.y) != previous[t.name]:
                                t.x,t.y = previous[t.name]
                                changed = True
        for t,c in commands:
            if t.alive and c.fire >= 0.1 and t.heat <= 1e-9:
                p = min(3,c.fire)
                if t.energy > p:
                    t.energy -= p
                    t.heat = 1+p/5
                    self.bullets.append(Bullet(t.name,t.x,t.y,t.gun,p))
        remaining = []
        damage = {t.name:0.0 for t in self.tanks}
        for b in self.bullets:
            speed = 20-3*b.power
            x,y = b.x+speed*cos(radians(b.heading)),b.y+speed*sin(radians(b.heading))
            hits = [(u,t) for t in self.tanks if t.alive and t.name!=b.owner
                    for u in [segment_hit(b.x,b.y,x,y,t.x,t.y,self.radius)] if u is not None]
            if hits:
                _,target = min(hits,key=lambda hit:hit[0])
                damage[target.name] += 4*b.power+max(0,2*(b.power-1))
            elif 0 <= x <= self.width and 0 <= y <= self.height:
                b.x,b.y=x,y
                remaining.append(b)
        self.bullets = remaining
        for t in self.tanks:
            t.energy = max(0,t.energy-damage[t.name])
        self.tick += 1
        self._scan()
        alive = [t for t in self.tanks if t.alive]
        if len(alive)<=1 or self.tick>=self.max_ticks:
            self.finished = True
            ranked = sorted(alive,key=lambda t:t.energy,reverse=True)
            self.winner = ranked[0].name if ranked and (len(ranked)==1 or ranked[0].energy>ranked[1].energy+1e-9) else None

    def run(self):
        while not self.finished:
            self.step()
        return self.winner
