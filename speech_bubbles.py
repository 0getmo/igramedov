import pygame
import random
from constants import *

SMILEY_QUOTES = [
    "Oh yes!",
    "More!",
    "I'm cumming!",
    "Don't stop!",
    "Yes, yes, YES!",
    "I'm so close!",
    "That's it!",
    "Amazing!",
    "Keep going!",
    "Feels so good!",
    "Ahhhhh!",
    "Take me!",
    "Deeper!",
    "Harder!",
    "I love this!",
    "So wet!",
    "Don't tease me!",
    "Make me cum!",
    "You're killing me!",
    "I'm exploding!",
    "YESSS!",
    "Oh God!",
    "Perfect!",
    "More, more!",
    "I can't hold it!",
    "This is insane!",
    "You're the best!",
]

GIRL_QUOTES = [
    "Ohhh!",
    "Yes, baby!",
    "Mmmmm!",
    "You feel amazing!",
    "Don't stop!",
    "I love you!",
    "Harder!",
    "Deeper!",
    "Oh yes!",
    "Cum for me!",
    "That's it!",
    "You're so big!",
    "I'm yours!",
    "More!",
    "AHHHHH!",
]


class SpeechBubble:
    """Облачко со словами"""
    
    def __init__(self, x: float, y: float, text: str, duration: float = 3.0):
        self.x = x
        self.y = y
        self.text = text
        self.duration = duration
        self.elapsed = 0.0
        self.font = pygame.font.Font(None, 20)
        self.alpha = 255

    def update(self, delta_time: float = 0.016):
        """Обновить облачко"""
        self.elapsed += delta_time
        # Исчезает в конце
        if self.elapsed > self.duration * 0.8:
            fade_progress = (self.elapsed - self.duration * 0.8) / (self.duration * 0.2)
            self.alpha = int(255 * (1 - fade_progress))

    @property
    def is_alive(self) -> bool:
        """Облачко ещё видимо?"""
        return self.elapsed < self.duration

    def draw(self, surface: pygame.Surface):
        """Рисовать облачко"""
        if not self.is_alive:
            return

        # Размеры облачка
        text_surface = self.font.render(self.text, True, COLOR_BLACK)
        text_width = text_surface.get_width()
        text_height = text_surface.get_height()
        
        # Размеры пузыря с отступом
        bubble_width = text_width + 20
        bubble_height = text_height + 15
        
        # Рисуем облачко (белый прямоугольник с углами)
        bubble_rect = pygame.Rect(self.x - bubble_width // 2, self.y - bubble_height - 10,
                                 bubble_width, bubble_height)
        
        pygame.draw.rect(surface, COLOR_WHITE, bubble_rect, border_radius=10)
        pygame.draw.rect(surface, COLOR_BLACK, bubble_rect, 2, border_radius=10)
        
        # Маленький треугольник указывающий на смайлика
        triangle_points = [
            (self.x - 5, self.y),
            (self.x + 5, self.y),
            (self.x, self.y + 8)
        ]
        pygame.draw.polygon(surface, COLOR_WHITE, triangle_points)
        pygame.draw.polygon(surface, COLOR_BLACK, triangle_points, 1)
        
        # Текст
        text_rect = text_surface.get_rect(center=bubble_rect.center)
        surface.blit(text_surface, text_rect)


class SpeechBubbleManager:
    """Управление облачками"""
    
    def __init__(self):
        self.bubbles = []

    def add_bubble(self, x: float, y: float, is_girl: bool = False, 
                   custom_text: str = None, duration: float = 3.0):
        """Добавить облачко"""
        if custom_text:
            text = custom_text
        else:
            quotes = GIRL_QUOTES if is_girl else SMILEY_QUOTES
            text = random.choice(quotes)
        
        bubble = SpeechBubble(x, y, text, duration)
        self.bubbles.append(bubble)

    def update(self, delta_time: float = 0.016):
        """Обновить все облачки"""
        for bubble in self.bubbles[:]:
            bubble.update(delta_time)
            if not bubble.is_alive:
                self.bubbles.remove(bubble)

    def draw(self, surface: pygame.Surface):
        """Рисовать все облачки"""
        for bubble in self.bubbles:
            bubble.draw(surface)

    def clear(self):
        """Очистить все облачки"""
        self.bubbles.clear()