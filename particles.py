import pygame


class Particle:
    """Система частиц для эффектов"""
    def __init__(self, x: float, y: float, vel_x: float, vel_y: float, 
                 life: float, color: tuple, size: int):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.life = life
        self.max_life = life
        self.color = color
        self.size = size
        self.gravity = 0.2

    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += self.gravity
        self.life -= 0.016

    @property
    def is_alive(self) -> bool:
        return self.life > 0

    def draw(self, surface: pygame.Surface):
        if self.is_alive:
            pygame.draw.circle(surface, self.color, 
                             (int(self.x), int(self.y)), self.size // 2)


class FloatingText:
    """Всплывающий текст в игре"""
    def __init__(self, x: float, y: float, text: str, color: tuple,
                 duration: float = 2.0, font_size: int = 32):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.duration = duration
        self.elapsed = 0.0
        self.font = pygame.font.Font(None, font_size)
        self.vel_y = -2

    def update(self, delta_time: float):
        self.elapsed += delta_time
        self.y += self.vel_y

    @property
    def is_alive(self) -> bool:
        return self.elapsed < self.duration

    @property
    def alpha(self) -> float:
        return 1.0 - (self.elapsed / self.duration)

    def draw(self, surface: pygame.Surface):
        if self.is_alive:
            text_surface = self.font.render(self.text, True, self.color)
            surface.blit(text_surface, (int(self.x), int(self.y)))