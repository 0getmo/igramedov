import pygame
from constants import *


class EnhancedButton:
    """Улучшенная кнопка с эффектами"""
    def __init__(self, x: int, y: int, width: int, height: int, 
                 text: str, colors: tuple, glow_colors: tuple):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.colors = colors
        self.glow_colors = glow_colors
        self.rect = pygame.Rect(x, y, width, height)
        self.hover_progress = 0.0
        self.click_progress = 0.0
        self.glowing = False
        self.glow_size = 0
        self.is_hovered = False
        self.is_pressed = False
        self.on_click = None
        self.visible = True

    def update(self, mouse_pos: tuple, mouse_pressed: list):
        if not self.visible:
            return
            
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        
        if self.is_hovered:
            self.glowing = True
            if self.glow_size < 10:
                self.glow_size += 1
        else:
            self.glowing = False
            if self.glow_size > 0:
                self.glow_size -= 1

        self.is_pressed = self.is_hovered and mouse_pressed[0]

    def draw(self, surface: pygame.Surface):
        if not self.visible:
            return
            
        # Основной градиент
        self._draw_gradient_rect(surface, self.x, self.y, 
                                 self.width, self.height, 
                                 self.colors[0], self.colors[1])
        
        # Эффект клика
        if self.click_progress > 0:
            pygame.draw.rect(surface, (50, 50, 50), self.rect)
        
        # Свечение
        if self.glow_size > 0:
            glow_rect = pygame.Rect(self.x - self.glow_size, 
                                   self.y - self.glow_size,
                                   self.width + self.glow_size * 2,
                                   self.height + self.glow_size * 2)
            pygame.draw.rect(surface, self.glow_colors[0], glow_rect, 2)
        
        # Текст с тенью
        font = pygame.font.Font(None, 18)
        text_surface = font.render(self.text, True, self.glow_colors[0])
        text_rect = text_surface.get_rect(center=self.rect.center)
        
        shadow_surface = font.render(self.text, True, COLOR_BLACK)
        surface.blit(shadow_surface, (text_rect.x + 1, text_rect.y + 1))
        surface.blit(text_surface, text_rect)
        
        pygame.draw.rect(surface, self.glow_colors[0], self.rect, 2)

    def _draw_gradient_rect(self, surface: pygame.Surface, x: int, y: int, 
                           width: int, height: int, color1: tuple, color2: tuple):
        for i in range(height):
            ratio = i / height
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            pygame.draw.line(surface, (r, g, b), (x, y + i), (x + width, y + i))