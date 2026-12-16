import pygame

from robot import RobotState


def draw_robot(screen: pygame.Surface, state: RobotState) -> None:
    body = pygame.Surface((40, 30), pygame.SRCALPHA)
    body.fill("green")
    rect = body.get_rect()
    pygame.draw.line(body, "white", rect.center, (rect.right - 1, rect.centery), 3)

    rotated = pygame.transform.rotate(body, state.theta)
    center = (round(state.x), round(state.y))
    screen.blit(rotated, rotated.get_rect(center=center))
