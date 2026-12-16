import unittest

import pygame

from renderer import draw_robot
from robot import RobotState


class RobotRenderingTest(unittest.TestCase):
    def test_initial_body_and_forward_line(self) -> None:
        screen = pygame.Surface((800, 600), pygame.SRCALPHA)
        draw_robot(screen, RobotState(x=400, y=300, theta=0))

        self.assertEqual(screen.get_bounding_rect(), pygame.Rect(380, 285, 40, 30))
        self.assertEqual(screen.get_at((390, 300)), pygame.Color("green"))
        self.assertEqual(screen.get_at((410, 300)), pygame.Color("white"))

    def test_position_and_heading_on_next_frame(self) -> None:
        screen = pygame.Surface((800, 600), pygame.SRCALPHA)
        robot = RobotState(x=400, y=300, theta=0)
        draw_robot(screen, robot)

        robot.x, robot.y, robot.theta = 120, 80, 90
        screen.fill((0, 0, 0, 0))
        draw_robot(screen, robot)

        self.assertEqual(screen.get_bounding_rect(), pygame.Rect(105, 60, 30, 40))
        self.assertEqual(screen.get_at((120, 70)), pygame.Color("white"))
        self.assertEqual(screen.get_at((120, 90)), pygame.Color("green"))
