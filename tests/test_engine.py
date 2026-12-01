import unittest
from robocode import Arena, Command
from robocode.bots import Tracker, Spinner
from robocode.engine import Bullet, angle_diff

class Static:
    def __init__(self,c=Command()): self.c=c
    def step(self,o): return self.c

class EngineTests(unittest.TestCase):
    def arena(self,a=Command(),b=Command(),ticks=10):
        arena=Arena({'a':Static(a),'b':Static(b)},max_ticks=ticks)
        t,u=arena.tanks
        t.x,t.y,t.heading,t.gun,t.radar=100,100,0,0,0
        u.x,u.y=200,100
        arena._scan()
        return arena
    def test_angle(self): self.assertEqual(angle_diff(5,355),10)
    def test_movement_and_independent_rotation(self):
        a=self.arena(Command(move=8,gun_turn=20,radar_turn=45))
        a.step(); t=a.tanks[0]
        self.assertEqual((t.x,t.y,t.heading,t.gun,t.radar),(108,100,0,20,45))
    def test_radar(self):
        a=self.arena(); self.assertEqual(a.tanks[0].scans[0].name,'b')
        a.tanks[0].radar=180; a._scan(); self.assertFalse(a.tanks[0].scans)
    def test_fire_and_hit(self):
        a=self.arena(Command(fire=3)); a.run()
        self.assertEqual(a.tanks[0].energy,97)
        self.assertEqual(a.tanks[1].energy,84)
    def test_wall(self):
        a=self.arena(Command(move=-8)); a.tanks[0].x=18; a.step()
        self.assertEqual(a.tanks[0].x,18); self.assertEqual(a.tanks[0].energy,99.5)
    def test_collision(self):
        a=self.arena(Command(move=8)); a.tanks[1].x=140; a.step()
        self.assertEqual(a.tanks[0].x,100)
    def test_elimination(self):
        a=self.arena(Command(fire=3)); a.tanks[1].energy=10; a.run()
        self.assertEqual(a.winner,'a'); self.assertTrue(a.finished)
    def test_draw(self):
        a=self.arena(ticks=1); a.run(); self.assertIsNone(a.winner)
    def test_replay(self):
        def run():
            a=Arena({'a':Tracker(),'b':Spinner()},seed=42,max_ticks=300); a.run()
            return a.winner,a.tick,[t.energy for t in a.tanks]
        self.assertEqual(run(),run())

if __name__=='__main__': unittest.main()
