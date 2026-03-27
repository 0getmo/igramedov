"""UI для магазина скинов"""
import pygame
from constants import *
from skins import SkinManager


class SkinsShop:
    """Экран магазина скинов"""
    
    def __init__(self, width: int, height: int, skin_manager: SkinManager):
        self.width = width
        self.height = height
        self.skin_manager = skin_manager
        self.active = False
        self.scroll_offset = 0
        
        self.font_title = pygame.font.Font(None, 48)
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 22)
        
        self.tabs = ["Smiley", "Girl", "Penis"]
        self.current_tab = 0
        self.tab_rects = []
        
        self.skin_rects = {}  # Для отслеживания кликов
    
    def draw(self, surface: pygame.Surface, orgasm_count: int):
        """Рисовать магазин скинов"""
        if not self.active:
            return
        
        # Полупрозрачный фон
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(220)
        overlay.fill((20, 20, 25))
        surface.blit(overlay, (0, 0))
        
        # Основной контент
        content_rect = pygame.Rect(30, 30, self.width - 60, self.height - 100)
        pygame.draw.rect(surface, (30, 30, 45), content_rect)
        pygame.draw.rect(surface, (100, 200, 255), content_rect, 3)
        
        # Заголовок
        title = self.font_title.render("🛍️  SKINS SHOP", True, (100, 200, 255))
        title_rect = title.get_rect(centerx=self.width // 2, y=50)
        surface.blit(title, title_rect)
        
        # Разделитель
        pygame.draw.line(surface, (100, 200, 255), (50, 110), (self.width - 50, 110), 2)
        
        # Вкладки
        self._draw_tabs(surface, orgasm_count)
        
        # Контент вкладки
        self._draw_tab_content(surface, orgasm_count)
        
        # Кнопка закрытия
        close_rect = pygame.Rect(self.width - 80, 50, 40, 40)
        pygame.draw.rect(surface, (200, 50, 50), close_rect)
        pygame.draw.rect(surface, COLOR_WHITE, close_rect, 2)
        close_text = self.font_medium.render("✕", True, COLOR_WHITE)
        close_rect_text = close_text.get_rect(center=close_rect.center)
        surface.blit(close_text, close_rect_text)
        
        return close_rect
    
    def _draw_tabs(self, surface: pygame.Surface, orgasm_count: int):
        """Рисовать вкладки"""
        self.tab_rects = []
        tab_width = (self.width - 60) // 3
        tab_height = 50
        
        for i, tab_name in enumerate(self.tabs):
            tab_x = 50 + (i * tab_width)
            tab_y = 130
            tab_rect = pygame.Rect(tab_x, tab_y, tab_width - 10, tab_height)
            self.tab_rects.append(tab_rect)
            
            # Цвет в зависимости от активности
            if i == self.current_tab:
                tab_color = (100, 200, 255)
                border_color = (150, 255, 255)
            else:
                tab_color = (50, 100, 150)
                border_color = (80, 130, 180)
            
            pygame.draw.rect(surface, tab_color, tab_rect)
            pygame.draw.rect(surface, border_color, tab_rect, 2)
            
            # Текст
            tab_text = self.font_medium.render(tab_name, True, COLOR_WHITE)
            tab_text_rect = tab_text.get_rect(center=tab_rect.center)
            surface.blit(tab_text, tab_text_rect)
    
    def _draw_tab_content(self, surface: pygame.Surface, orgasm_count: int):
        """Рисовать контент текущей вкладки"""
        self.skin_rects.clear()
        
        if self.current_tab == 0:
            skins = self.skin_manager.get_smiley_skins(orgasm_count)
        elif self.current_tab == 1:
            skins = self.skin_manager.get_girl_skins(orgasm_count)
        else:
            skins = self.skin_manager.get_penis_skins(orgasm_count)
        
        # Определить текущий скин
        if self.current_tab == 0:
            current_skin_id = self.skin_manager.current_smiley_skin
        elif self.current_tab == 1:
            current_skin_id = self.skin_manager.current_girl_skin
        else:
            current_skin_id = self.skin_manager.current_penis_skin
        
        # Рисование скинов в сетке (2 колонны вместо 3)
        x_start = 70
        y_start = 210
        skin_width = 350
        skin_height = 280
        per_row = 2
        
        # Подсчитаем сколько строк нам нужно
        max_rows = (len(skins) + per_row - 1) // per_row
        
        for idx, (skin_id, skin) in enumerate(skins.items()):
            row = idx // per_row
            col = idx % per_row
            
            # Проверяем, не вылезает ли элемент за границы
            x = x_start + (col * (skin_width + 30))
            y = y_start + (row * (skin_height + 20))
            
            # Если элемент вылезает за нижнюю границу, пропускаем его отрисовку
            if y + skin_height > self.height - 100:
                continue
            
            skin_rect = pygame.Rect(x, y, skin_width, skin_height)
            self.skin_rects[skin_id] = skin_rect
            
            # Цвет карточки
            if skin.unlocked:
                if skin_id == current_skin_id:
                    bg_color = (50, 150, 100)
                    border_color = (100, 255, 150)
                else:
                    bg_color = (40, 60, 80)
                    border_color = (80, 120, 150)
            else:
                bg_color = (60, 40, 40)
                border_color = (120, 80, 80)
            
            # Карточка
            pygame.draw.rect(surface, bg_color, skin_rect)
            pygame.draw.rect(surface, border_color, skin_rect, 3)
            
            # Превью скина
            self._draw_skin_preview(surface, skin, x + 10, y + 10, skin_width - 20, 120)
            
            # Имя скина
            name_text = self.font_medium.render(skin.name, True, COLOR_WHITE)
            name_rect = name_text.get_rect(centerx=x + skin_width // 2, y=y + 140)
            surface.blit(name_text, name_rect)
            
            # Описание
            desc_text = self.font_small.render(skin.description, True, (200, 200, 200))
            desc_rect = desc_text.get_rect(centerx=x + skin_width // 2, y=y + 180)
            surface.blit(desc_text, desc_rect)
            
            # Требование разблокировки
            if skin.unlocked:
                if skin_id == current_skin_id:
                    status_text = self.font_small.render("✓ ACTIVE", True, (100, 255, 100))
                else:
                    status_text = self.font_small.render("✓ UNLOCKED", True, (100, 200, 100))
            else:
                require_text = self.font_small.render(
                    f"Unlock: {skin.unlock_requirement} orgasms",
                    True, (255, 100, 100)
                )
                status_text = require_text
            
            status_rect = status_text.get_rect(centerx=x + skin_width // 2, y=y + 230)
            surface.blit(status_text, status_rect)
            
            # Кнопка
            if skin.unlocked:
                button_text = "SELECT" if skin_id != current_skin_id else "ACTIVE"
                button_color = (50, 150, 100) if skin_id != current_skin_id else (100, 100, 100)
            else:
                button_text = "LOCKED"
                button_color = (100, 50, 50)
            
            button_rect = pygame.Rect(x + 30, y + skin_height - 45, skin_width - 60, 35)
            pygame.draw.rect(surface, button_color, button_rect)
            pygame.draw.rect(surface, (200, 200, 200), button_rect, 2)
            
            btn_text = self.font_small.render(button_text, True, COLOR_WHITE)
            btn_rect = btn_text.get_rect(center=button_rect.center)
            surface.blit(btn_text, btn_rect)
    
    def _draw_skin_preview(self, surface: pygame.Surface, skin, x: int, y: int, 
                          width: int, height: int):
        """Нарисовать превью скина"""
        # Фон превью
        preview_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, (20, 20, 30), preview_rect)
        pygame.draw.rect(surface, (80, 80, 100), preview_rect, 1)
        
        center_x = x + width // 2
        center_y = y + height // 2
        
        if skin.id.endswith("_smiley") or skin.id.endswith("_girl"):
            # Рисуем превью смайлика
            self._draw_preview_smiley(surface, skin, center_x, center_y)
        elif skin.id.endswith("_penis"):
            # Рисуем превью пениса
            self._draw_preview_penis(surface, skin, center_x, center_y)
    
    def _draw_preview_smiley(self, surface: pygame.Surface, skin, x: int, y: int):
        """Рисовать превью смайлика"""
        size = 60
        
        # Тень
        pygame.draw.circle(surface, (40, 0, 0), (x + 3, y + 3), size // 2)
        
        # Основной круг
        pygame.draw.circle(surface, skin.smiley_color, (x, y), size // 2)
        pygame.draw.circle(surface, skin.smiley_border_color, (x, y), size // 2, 2)
        
        if skin.has_glow:
            pygame.draw.circle(surface, skin.particle_color, (x, y), size // 2 + 3, 2)
        
        # Глаза
        pygame.draw.circle(surface, (40, 40, 40), (x - 15, y - 10), 5)
        pygame.draw.circle(surface, (40, 40, 40), (x + 15, y - 10), 5)
        pygame.draw.circle(surface, COLOR_WHITE, (x - 13, y - 8), 2)
        pygame.draw.circle(surface, COLOR_WHITE, (x + 17, y - 8), 2)
        
        # Рот
        pygame.draw.arc(surface, skin.smiley_mouth_color,
                       (x - 20, y, 40, 20), 0, 3.14, 2)
    
    def _draw_preview_penis(self, surface: pygame.Surface, skin, x: int, y: int):
        """Рисовать превью пениса с яричками и головкой"""
        # Основной ствол
        pygame.draw.ellipse(surface, (80, 0, 0), (x - 10, y - 15, 20, 40))
        pygame.draw.ellipse(surface, skin.penis_main_color, (x - 9, y - 14, 18, 38))
        pygame.draw.ellipse(surface, skin.penis_accent_color, (x - 9, y - 14, 18, 38), 1)
        
        # Головка пениса
        pygame.draw.circle(surface, (40, 0, 0), (x + 1, y - 17), 7)
        pygame.draw.circle(surface, skin.penis_glans_color, (x, y - 18), 7)
        pygame.draw.circle(surface, skin.penis_accent_color, (x, y - 18), 7, 1)
        pygame.draw.circle(surface, (255, 255, 255), (x - 2, y - 20), 2)
        
        # Яички
        pygame.draw.circle(surface, (40, 0, 0), (x - 10, y + 28), 5)
        pygame.draw.circle(surface, skin.penis_main_color, (x - 10, y + 27), 5)
        pygame.draw.circle(surface, skin.penis_accent_color, (x - 10, y + 27), 5, 1)
        
        pygame.draw.circle(surface, (40, 0, 0), (x + 8, y + 28), 5)
        pygame.draw.circle(surface, skin.penis_main_color, (x + 8, y + 27), 5)
        pygame.draw.circle(surface, skin.penis_accent_color, (x + 8, y + 27), 5, 1)
        
        if skin.has_glow:
            pygame.draw.ellipse(surface, skin.particle_color, (x - 11, y - 15, 22, 42), 1)
    
    def toggle(self):
        """Открыть/закрыть магазин"""
        self.active = not self.active
    
    def handle_click(self, pos: tuple, orgasm_count: int) -> bool:
        """Обработать клик"""
        if not self.active:
            return False
        
        # Проверить кнопку закрытия
        close_rect = pygame.Rect(self.width - 80, 50, 40, 40)
        if close_rect.collidepoint(pos):
            self.active = False
            return True
        
        # Проверить вкладки
        for i, tab_rect in enumerate(self.tab_rects):
            if tab_rect.collidepoint(pos):
                self.current_tab = i
                return True
        
        # Проверить скины
        if self.current_tab == 0:
            skins = self.skin_manager.get_smiley_skins(orgasm_count)
            skin_type = "smiley"
        elif self.current_tab == 1:
            skins = self.skin_manager.get_girl_skins(orgasm_count)
            skin_type = "girl"
        else:
            skins = self.skin_manager.get_penis_skins(orgasm_count)
            skin_type = "penis"
        
        for skin_id, skin_rect in self.skin_rects.items():
            if skin_rect.collidepoint(pos) and skin_id in skins:
                skin = skins[skin_id]
                if skin.unlocked:
                    if skin_type == "smiley":
                        self.skin_manager.set_smiley_skin(skin_id)
                    elif skin_type == "girl":
                        self.skin_manager.set_girl_skin(skin_id)
                    elif skin_type == "penis":
                        self.skin_manager.set_penis_skin(skin_id)
                    return True
        
        return False