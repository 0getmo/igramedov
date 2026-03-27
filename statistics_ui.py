import pygame
from constants import *


class StatisticsScreen:
    """Экран со статистикой"""
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.font_title = pygame.font.Font(None, 48)
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 22)
        self.font_tiny = pygame.font.Font(None, 18)
        self.active = False
        self.scroll_offset = 0
        self.max_scroll = 0

    def draw(self, surface: pygame.Surface, stats: dict):
        """Рисовать статистику"""
        if not self.active:
            return

        # Полупрозрачный фон
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(220)
        overlay.fill((20, 20, 25))
        surface.blit(overlay, (0, 0))

        # Основной контент на чёрном фоне
        content_rect = pygame.Rect(50, 50, self.width - 100, self.height - 120)
        pygame.draw.rect(surface, (30, 30, 40), content_rect)
        pygame.draw.rect(surface, COLOR_GOLD, content_rect, 3)

        # Заголовок
        title = self.font_title.render("STATISTICS", True, COLOR_GOLD)
        title_rect = title.get_rect(centerx=self.width // 2, y=70)
        surface.blit(title, title_rect)

        # Горизонтальная линия под заголовком
        pygame.draw.line(surface, COLOR_GOLD, (70, 130), (self.width - 70, 130), 2)

        # Начало контента с отступом
        y_pos = 160
        line_height = 50

        # ============ ОСНОВНАЯ СТАТИСТИКА ============
        section_y = self._draw_section(
            surface, y_pos, "MAIN STATS",
            [
                ("Total Orgasms", str(stats.get("achievement_count", 0)), (100, 255, 100)),
                ("Total Clicks", str(stats.get("total_clicks", 0)), (100, 200, 255)),
                ("Best Combo", f"x{stats.get('best_combo', 1)}", (255, 215, 0)),
                ("Playtime", self._format_time(stats.get("total_playtime", 0)), (255, 100, 150)),
            ],
            line_height
        )

        # ============ РЕЖИМЫ ============
        section_y = self._draw_section(
            surface, section_y + 40, "GAME MODES",
            [
                ("Sex Mode Unlocked", "✓ Yes" if stats.get("butt_button_unlocked", False) else "✗ No", 
                 (100, 255, 100) if stats.get("butt_button_unlocked", False) else (255, 100, 100)),
                ("Current Difficulty", self._get_difficulty_text(stats.get("achievement_count", 0)), 
                 (255, 200, 100)),
            ],
            line_height
        )

        # ============ РАСЧЁТНЫЕ СТАТЫ ============
        clicks = stats.get("total_clicks", 0)
        playtime = stats.get("total_playtime", 1)
        orgasms = stats.get("achievement_count", 0)

        avg_clicks_per_orgasm = clicks // max(orgasms, 1) if orgasms > 0 else 0
        avg_time_per_orgasm = playtime // max(orgasms, 1) if orgasms > 0 else 0
        cps = clicks / max(playtime, 1) if playtime > 0 else 0

        section_y = self._draw_section(
            surface, section_y + 40, "CALCULATED STATS",
            [
                ("Avg Clicks/Orgasm", str(avg_clicks_per_orgasm), (150, 200, 255)),
                ("Avg Time/Orgasm", self._format_time(avg_time_per_orgasm), (200, 150, 255)),
                ("Clicks Per Second", f"{cps:.2f}", (255, 150, 100)),
            ],
            line_height
        )

        # ============ ИНФОРМАЦИЯ ============
        info_y = section_y + 40
        info_text = [
            "📊 Tips to improve:",
            "• Keep a steady clicking rhythm",
            "• Build combos for 3x multiplier",
            "• Use sex mode for challenge",
            "• Collect all achievements!",
        ]

        info_title = self.font_medium.render("ℹ️ TIPS", True, (100, 150, 255))
        surface.blit(info_title, (100, info_y))

        info_y += 45
        for tip in info_text:
            tip_surface = self.font_small.render(tip, True, (200, 200, 200))
            surface.blit(tip_surface, (120, info_y))
            info_y += 35

        # ============ КНОПКА ЗАКРЫТИЯ ============
        close_rect = pygame.Rect(self.width - 100, 70, 40, 40)
        pygame.draw.rect(surface, (200, 50, 50), close_rect)
        pygame.draw.rect(surface, COLOR_WHITE, close_rect, 2)
        close_text = self.font_medium.render("✕", True, COLOR_WHITE)
        close_rect_text = close_text.get_rect(center=close_rect.center)
        surface.blit(close_text, close_rect_text)

        # ============ ИНФОРМАЦИЯ О СОХРАНЕНИИ ============
        save_text = self.font_tiny.render("💾 Auto-saved every 30 seconds", True, (150, 150, 150))
        surface.blit(save_text, (100, self.height - 60))

        return close_rect

    def _draw_section(self, surface: pygame.Surface, y_start: int, title: str, 
                      items: list, line_height: int) -> int:
        """Рисовать секцию статистики"""
        
        # Заголовок секции
        section_title = self.font_large.render(title, True, (255, 215, 0))
        surface.blit(section_title, (100, y_start))

        # Подчёркивание
        pygame.draw.line(surface, (100, 100, 100), (100, y_start + 45), (self.width - 100, y_start + 45), 1)

        y_pos = y_start + 70

        # Элементы статистики
        for label, value, color in items:
            # Label
            label_text = self.font_medium.render(label, True, (200, 200, 200))
            surface.blit(label_text, (120, y_pos))

            # Value
            value_text = self.font_medium.render(value, True, color)
            value_rect = value_text.get_rect(right=self.width - 100)
            value_rect.y = y_pos
            surface.blit(value_text, value_rect)

            # Разделитель
            pygame.draw.line(surface, (50, 50, 60), (120, y_pos + 38), 
                           (self.width - 100, y_pos + 38), 1)

            y_pos += line_height

        return y_pos

    def toggle(self):
        """Включить/выключить"""
        self.active = not self.active

    def handle_click(self, pos: tuple) -> bool:
        """Обработать клик"""
        if not self.active:
            return False

        close_rect = pygame.Rect(self.width - 100, 70, 40, 40)
        if close_rect.collidepoint(pos):
            self.active = False
            return True

        return False

    @staticmethod
    def _format_time(seconds: int) -> str:
        """Форматировать время в часы:минуты:секунды"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        
        if hours > 0:
            return f"{hours}h {minutes}m {secs}s"
        elif minutes > 0:
            return f"{minutes}m {secs}s"
        else:
            return f"{secs}s"

    @staticmethod
    def _get_difficulty_text(orgasm_count: int) -> str:
        """Получить текст сложности"""
        if orgasm_count < 10:
            return "🟢 Easy"
        elif orgasm_count < 30:
            return "🟡 Normal"
        elif orgasm_count < 60:
            return "🔴 Hard"
        elif orgasm_count < 100:
            return "⚫ Extreme"
        else:
            return "💀 Ultra"

    def handle_scroll(self, direction: int):
        """Обработать прокрутку"""
        self.scroll_offset += direction * 20
        # Ограничение прокрутки
        self.scroll_offset = max(0, min(self.scroll_offset, self.max_scroll))

    def handle_key_event(self, key: int):
        """Обработать событие клавиатуры"""
        if key == pygame.K_UP:
            self.handle_scroll(-1)
        elif key == pygame.K_DOWN:
            self.handle_scroll(1)
        elif key == pygame.K_ESCAPE:
            self.active = False