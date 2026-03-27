import pygame
from constants import *


class MessageBox:
    """Диалоговое окно с сообщением"""
    def __init__(self, title: str, message: str, width: int = 500, height: int = 300):
        self.title = title
        self.message = message
        self.width = width
        self.height = height
        self.x = (WINDOW_WIDTH - width) // 2
        self.y = (WINDOW_HEIGHT - height) // 2
        self.active = True
        self.close_button_rect = None
        self.clicked = False
        self._setup_close_button()

    def _setup_close_button(self):
        button_width = 100
        button_height = 40
        self.close_button_rect = pygame.Rect(
            self.x + (self.width - button_width) // 2,
            self.y + self.height - 60,
            button_width,
            button_height
        )

    def handle_click(self, pos: tuple) -> bool:
        if self.close_button_rect.collidepoint(pos):
            self.clicked = True
            self.active = False
            return True
        return False

    def draw(self, surface: pygame.Surface):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, (50, 50, 60), 
                        (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, COLOR_GOLD, 
                        (self.x, self.y, self.width, self.height), 3)

        title_font = pygame.font.Font(None, 32)
        title_surface = title_font.render(self.title, True, COLOR_GOLD)
        title_rect = title_surface.get_rect(centerx=self.x + self.width // 2, 
                                            y=self.y + 20)
        surface.blit(title_surface, title_rect)

        message_font = pygame.font.Font(None, 24)
        words = self.message.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            current_line.append(word)
            test_text = ' '.join(current_line)
            text_width = message_font.size(test_text)[0]
            if text_width > self.width - 40:
                if len(current_line) > 1:
                    current_line.pop()
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    lines.append(test_text)
                    current_line = []
        if current_line:
            lines.append(' '.join(current_line))

        line_height = 30
        start_y = self.y + 70
        for i, line in enumerate(lines):
            line_surface = message_font.render(line, True, COLOR_WHITE)
            line_rect = line_surface.get_rect(centerx=self.x + self.width // 2,
                                              y=start_y + i * line_height)
            surface.blit(line_surface, line_rect)

        pygame.draw.rect(surface, (100, 150, 200), self.close_button_rect)
        pygame.draw.rect(surface, COLOR_WHITE, self.close_button_rect, 2)
        
        close_font = pygame.font.Font(None, 20)
        close_text = close_font.render("OK", True, COLOR_WHITE)
        close_rect = close_text.get_rect(center=self.close_button_rect.center)
        surface.blit(close_text, close_rect)


class InputBox:
    """Окно ввода текста"""
    def __init__(self, title: str, prompt: str, width: int = 400, height: int = 250):
        self.title = title
        self.prompt = prompt
        self.width = width
        self.height = height
        self.x = (WINDOW_WIDTH - width) // 2
        self.y = (WINDOW_HEIGHT - height) // 2
        self.active = True
        self.text_input = ""
        self.result = None
        self._setup_buttons()

    def _setup_buttons(self):
        button_width = 80
        button_height = 40
        self.ok_button_rect = pygame.Rect(
            self.x + (self.width - 180) // 2,
            self.y + self.height - 60,
            button_width,
            button_height
        )
        self.cancel_button_rect = pygame.Rect(
            self.x + (self.width - 180) // 2 + 100,
            self.y + self.height - 60,
            button_width,
            button_height
        )

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.text_input = self.text_input[:-1]
            elif event.key == pygame.K_RETURN:
                if self.text_input.strip():
                    self.active = False
                    return self.text_input
            else:
                if len(self.text_input) < 50:
                    self.text_input += event.unicode
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.ok_button_rect.collidepoint(event.pos):
                if self.text_input.strip():
                    self.active = False
                    return self.text_input
            elif self.cancel_button_rect.collidepoint(event.pos):
                self.active = False
                return None
        return None

    def draw(self, surface: pygame.Surface):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, (50, 50, 60), 
                        (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, COLOR_GOLD, 
                        (self.x, self.y, self.width, self.height), 3)

        title_font = pygame.font.Font(None, 28)
        title_surface = title_font.render(self.title, True, COLOR_GOLD)
        title_rect = title_surface.get_rect(centerx=self.x + self.width // 2, 
                                            y=self.y + 20)
        surface.blit(title_surface, title_rect)

        prompt_font = pygame.font.Font(None, 20)
        prompt_surface = prompt_font.render(self.prompt, True, COLOR_WHITE)
        prompt_rect = prompt_surface.get_rect(centerx=self.x + self.width // 2,
                                              y=self.y + 70)
        surface.blit(prompt_surface, prompt_rect)

        input_rect = pygame.Rect(self.x + 20, self.y + 110, self.width - 40, 40)
        pygame.draw.rect(surface, COLOR_WHITE, input_rect)
        pygame.draw.rect(surface, COLOR_GOLD, input_rect, 2)
        
        input_font = pygame.font.Font(None, 24)
        input_surface = input_font.render(self.text_input, True, COLOR_BLACK)
        surface.blit(input_surface, (input_rect.x + 10, input_rect.y + 8))

        pygame.draw.rect(surface, (100, 150, 200), self.ok_button_rect)
        pygame.draw.rect(surface, COLOR_WHITE, self.ok_button_rect, 2)
        ok_text = prompt_font.render("OK", True, COLOR_WHITE)
        ok_rect = ok_text.get_rect(center=self.ok_button_rect.center)
        surface.blit(ok_text, ok_rect)

        pygame.draw.rect(surface, (150, 100, 100), self.cancel_button_rect)
        pygame.draw.rect(surface, COLOR_WHITE, self.cancel_button_rect, 2)
        cancel_text = prompt_font.render("Cancel", True, COLOR_WHITE)
        cancel_rect = cancel_text.get_rect(center=self.cancel_button_rect.center)
        surface.blit(cancel_text, cancel_rect)