import pygame
from constants import *
from models import Achievement


class AchievementsScreen:
    """Экран с достижениями"""
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.font_title = pygame.font.Font(None, 48)
        self.font_large = pygame.font.Font(None, 32)
        self.font_medium = pygame.font.Font(None, 26)
        self.font_small = pygame.font.Font(None, 20)
        self.scroll_offset = 0
        self.active = False
        self.max_scroll = 0

    def draw(self, surface: pygame.Surface, achievements: dict):
        """Рисовать экран достижений"""
        if not self.active:
            return

        # Полупрозрачный чёрный фон
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(220)
        overlay.fill((20, 20, 25))
        surface.blit(overlay, (0, 0))

        # Основной контент на тёмном фоне
        content_rect = pygame.Rect(40, 40, self.width - 80, self.height - 120)
        pygame.draw.rect(surface, (30, 30, 40), content_rect)
        pygame.draw.rect(surface, COLOR_GOLD, content_rect, 3)

        # Заголовок
        title = self.font_title.render("ACHIEVEMENTS", True, COLOR_GOLD)
        title_rect = title.get_rect(centerx=self.width // 2, y=55)
        surface.blit(title, title_rect)

        # Горизонтальная линия
        pygame.draw.line(surface, COLOR_GOLD, (60, 115), (self.width - 60, 115), 2)

        # Статистика достижений
        total = len(achievements)
        unlocked = sum(1 for a in achievements.values() if a.unlocked)
        completion = (unlocked / total * 100) if total > 0 else 0

        stats_text = self.font_small.render(
            f"Unlocked: {unlocked}/{total} ({completion:.0f}%)", 
            True, 
            COLOR_GOLD
        )
        stats_rect = stats_text.get_rect(right=self.width - 80, y=70)
        surface.blit(stats_text, stats_rect)

        # Начало сп��ска
        y_pos = 140
        item_height = 95

        displayed_count = 0
        for key, achievement in achievements.items():
            # Пропуск прокрученных элементов
            if y_pos > self.height - 100:
                break

            self._draw_achievement_item(
                surface, achievement, y_pos, displayed_count % 2 == 0
            )

            y_pos += item_height
            displayed_count += 1

        # Кнопка закрытия
        close_rect = pygame.Rect(self.width - 100, 55, 40, 40)
        pygame.draw.rect(surface, (200, 50, 50), close_rect)
        pygame.draw.rect(surface, COLOR_WHITE, close_rect, 2)
        close_text = self.font_medium.render("✕", True, COLOR_WHITE)
        close_rect_text = close_text.get_rect(center=close_rect.center)
        surface.blit(close_text, close_rect_text)

        return close_rect

    def _draw_achievement_item(self, surface: pygame.Surface, achievement: Achievement, 
                              y_pos: int, alternate: bool):
        """Рисовать отдельное достижение"""
        
        # Цвет фона в зависимости от статуса
        if achievement.unlocked:
            bg_color = (40, 80, 40)
            border_color = (100, 255, 100)
            text_color = COLOR_WHITE
            disabled_color = (150, 200, 150)
        else:
            bg_color = (50, 50, 55)
            border_color = (100, 100, 110)
            text_color = (150, 150, 150)
            disabled_color = (100, 100, 110)

        # Фон достижения с альтернирующими цветами
        if alternate:
            bg_color = tuple(int(c * 0.9) for c in bg_color)

        rect = pygame.Rect(70, y_pos, self.width - 140, 85)
        pygame.draw.rect(surface, bg_color, rect)
        pygame.draw.rect(surface, border_color, rect, 2)

        # Статус (иконка)
        if achievement.unlocked:
            status_icon = "✓"
            status_color = (100, 255, 100)
        else:
            status_icon = "?"
            status_color = (255, 100, 100)

        status_text = self.font_large.render(status_icon, True, status_color)
        surface.blit(status_text, (95, y_pos + 20))

        # Звёздочка значок для разблокировки
        if achievement.unlocked:
            star_text = self.font_small.render("★", True, achievement.badge_color)
            surface.blit(star_text, (self.width - 110, y_pos + 30))

        # Название и описание
        name_text = self.font_medium.render(achievement.name, True, text_color)
        surface.blit(name_text, (160, y_pos + 15))

        desc_text = self.font_small.render(achievement.description, True, disabled_color)
        surface.blit(desc_text, (160, y_pos + 50))

        # Прогресс (если не разблокировано)
        if not achievement.unlocked:
            progress_text = self.font_small.render(
                f"Progress: {achievement.target_value} {achievement.description.split()[-1]}", 
                True, 
                (200, 100, 100)
            )
            surface.blit(progress_text, (160, y_pos + 50))

    def toggle(self):
        """Включить/выключить экран"""
        self.active = not self.active

    def handle_click(self, pos: tuple, achievements: dict) -> bool:
        """Обработать клик"""
        if not self.active:
            return False

        close_rect = pygame.Rect(self.width - 100, 55, 40, 40)
        if close_rect.collidepoint(pos):
            self.active = False
            return True

        return False

    def handle_scroll(self, direction: int):
        """Обработать прокрутку"""
        self.scroll_offset += direction * 20

    def handle_key_event(self, key: int):
        """Обработать клавиатуру"""
        if key == pygame.K_UP:
            self.handle_scroll(-1)
        elif key == pygame.K_DOWN:
            self.handle_scroll(1)
        elif key == pygame.K_ESCAPE:
            self.active = False