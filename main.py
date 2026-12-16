import pygame

from renderer import draw_robot
from robot import RobotState

pygame.init()

screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Python Robocode")
clock = pygame.time.Clock()
robot = RobotState(x=400, y=300, theta=90)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((30, 40, 50))
    draw_robot(screen, robot)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
