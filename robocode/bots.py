from math import atan2, degrees
from .engine import Command, Observation, angle_diff


class Tracker:
    """Sweeps radar, remembers a target bearing, and fires when aimed."""
    def __init__(self):
        self.target = None

    def step(self, o: Observation) -> Command:
        if o.scans:
            self.target = min(o.scans,key=lambda s:s.distance).bearing
        center = degrees(atan2(o.height/2-o.y,o.width/2-o.x))
        if min(o.x,o.y,o.width-o.x,o.height-o.y)<65:
            heading = center
        else:
            heading = (self.target+80) if self.target is not None else o.heading+5
        gun_turn = angle_diff(self.target,o.gun) if self.target is not None else 20
        return Command(move=5,turn=angle_diff(heading,o.heading),gun_turn=gun_turn,
                       radar_turn=45,fire=2 if o.scans and abs(gun_turn)<=20 else 0)


class Spinner:
    def step(self,o: Observation) -> Command:
        return Command(move=5,turn=6,gun_turn=12,radar_turn=45,fire=1)
