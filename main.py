import pygame
import sys
import math
import random
import time
import os
from typing import List, Dict, Optional, Tuple

# Инициализация Pygame
pygame.init()
pygame.mixer.init()

from constants import *
from particles import Particle, FloatingText
from ui import EnhancedButton
from dialogs import MessageBox, InputBox
from models import SmileyState, Achievement
from save_manager import SaveManager
from sounds import SoundManager
from speech_bubbles import SpeechBubbleManager, SMILEY_QUOTES, GIRL_QUOTES
from achievements_ui import AchievementsScreen
from statistics_ui import StatisticsScreen
from skins import SkinManager
from skins_ui import SkinsShop


class Game:
    """Главный класс игры"""
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("SexPenis 2.0 - Python Edition")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
        self.running = True
        self.last_save_time = time.time()
        self.save_interval = 30  # Сохранять каждые 30 секунд

        # Диалоговые окна
        self.message_box: Optional[MessageBox] = None
        self.input_box: Optional[InputBox] = None
        self.dialog_waiting = False
        self.reset_confirmation = False
        self.reset_dialog_active = False

        # Менеджеры
        self.sound_manager = SoundManager()
        self.speech_bubble_manager = SpeechBubbleManager()
        self.achievements_screen = AchievementsScreen(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.statistics_screen = StatisticsScreen(WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # Менеджер скинов
        self.skin_manager = SkinManager()
        self.skins_shop = SkinsShop(WINDOW_WIDTH, WINDOW_HEIGHT, self.skin_manager)

        # Загрузить сохранение
        self.save_data = SaveManager.load_save()
        
        # Загрузить скины из сохранения
        saved_skins = self.save_data.get("skins", {})
        if saved_skins:
            self.skin_manager.from_dict(saved_skins)

        # ============ ПЕРЕМЕННЫЕ ИГРОВОЙ ЛОГИКИ ============
        self.jump_height = 0
        self.jumping = False
        self.successful_clicks = 0
        self.click_threshold = 12
        self.combo_multiplier = 1
        self.combo_time_left = 0.0
        self.max_combo_time = 0.95
        self.combo_text = ""
        self.combo_text_alpha = 0
        
        self.butt_mode = False
        self.butt_offset = 0
        self.butt_moving_in = False
        self.sex_mode_difficulty = 1.0
        
        self.click_count = 0
        self.achievement_count = self.save_data.get("achievement_count", 0)
        self.max_clicks = 50 + (self.achievement_count * 40)
        self.is_cheating = False
        self.last_click_time = time.time()
        
        # Счётчики для достижений
        self.combo_x3_count = self.save_data.get("combo_x3_count", 0)
        self.orgasms_in_sex_mode = self.save_data.get("orgasms_in_sex_mode", 0)
        
        # Click rate tracking
        self.click_timestamps: list = []
        self.max_cpm_ever = self.save_data.get("speed_demon_max_cpm", 0)
        
        # Время до первого оргазма
        self.session_start_orgasm_check = time.time()
        self.first_orgasm_time: Optional[float] = None
        
        # РАЗМЕРЫ ПЕНИСА
        self.oval_width = self.save_data.get("oval_width", 15)
        self.oval_increase_step = self.save_data.get("oval_increase_step", 3)
        self.oval_base_height = 150
        self.oval_current_height = self.save_data.get("oval_current_height", 150)
        self.oval_max_height = self.save_data.get("oval_max_height", 200)
        self.is_oval_stretching = False
        self.oval_stretch_speed = 1
        
        self.circle_scale = 1.0
        self.is_scaling_down = False
        
        self.smiley_state = SmileyState.NEUTRAL
        self.smiley_x = 20
        self.smiley_y = 140
        self.smiley_size = 100
        
        self.girl_smiley_state = SmileyState.NEUTRAL
        self.girl_smiley_x = 20
        self.girl_smiley_y = 300
        self.girl_smiley_size = 100
        
        self.is_beige_circle_visible = self.save_data.get("is_beige_circle_visible", True)
        self.splash_size = 1
        self.butt_button_unlocked = self.save_data.get("butt_button_unlocked", False)
        self.butt_clicked_count = 0
        
        self.vertical_offset = 50
        self.vertical_step = 1
        self.vertical_min = 40
        self.vertical_max = 60
        self.moving_up = True
        
        self.animation_time = 0.0
        self.music_playing = True
        self.idle_timer = 0.0
        
        self._hair_cache: dict = {}
        
        self.particles: List[Particle] = []
        self.floating_texts: List[FloatingText] = []
        self.achievements: Dict[str, Achievement] = {}
        self.mothers_name = self.save_data.get("mothers_name", "")
        
        # Статистика сеанса
        self.session_start_time = time.time()
        self.session_clicks = 0
        self.total_clicks_lifetime = self.save_data.get("total_clicks", 0)
        self.best_combo_session = 1
        self.total_lifetime_playtime = self.save_data.get("total_playtime", 0)
        
        # Визуальные эффекты
        self.screen_shake = 0
        self.flash_alpha = 0
        
        self._initialize_achievements()
        self._load_music()
        
        # Если это новая игра
        if not self.mothers_name:
            self._show_mother_name_dialog()
        
        self._create_buttons()

    def _initialize_achievements(self):
        """Инициализация достижений"""
        achievements_list = {
            "FIRST_NUT": Achievement(
                "FIRST_NUT", "First Time", "Get 1 orgasm", 1, 
                badge_color=(255, 200, 100)
            ),
            "SPEED_DEMON": Achievement(
                "SPEED_DEMON", "Speed Demon", "500 clicks per minute", 500,
                badge_color=(255, 100, 100)
            ),
            "COLLECTOR": Achievement(
                "COLLECTOR", "Collector", "10 orgasms", 10,
                badge_color=(100, 200, 255)
            ),
            "MARATHON": Achievement(
                "MARATHON", "Marathon", "50 orgasms", 50,
                badge_color=(255, 215, 0)
            ),
            "PERFECT_COMBO": Achievement(
                "PERFECT_COMBO", "Perfect Combo", "Reach x3 combo 10 times", 10,
                badge_color=(255, 0, 255)
            ),
            "BUTT_MASTER": Achievement(
                "BUTT_MASTER", "Butt Master", "Unlock sex mode (8 orgasms)", 8,
                badge_color=(255, 100, 150)
            ),
            "QUICK_NUT": Achievement(
                "QUICK_NUT", "Quick Nut", "1 orgasm in 30 seconds", 1,
                badge_color=(200, 100, 255)
            ),
            "MARATHON_RUNNER": Achievement(
                "MARATHON_RUNNER", "Marathon Runner", "100 orgasms", 100,
                badge_color=(100, 255, 100)
            ),
            "LEGENDARY": Achievement(
                "LEGENDARY", "Legendary", "200 orgasms", 200,
                badge_color=(255, 200, 0)
            ),
            "CLICKING_LEGEND": Achievement(
                "CLICKING_LEGEND", "Clicking Legend", "1000 total clicks (lifetime)", 1000,
                badge_color=(100, 100, 255)
            ),
            "SUPER_CLICKER": Achievement(
                "SUPER_CLICKER", "Super Clicker", "5000 total clicks (lifetime)", 5000,
                badge_color=(255, 0, 100)
            ),
            "COMBO_MASTER": Achievement(
                "COMBO_MASTER", "Combo Master", "Reach x3 combo 50 times", 50,
                badge_color=(0, 255, 255)
            ),
            "SEXPERT": Achievement(
                "SEXPERT", "Sexpert", "50 orgasms in sex mode", 50,
                badge_color=(255, 100, 200)
            ),
            "PHIMOSIS_FIGHTER": Achievement(
                "PHIMOSIS_FIGHTER", "Phimosis Fighter", "Reach 35 orgasms", 35,
                badge_color=(200, 200, 100)
            ),
            "BIG_DICK_ENERGY": Achievement(
                "BIG_DICK_ENERGY", "Big Dick Energy", "Penis width = 100", 100,
                badge_color=(255, 100, 0)
            ),
            "PATIENT": Achievement(
                "PATIENT", "Patient", "300 seconds continuous play", 300,
                badge_color=(150, 150, 255)
            ),
            "SPEEDRUNNER": Achievement(
                "SPEEDRUNNER", "Speedrunner", "1 orgasm in 10 seconds", 1,
                badge_color=(255, 0, 255)
            ),
            "IDLE_CLICKER": Achievement(
                "IDLE_CLICKER", "Idle Clicker", "20 orgasms without drain", 20,
                badge_color=(100, 200, 100)
            ),
            "COMBO_GURU": Achievement(
                "COMBO_GURU", "Combo Guru", "x3 combo 100 times", 100,
                badge_color=(255, 150, 0)
            ),
            "PERSISTENCE": Achievement(
                "PERSISTENCE", "Persistence", "1 hour playtime", 3600,
                badge_color=(200, 100, 255)
            ),
        }
        
        saved_achievements = self.save_data.get("achievements_unlocked", {})
        
        for key, achievement in achievements_list.items():
            if key in saved_achievements:
                achievement.unlocked = saved_achievements[key]
            self.achievements[key] = achievement

    def _load_music(self):
        """Загрузка музыки"""
        try:
            if os.path.exists(MUSIC_FILE):
                pygame.mixer.music.load(MUSIC_FILE)
                pygame.mixer.music.play(-1)
                pygame.mixer.music.set_volume(0.7)
                self.music_playing = True
                print(f"✅ Music loaded: {MUSIC_FILE}")
            else:
                print(f"📁 File {MUSIC_FILE} not found!")
                self.music_playing = False
        except Exception as e:
            print(f"❌ Music error: {e}")
            self.music_playing = False

    def _show_mother_name_dialog(self):
        """Показать диалог ввода имени матери"""
        self.input_box = InputBox(
            "Enter name",
            "Enter your mother name:",
            width=450,
            height=280
        )
        self.dialog_waiting = True

    def _create_buttons(self):
        """Создать кнопки управления"""
        # Распределяем кнопки равномерно по 6 штук
        button_count = 6
        button_y = WINDOW_HEIGHT - 60
        total_width = WINDOW_WIDTH - 40  # 20px отступ слева и справа
        spacing = total_width // button_count
        button_width = spacing - 10  # 10px зазор между кнопками
        
        self.music_button = EnhancedButton(
            20, button_y, button_width, BUTTON_HEIGHT,
            "🔊 MUSIC",
            colors=((220, 20, 60), (180, 0, 0)),
            glow_colors=((255, 100, 100), (139, 0, 0))
        )
        
        self.butt_button = EnhancedButton(
            20 + spacing, button_y, button_width, BUTTON_HEIGHT,
            "💋 SEX",
            colors=((160, 50, 160), (120, 30, 120)),
            glow_colors=((255, 100, 255), (200, 50, 200))
        )
        self.butt_button.visible = self.butt_button_unlocked

        self.skins_button = EnhancedButton(
            20 + spacing * 2, button_y, button_width, BUTTON_HEIGHT,
            "🎨 SKINS",
            colors=((150, 100, 200), (100, 50, 150)),
            glow_colors=((255, 150, 255), (200, 100, 200))
        )

        self.achievements_button = EnhancedButton(
            20 + spacing * 3, button_y, button_width, BUTTON_HEIGHT,
            "🏆 ACH.",
            colors=((50, 150, 100), (30, 100, 60)),
            glow_colors=((100, 255, 150), (0, 200, 100))
        )

        self.statistics_button = EnhancedButton(
            20 + spacing * 4, button_y, button_width, BUTTON_HEIGHT,
            "📊 STATS",
            colors=((100, 100, 150), (60, 60, 100)),
            glow_colors=((150, 150, 255), (100, 100, 200))
        )

        self.reset_button = EnhancedButton(
            20 + spacing * 5, button_y, button_width, BUTTON_HEIGHT,
            "⚠️ RESET",
            colors=((150, 50, 50), (100, 30, 30)),
            glow_colors=((255, 100, 100), (200, 50, 50))
        )

    def _auto_save(self):
        """Автосохранение каждые 30 секунд"""
        current_time = time.time()
        if current_time - self.last_save_time > self.save_interval:
            self._save_game()
            self.last_save_time = current_time

    def _save_game(self):
        """Сохранить игру"""
        self.save_data["achievement_count"] = self.achievement_count
        self.save_data["total_clicks"] = self.total_clicks_lifetime + self.session_clicks
        self.save_data["best_combo"] = max(
            self.best_combo_session,
            self.save_data.get("best_combo", 1)
        )
        self.save_data["butt_button_unlocked"] = self.butt_button_unlocked
        self.save_data["mothers_name"] = self.mothers_name
        
        self.save_data["combo_x3_count"] = self.combo_x3_count
        self.save_data["speed_demon_max_cpm"] = self.max_cpm_ever
        self.save_data["orgasms_in_sex_mode"] = self.orgasms_in_sex_mode
        
        self.save_data["oval_width"] = self.oval_width
        self.save_data["oval_current_height"] = self.oval_current_height
        self.save_data["oval_max_height"] = self.oval_max_height
        self.save_data["oval_increase_step"] = self.oval_increase_step
        self.save_data["is_beige_circle_visible"] = self.is_beige_circle_visible
        
        session_duration = int(time.time() - self.session_start_time)
        self.save_data["total_playtime"] = self.total_lifetime_playtime + session_duration
        self.save_data["last_session_time"] = int(time.time())

        achievements_dict = {}
        for key, achievement in self.achievements.items():
            achievements_dict[key] = achievement.unlocked
        self.save_data["achievements_unlocked"] = achievements_dict
        
        # Сохранить скины
        self.save_data["skins"] = self.skin_manager.to_dict()

        SaveManager.save_game(self.save_data)

    def _reset_progress(self):
        """Сбросить весь прогресс"""
        # Закрыть диалог подтверждения
        self.reset_dialog_active = False
        self.reset_confirmation = False
        self.message_box = None
        
        SaveManager.delete_save()
        self.save_data = SaveManager.get_default_save()
        
        # Перезагрузить переменные
        self.achievement_count = 0
        self.max_clicks = 50
        self.oval_width = 15
        self.oval_current_height = 150
        self.oval_max_height = 200
        self.is_beige_circle_visible = True
        self.butt_button_unlocked = False
        self.butt_button.visible = False
        self.mothers_name = ""
        self.session_clicks = 0
        self.total_lifetime_playtime = 0
        self.session_start_time = time.time()
        self.best_combo_session = 1
        self.click_count = 0
        self.combo_multiplier = 1
        self.combo_x3_count = 0
        self.orgasms_in_sex_mode = 0
        
        # Перезагрузить достижения
        self._initialize_achievements()
        
        # Перезагрузить скины
        self.skin_manager = SkinManager()
        self.skins_shop.skin_manager = self.skin_manager
        
        # Показать уведомление об успешном сбросе
        self.message_box = MessageBox(
            "✓ PROGRESS RESET",
            "All progress has been reset!\nStarting fresh!"
        )

    def update(self):
        """Обновление игры"""
        if self.input_box and self.input_box.active:
            return
        if self.message_box and self.message_box.active:
            return
        if self.reset_dialog_active:
            return
        if self.skins_shop.active:
            return
        if self.achievements_screen.active:
            return
        if self.statistics_screen.active:
            return

        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()

        self.animation_time += 0.016
        if self.animation_time > 2 * math.pi:
            self.animation_time = 0

        if self.moving_up:
            self.vertical_offset -= self.vertical_step
            if self.vertical_offset <= self.vertical_min:
                self.moving_up = False
        else:
            self.vertical_offset += self.vertical_step
            if self.vertical_offset >= self.vertical_max:
                self.moving_up = True

        for i in range(len(self.particles) - 1, -1, -1):
            self.particles[i].update()
            if not self.particles[i].is_alive:
                self.particles.pop(i)

        for i in range(len(self.floating_texts) - 1, -1, -1):
            self.floating_texts[i].update(0.016)
            if not self.floating_texts[i].is_alive:
                self.floating_texts.pop(i)

        self.speech_bubble_manager.update(0.016)

        if self.combo_time_left > 0:
            self.combo_time_left -= 0.016
            self.combo_text_alpha = min(self.combo_text_alpha + 3, 255)
        elif self.combo_multiplier > 1:
            self.combo_multiplier = 1
            self.combo_text = "COMBO LOST!"
            self.combo_text_alpha = 255

        if self.combo_text_alpha > 0:
            self.combo_text_alpha = max(self.combo_text_alpha - 2, 0)

        if self.jumping:
            self.jump_height -= 16
            if self.jump_height <= -48:
                self.jumping = False
        else:
            self.jump_height += 64
            if self.jump_height >= 0:
                self.jump_height = 0

        if self.is_oval_stretching and self.oval_current_height < self.oval_max_height:
            self.oval_current_height += self.oval_stretch_speed

        if self.click_count >= self.max_clicks and not self.is_scaling_down:
            self.is_scaling_down = True
        
        if self.is_scaling_down:
            self.circle_scale -= 0.02
            if self.circle_scale <= 0.95:
                self.is_scaling_down = False
        else:
            self.circle_scale += 0.02
            if self.circle_scale >= 1.1:
                self.circle_scale = 1.0

        if self.butt_moving_in:
            self.butt_offset += 5
            if self.butt_offset >= 30:
                self.butt_moving_in = False
        elif self.butt_offset > 0:
            self.butt_offset -= 5

        self.idle_timer += 0.016
        drain_interval = max(0.3, 0.8 - self.achievement_count * 0.005)
        if self.idle_timer > drain_interval and self.click_count > 0 and self.click_count < self.max_clicks:
            drain_rate = max(1, int(self.max_clicks * 0.015))
            if self.butt_mode:
                drain_rate = int(drain_rate * 1.5)
            self.click_count = max(0, self.click_count - drain_rate)
            self.idle_timer = 0
            if self.click_count == 0:
                self.smiley_state = SmileyState.NEUTRAL
                self.girl_smiley_state = SmileyState.NEUTRAL

        if self.screen_shake > 0:
            self.screen_shake -= 0.5

        if self.flash_alpha > 0:
            self.flash_alpha -= 5

        self.music_button.update(mouse_pos, mouse_pressed)
        if self.butt_button_unlocked:
            self.butt_button.update(mouse_pos, mouse_pressed)
        self.skins_button.update(mouse_pos, mouse_pressed)
        self.achievements_button.update(mouse_pos, mouse_pressed)
        self.statistics_button.update(mouse_pos, mouse_pressed)
        self.reset_button.update(mouse_pos, mouse_pressed)

        self._auto_save()

    def handle_events(self):
        """Обработка событий"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.reset_dialog_active:
                    # Обработка диалога подтверждения сброса
                    self._handle_reset_confirmation(event.pos)
                elif self.input_box and self.input_box.active:
                    result = self.input_box.handle_event(event)
                    if result is not None:
                        self.mothers_name = result
                        self.input_box = None
                        self.dialog_waiting = False
                    elif result is None and not self.input_box.active:
                        if not self.mothers_name:
                            self.mothers_name = "Mother"
                        self.input_box = None
                        self.dialog_waiting = False
                elif self.message_box and self.message_box.active:
                    self.message_box.handle_click(event.pos)
                    if not self.message_box.active:
                        self.message_box = None
                elif self.skins_shop.active:
                    self.skins_shop.handle_click(event.pos, self.achievement_count)
                elif self.achievements_screen.active:
                    self.achievements_screen.handle_click(event.pos, self.achievements)
                elif self.statistics_screen.active:
                    self.statistics_screen.handle_click(event.pos)
                else:
                    self._handle_click(event.pos)
            elif event.type == pygame.KEYDOWN:
                if self.input_box and self.input_box.active:
                    result = self.input_box.handle_event(event)
                    if result is not None:
                        self.mothers_name = result
                        self.input_box = None
                        self.dialog_waiting = False
                elif event.key == pygame.K_ESCAPE:
                    if self.reset_dialog_active:
                        self.reset_dialog_active = False
                    elif self.message_box:
                        self.message_box.active = False
                        self.message_box = None
                    elif self.skins_shop.active:
                        self.skins_shop.active = False
                    elif self.achievements_screen.active:
                        self.achievements_screen.active = False
                    elif self.statistics_screen.active:
                        self.statistics_screen.active = False
                    else:
                        self.running = False

    def _handle_reset_confirmation(self, pos: Tuple[int, int]):
        """Обработать подтверждение сброса"""
        yes_rect = pygame.Rect(WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 + 100, 100, 50)
        no_rect = pygame.Rect(WINDOW_WIDTH // 2 + 50, WINDOW_HEIGHT // 2 + 100, 100, 50)
        
        if yes_rect.collidepoint(pos):
            self._reset_progress()
        elif no_rect.collidepoint(pos):
            self.reset_dialog_active = False

    def _handle_click(self, pos: Tuple[int, int]):
        """Обработка клика мышью"""
        if self.music_button.rect.collidepoint(pos):
            if self.music_playing:
                pygame.mixer.music.pause()
                self.music_button.text = "🔇 MUSIC"
                self.music_playing = False
            else:
                pygame.mixer.music.unpause()
                self.music_button.text = "🔊 MUSIC"
                self.music_playing = True
            return

        if self.butt_button_unlocked and self.butt_button.rect.collidepoint(pos):
            self.butt_mode = not self.butt_mode
            self.butt_button.text = "💦 MAST." if self.butt_mode else "💋 SEX"
            return

        if self.skins_button.rect.collidepoint(pos):
            self.skins_shop.toggle()
            return

        if self.achievements_button.rect.collidepoint(pos):
            self.achievements_screen.toggle()
            return

        if self.statistics_button.rect.collidepoint(pos):
            self.statistics_screen.toggle()
            return

        if self.reset_button.rect.collidepoint(pos):
            # Открыть диалог подтверждения
            self.reset_dialog_active = True
            return

        smiley_rect = pygame.Rect(self.smiley_x, self.smiley_y, 
                                  self.smiley_size, self.smiley_size)
        if smiley_rect.collidepoint(pos):
            self._handle_smiley_click(pos)
            return

        if self.butt_mode:
            girl_smiley_rect = pygame.Rect(self.girl_smiley_x, self.girl_smiley_y,
                                           self.girl_smiley_size, self.girl_smiley_size)
            if girl_smiley_rect.collidepoint(pos):
                self._handle_smiley_click(pos)
                return

        self._process_shape_click()

    def _handle_smiley_click(self, pos: Tuple[int, int]):
        """Обработка клика по смайлу"""
        self.butt_clicked_count += 1
        messages = [
            "Welcome to SexPenis 2.0! Masturbate with me to get pleasure!",
            "Stop touching me! Masturbate me.",
            "Masturbate faster! I'm getting angry!",
            "MASTURBATE ME! WHY ARE YOU RUINING MY LIFE?!",
            "IF I HAD HANDS! JUST EXIT THE GAME!",
            "WHAT A BITCH YOU ARE! SIGH AND EXIT!",
            "you drove me crazy",
        ]
        
        if self.butt_clicked_count <= len(messages):
            self.message_box = MessageBox("Smiley says:", messages[self.butt_clicked_count - 1])
            if self.butt_clicked_count == len(messages):
                self.running = False

    def _process_shape_click(self):
        """Обработка клика по фигурам"""
        if not self.jumping:
            self.jumping = True
            self._spawn_click_particles()
            self.sound_manager.play_click()

        current_time = time.time()
        time_since_last_click = current_time - self.last_click_time
        self.last_click_time = current_time
        self.idle_timer = 0

        self.click_timestamps.append(current_time)
        self.click_timestamps = [t for t in self.click_timestamps if current_time - t <= 60.0]
        current_cpm = len(self.click_timestamps)
        if current_cpm > self.max_cpm_ever:
            self.max_cpm_ever = current_cpm

        difficulty_multiplier = 1.0 + (self.achievement_count * 0.08)
        
        if self.butt_mode:
            difficulty_multiplier *= 1.2

        if time_since_last_click < 0.25:
            self.successful_clicks += 1
            if self.successful_clicks >= self.click_threshold:
                prev_multiplier = self.combo_multiplier
                self.combo_multiplier = min(self.combo_multiplier + 1, 3)
                self.combo_text = f"x{self.combo_multiplier} COMBO!"
                self.successful_clicks = 0
                self.sound_manager.play_combo()
                
                if self.combo_multiplier == 3:
                    self.combo_x3_count += 1
                    self.best_combo_session = 3
                
                for i in range(5):
                    angle = (math.pi * 2 * i) / 5
                    vx = math.cos(angle) * 3
                    vy = math.sin(angle) * 3
                    self.particles.append(Particle(
                        WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2,
                        vx, vy, 1.0, COLOR_GOLD, 4
                    ))
            else:
                self.combo_text = f"x{self.combo_multiplier} COMBO!"
            self.combo_time_left = 0.9
        else:
            self.combo_time_left = 0
            self.combo_multiplier = 1
            self.combo_text = ""
            self.successful_clicks = 0

        self.is_cheating = time_since_last_click < 0.02

        base_clicks = (self.achievement_count // 3) + 1
        total_clicks = int(base_clicks * self.combo_multiplier / difficulty_multiplier)

        self.click_count += total_clicks
        self.session_clicks += total_clicks
        
        if self.click_count > self.max_clicks:
            self.click_count = self.max_clicks

        fill_percentage = self.click_count / self.max_clicks

        if fill_percentage < 0.5:
            self.smiley_state = SmileyState.NEUTRAL
            self.girl_smiley_state = SmileyState.NEUTRAL
        elif fill_percentage < 0.8:
            self.smiley_state = SmileyState.HAPPY
            self.girl_smiley_state = SmileyState.HAPPY
        elif fill_percentage < 1.0:
            self.smiley_state = SmileyState.VERY_HAPPY
            self.girl_smiley_state = SmileyState.VERY_HAPPY
        else:
            self.smiley_state = SmileyState.ORGASM
            self.girl_smiley_state = SmileyState.ORGASM
            self._handle_orgasm()

    def _spawn_click_particles(self):
        """Спавн частиц при клике"""
        for _ in range(3):
            angle = random.random() * math.pi * 2
            vx = math.cos(angle) * 2
            vy = math.sin(angle) * 2
            self.particles.append(Particle(
                WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2,
                vx, vy, 0.5, (255, 150, 100), 3
            ))

    def _handle_orgasm(self):
        """Обработка оргазма"""
        self.sound_manager.play_orgasm()
        self.screen_shake = 10
        self.flash_alpha = 200
        
        if self.butt_mode:
            self.orgasms_in_sex_mode += 1
            self.speech_bubble_manager.add_bubble(
                WINDOW_WIDTH // 2, 
                WINDOW_HEIGHT // 2 - 100,
                is_girl=False,
                duration=2.0
            )
        
        if self.first_orgasm_time is None:
            self.first_orgasm_time = time.time()
        
        self.message_box = MessageBox(
            "💦 ORGASM!",
            "I came! My penis got wider and taller!"
        )
        self.achievement_count += 1
        self.click_count = 0
        
        self.max_clicks = 50 + (self.achievement_count * 40)

        self._check_achievements()

        if self.achievement_count <= 35:
            self.oval_max_height = 150 + self.achievement_count * 4
            if not self.is_oval_stretching:
                self.is_oval_stretching = True

        if self.achievement_count == 20 and self.is_beige_circle_visible:
            self.is_beige_circle_visible = False
            self.message_box = MessageBox(
                "✓ PROGRESS!",
                "I stretched my phimosis and now it's gone! Freedom!"
            )

        if self.achievement_count >= 8 and not self.butt_button_unlocked:
            self.butt_button_unlocked = True
            self.butt_button.visible = True
            self.message_box = MessageBox(
                "🔓 NEW MODE!",
                "Reached 8 orgasms! Sex mode unlocked!"
            )
            self.sound_manager.play_achievement()

        if self.achievement_count >= 55:
            self.oval_width = 100
        else:
            self.oval_width += self.oval_increase_step

        if self.oval_width >= 100:
            self.oval_width = 100

    def _check_achievements(self):
        """Проверка и уведомление об достижениях"""
        current_playtime = int(time.time() - self.session_start_time)
        total_clicks_all = self.total_clicks_lifetime + self.session_clicks

        time_to_first_orgasm = None
        if self.first_orgasm_time is not None:
            time_to_first_orgasm = self.first_orgasm_time - self.session_start_orgasm_check

        achievement_checks = {
            "FIRST_NUT": self.achievement_count >= 1,
            "COLLECTOR": self.achievement_count >= 10,
            "MARATHON": self.achievement_count >= 50,
            "PERFECT_COMBO": self.combo_x3_count >= 10,
            "BUTT_MASTER": self.achievement_count >= 8,
            "QUICK_NUT": time_to_first_orgasm is not None and time_to_first_orgasm < 30,
            "MARATHON_RUNNER": self.achievement_count >= 100,
            "LEGENDARY": self.achievement_count >= 200,
            "CLICKING_LEGEND": total_clicks_all >= 1000,
            "SUPER_CLICKER": total_clicks_all >= 5000,
            "COMBO_MASTER": self.combo_x3_count >= 50,
            "SEXPERT": self.orgasms_in_sex_mode >= 50,
            "PHIMOSIS_FIGHTER": self.achievement_count >= 35,
            "BIG_DICK_ENERGY": self.oval_width >= 100,
            "PATIENT": current_playtime >= 300,
            "SPEEDRUNNER": time_to_first_orgasm is not None and time_to_first_orgasm < 10,
            "IDLE_CLICKER": self.achievement_count >= 20,
            "COMBO_GURU": self.combo_x3_count >= 100,
            "PERSISTENCE": current_playtime >= 3600,
            "SPEED_DEMON": self.max_cpm_ever >= 500,
        }

        for achievement_key, condition in achievement_checks.items():
            if condition and not self.achievements[achievement_key].unlocked:
                self.achievements[achievement_key].unlocked = True
                self._show_achievement_notification(self.achievements[achievement_key])

    def _show_achievement_notification(self, achievement: Achievement):
        """Показать уведомление о достижении"""
        self.sound_manager.play_achievement()
        
        for i in range(10):
            angle = (math.pi * 2 * i) / 10
            vx = math.cos(angle) * 4
            vy = math.sin(angle) * 4
            self.particles.append(Particle(
                WINDOW_WIDTH // 2, 100,
                vx, vy, 1.5, achievement.badge_color, 6
            ))
        
        self.message_box = MessageBox(
            "🏆 ACHIEVEMENT UNLOCKED!",
            f"{achievement.name}\n{achievement.description}"
        )

    def draw(self):
        """Рисование игры"""
        self.screen.fill(COLOR_BG_DARK)
        
        shake_offset_x = 0
        shake_offset_y = 0
        if self.screen_shake > 0:
            shake_offset_x = random.randint(-int(self.screen_shake), int(self.screen_shake))
            shake_offset_y = random.randint(-int(self.screen_shake), int(self.screen_shake))

        temp_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        
        self._draw_background_on(temp_surface)

        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2

        if self.butt_mode:
            self._draw_butt_mode(temp_surface, center_x, center_y)
        else:
            self._draw_normal_mode(temp_surface, center_x, center_y)

        self._draw_particles_on(temp_surface)
        self._draw_floating_texts_on(temp_surface)
        self._draw_buttons_on(temp_surface)

        self.speech_bubble_manager.draw(temp_surface)

        if self.screen_shake > 0:
            self.screen.blit(temp_surface, (shake_offset_x, shake_offset_y))
        else:
            self.screen.blit(temp_surface, (0, 0))

        if self.flash_alpha > 0:
            flash_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            flash_surface.set_alpha(self.flash_alpha)
            flash_surface.fill(COLOR_WHITE)
            self.screen.blit(flash_surface, (0, 0))

        if self.input_box and self.input_box.active:
            self.input_box.draw(self.screen)
        elif self.reset_dialog_active:
            self._draw_reset_confirmation()
        elif self.message_box and self.message_box.active:
            self.message_box.draw(self.screen)
        
        if self.skins_shop.active:
            self.skins_shop.draw(self.screen, self.achievement_count)
        elif self.achievements_screen.active:
            self.achievements_screen.draw(self.screen, self.achievements)
        elif self.statistics_screen.active:
            session_time = int(time.time() - self.session_start_time)
            stats = {
                "achievement_count": self.achievement_count,
                "total_clicks": self.total_clicks_lifetime + self.session_clicks,
                "best_combo": max(self.best_combo_session, self.combo_multiplier),
                "total_playtime": self.total_lifetime_playtime + session_time,
                "butt_button_unlocked": self.butt_button_unlocked,
                "combo_x3_count": self.combo_x3_count,
                "orgasms_in_sex_mode": self.orgasms_in_sex_mode,
                "max_cpm": self.max_cpm_ever,
            }
            self.statistics_screen.draw(self.screen, stats)

        pygame.display.flip()

    def _draw_reset_confirmation(self):
        """Рисовать диалог подтверждения сброса"""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        # Основное окно
        dialog_width = 550
        dialog_height = 320
        dialog_x = (WINDOW_WIDTH - dialog_width) // 2
        dialog_y = (WINDOW_HEIGHT - dialog_height) // 2

        # Градиентный фон
        for i in range(dialog_height):
            ratio = i / dialog_height
            r = int(60 * (1 - ratio) + 40 * ratio)
            g = int(20 * (1 - ratio) + 20 * ratio)
            b = int(60 * (1 - ratio) + 40 * ratio)
            pygame.draw.line(
                self.screen, (r, g, b),
                (dialog_x, dialog_y + i),
                (dialog_x + dialog_width, dialog_y + i)
            )

        # Границы
        pygame.draw.rect(self.screen, (255, 100, 100), 
                        (dialog_x, dialog_y, dialog_width, dialog_height), 3)

        # Иконка и заголовок
        title_font = pygame.font.Font(None, 44)
        title = title_font.render("⚠️  ATTENTION!", True, (255, 100, 100))
        title_rect = title.get_rect(centerx=WINDOW_WIDTH // 2, y=dialog_y + 30)
        self.screen.blit(title, title_rect)

        # Разделитель
        pygame.draw.line(self.screen, (150, 50, 50),
                        (dialog_x + 30, dialog_y + 90),
                        (dialog_x + dialog_width - 30, dialog_y + 90), 2)

        # Текст предупреждения
        msg_font = pygame.font.Font(None, 28)
        msg_lines = [
            "All your progress will be permanently deleted!",
            "This cannot be undone!",
            "",
            "Are you absolutely sure?"
        ]
        
        msg_y = dialog_y + 120
        for line in msg_lines:
            if line:
                msg = msg_font.render(line, True, (255, 200, 200))
                msg_rect = msg.get_rect(centerx=WINDOW_WIDTH // 2, y=msg_y)
                self.screen.blit(msg, msg_rect)
            msg_y += 40

        # Кнопки
        button_font = pygame.font.Font(None, 24)
        yes_rect = pygame.Rect(dialog_x + 80, dialog_y + 260, 120, 50)
        no_rect = pygame.Rect(dialog_x + 350, dialog_y + 260, 120, 50)

        # YES кнопка
        pygame.draw.rect(self.screen, (200, 50, 50), yes_rect)
        pygame.draw.rect(self.screen, (255, 100, 100), yes_rect, 3)
        yes_text = button_font.render("YES, RESET", True, COLOR_WHITE)
        yes_text_rect = yes_text.get_rect(center=yes_rect.center)
        self.screen.blit(yes_text, yes_text_rect)

        # NO кнопка
        pygame.draw.rect(self.screen, (50, 150, 50), no_rect)
        pygame.draw.rect(self.screen, (100, 255, 100), no_rect, 3)
        no_text = button_font.render("NO, CANCEL", True, COLOR_WHITE)
        no_text_rect = no_text.get_rect(center=no_rect.center)
        self.screen.blit(no_text, no_text_rect)

    def _draw_background_on(self, surface):
        """Рисование фона"""
        # Красивый градиент с фиолетовыми оттенками
        for i in range(WINDOW_HEIGHT):
            ratio = i / WINDOW_HEIGHT
            r = int(20 * (1 - ratio) + 30 * ratio)
            g = int(10 * (1 - ratio) + 15 * ratio)
            b = int(40 * (1 - ratio) + 50 * ratio)
            pygame.draw.line(surface, (r, g, b), (0, i), (WINDOW_WIDTH, i))

        # Пульсирующий свет при оргазме
        if self.smiley_state == SmileyState.ORGASM:
            pulse = math.sin(self.animation_time * 4) * 0.3 + 0.7
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(int(50 * pulse))
            overlay.fill((255, 50, 100))
            surface.blit(overlay, (0, 0))

        # Анимированные звёзды / частицы фона
        star_count = 20
        for i in range(star_count):
            star_x = (WINDOW_WIDTH * (i % 6) // 6) + math.sin(self.animation_time + i * 0.5) * 30
            star_y = (WINDOW_HEIGHT * (i // 6) // 3) + math.cos(self.animation_time + i * 0.7) * 30
            star_size = int(1 + math.sin(self.animation_time + i) * 0.5)
            color_value = int(100 + math.sin(self.animation_time + i * 1.5) * 100)
            pygame.draw.circle(surface, (color_value, color_value // 2, color_value + 50),
                              (int(star_x), int(star_y)), star_size)

        # Сетка с неоновым эффектом
        grid_color = (20, 80, 120)
        for x in range(0, WINDOW_WIDTH, 150):
            pygame.draw.line(surface, grid_color, (x, 0), (x, WINDOW_HEIGHT), 1)
        for y in range(0, WINDOW_HEIGHT, 150):
            pygame.draw.line(surface, grid_color, (0, y), (WINDOW_WIDTH, y), 1)

    def _draw_particles_on(self, surface):
        """Рисование частиц"""
        for particle in self.particles:
            particle.draw(surface)

    def _draw_floating_texts_on(self, surface):
        """Рисование всплывающих текстов"""
        for text in self.floating_texts:
            text.draw(surface)

    def _draw_buttons_on(self, surface):
        """Рисование кнопок"""
        self.music_button.draw(surface)
        if self.butt_button.visible:
            self.butt_button.draw(surface)
        self.skins_button.draw(surface)
        self.achievements_button.draw(surface)
        self.statistics_button.draw(surface)
        self.reset_button.draw(surface)

    def _draw_normal_mode(self, surface, center_x: int, center_y: int):
        """Рисование обычного режима"""
        left_circle_x = center_x - 100
        right_circle_x = center_x
        circle_y = center_y + self.jump_height - 50 + self.vertical_offset

        circle_radius = int(50 * self.circle_scale)

        shadow_color = (80, 0, 0)
        pygame.draw.circle(surface, shadow_color, 
                          (left_circle_x + 5 + circle_radius, 
                           circle_y + 5 + circle_radius), circle_radius)
        pygame.draw.circle(surface, shadow_color,
                          (right_circle_x + 5 + circle_radius,
                           circle_y + 5 + circle_radius), circle_radius)

        pygame.draw.circle(surface, (255, 245, 210),
                          (left_circle_x + circle_radius, circle_y + circle_radius),
                          circle_radius)
        pygame.draw.circle(surface, (0, 0, 0),
                          (left_circle_x + circle_radius, circle_y + circle_radius),
                          circle_radius, 2)

        pygame.draw.circle(surface, (255, 245, 210),
                          (right_circle_x + circle_radius, circle_y + circle_radius),
                          circle_radius)
        pygame.draw.circle(surface, (0, 0, 0),
                          (right_circle_x + circle_radius, circle_y + circle_radius),
                          circle_radius, 2)

        self._draw_hair(surface, left_circle_x + circle_radius, circle_y + circle_radius, circle_radius)
        self._draw_hair(surface, right_circle_x + circle_radius, circle_y + circle_radius, circle_radius)

        # РИСУЕМ ПОЛНЫЙ ПЕНИС СО СКИНОМ
        self._draw_full_penis(surface, center_x, circle_y)

        # Прогресс-полоса (заполнение пениса)
        fill_ratio = self.click_count / self.max_clicks
        circle_on_oval_width = self.oval_width + 15
        circle_on_oval_x = center_x - circle_on_oval_width // 2
        circle_on_oval_y = circle_y - 125 - 50 + self.vertical_offset - (self.oval_current_height - self.oval_base_height)

        pink_r = int(255 - 105 * fill_ratio)
        pink_g = int(220 - 220 * fill_ratio)
        pink_b = int(220 - 220 * fill_ratio)
        pygame.draw.ellipse(surface, (pink_r, pink_g, pink_b),
                           (circle_on_oval_x, circle_on_oval_y, 
                            circle_on_oval_width, 100))
        pygame.draw.ellipse(surface, (0, 0, 0),
                           (circle_on_oval_x, circle_on_oval_y,
                            circle_on_oval_width, 100), 2)

        pygame.draw.line(surface, (0, 0, 0),
                        (circle_on_oval_x + circle_on_oval_width // 2, circle_on_oval_y),
                        (circle_on_oval_x + circle_on_oval_width // 2, circle_on_oval_y + 25), 2)

        if self.is_beige_circle_visible:
            beige_height = 20
            pygame.draw.ellipse(surface, (255, 215, 160),
                               (circle_on_oval_x, circle_on_oval_y + 100 - beige_height,
                                circle_on_oval_width, beige_height))
            pygame.draw.ellipse(surface, (150, 80, 50),
                               (circle_on_oval_x, circle_on_oval_y + 100 - beige_height,
                                circle_on_oval_width, beige_height), 2)

        if self.splash_size > 1:
            splash_origin_x = circle_on_oval_x + circle_on_oval_width // 2
            splash_origin_y = circle_on_oval_y
            
            for i in range(self.splash_size):
                droplet_size = random.randint(3, 6)
                min_angle = -100 * math.pi / 180
                max_angle = -65 * math.pi / 180
                angle = random.uniform(min_angle, max_angle)
                distance = random.randint(self.splash_size // 2, self.splash_size)
                offset_x = int(math.cos(angle) * distance)
                offset_y = int(math.sin(angle) * distance)
                droplet_x = splash_origin_x + offset_x
                droplet_y = splash_origin_y + offset_y
                pygame.draw.circle(surface, COLOR_WHITE, (droplet_x, droplet_y), droplet_size // 2)

        self._draw_progress_bar(surface, center_x)
        self._draw_smiley_with_skin(surface)
        self._draw_combo_text(surface, center_x)

        if self.is_cheating:
            self._draw_cheating_message(surface)

    def _draw_butt_mode(self, surface, center_x: int, center_y: int):
        """Рисование режима попы"""
        butt_y = 100 + self.vertical_offset

        shake = math.sin(self.animation_time * 5) * 2

        pygame.draw.ellipse(surface, (80, 0, 0),
                           (center_x - 140 + 5, butt_y + 5 + self.butt_offset + shake, 280, 160))

        pygame.draw.ellipse(surface, (255, 220, 180),
                           (center_x - 150, butt_y + 20 + self.butt_offset + shake, 130, 150))
        pygame.draw.ellipse(surface, (255, 180, 140),
                           (center_x - 150, butt_y + 20 + self.butt_offset + shake, 130, 150), 2)

        pygame.draw.ellipse(surface, (255, 220, 180),
                           (center_x + 20, butt_y + 20 + self.butt_offset + shake, 130, 150))
        pygame.draw.ellipse(surface, (255, 180, 140),
                           (center_x + 20, butt_y + 20 + self.butt_offset + shake, 130, 150), 2)

        pygame.draw.ellipse(surface, (50, 0, 0),
                           (center_x - 150, butt_y + 50 + self.butt_offset + shake, 130, 100))
        pygame.draw.ellipse(surface, (50, 0, 0),
                           (center_x + 20, butt_y + 50 + self.butt_offset + shake, 130, 100))

        circle_y = center_y + self.jump_height - 50 + self.vertical_offset
        circle_radius = int(50 * self.circle_scale)
        
        left_circle_x = center_x - 100
        right_circle_x = center_x
        
        shadow_color = (80, 0, 0)
        pygame.draw.circle(surface, shadow_color, 
                          (left_circle_x + 5 + circle_radius, 
                           circle_y + 5 + circle_radius), circle_radius)
        pygame.draw.circle(surface, shadow_color,
                          (right_circle_x + 5 + circle_radius,
                           circle_y + 5 + circle_radius), circle_radius)

        pygame.draw.circle(surface, (255, 245, 210),
                          (left_circle_x + circle_radius, circle_y + circle_radius),
                          circle_radius)
        pygame.draw.circle(surface, (0, 0, 0),
                          (left_circle_x + circle_radius, circle_y + circle_radius),
                          circle_radius, 2)

        pygame.draw.circle(surface, (255, 245, 210),
                          (right_circle_x + circle_radius, circle_y + circle_radius),
                          circle_radius)
        pygame.draw.circle(surface, (0, 0, 0),
                          (right_circle_x + circle_radius, circle_y + circle_radius),
                          circle_radius, 2)

        self._draw_hair(surface, left_circle_x + circle_radius, circle_y + circle_radius, circle_radius)
        self._draw_hair(surface, right_circle_x + circle_radius, circle_y + circle_radius, circle_radius)
        
        # РИСУЕМ ПОЛНЫЙ ПЕНИС СО СКИНОМ
        self._draw_full_penis(surface, center_x, circle_y)

        # Прогресс-полоса (заполнение пениса)
        fill_ratio = self.click_count / self.max_clicks
        circle_on_oval_width = self.oval_width + 15
        circle_on_oval_x = center_x - circle_on_oval_width // 2
        circle_on_oval_y = circle_y - 125 - 50 + self.vertical_offset - (self.oval_current_height - self.oval_base_height)

        pink_r = int(255 - 105 * fill_ratio)
        pink_g = int(220 - 220 * fill_ratio)
        pink_b = int(220 - 220 * fill_ratio)
        pygame.draw.ellipse(surface, (pink_r, pink_g, pink_b),
                           (circle_on_oval_x, circle_on_oval_y, 
                            circle_on_oval_width, 100))
        pygame.draw.ellipse(surface, (0, 0, 0),
                           (circle_on_oval_x, circle_on_oval_y,
                            circle_on_oval_width, 100), 2)

        self._draw_progress_bar(surface, center_x)
        self._draw_combo_text(surface, center_x)
        self._draw_smiley_with_skin(surface)
        self._draw_girl_smiley_with_skin(surface)

    def _draw_full_penis(self, surface, center_x: int, circle_y: int):
        """Рисование ПОЛНОГО пениса со скином (ствол + одна головка + 2 яйца)"""
        penis_skin = self.skin_manager.get_current_skin("penis")
        
        # Ствол пениса
        oval_x = center_x - self.oval_width // 2
        oval_y = circle_y - 75 - (self.oval_current_height - self.oval_base_height)
        pulse = math.sin(self.animation_time * 3) * 2
        
        # ========== ЧАСТЬ 1: РИСУЕМ ТОЛЬКО СКИН ==========
        
        # СТВОЛ (СКИН)
        pygame.draw.ellipse(surface, penis_skin.penis_main_color,
                           (oval_x, oval_y - pulse, self.oval_width, self.oval_current_height + pulse))
        
        # ГОЛОВКА пениса (СКИН, только одна, сверху)
        glans_size = int(self.oval_width * 1.3)
        glans_x = center_x - glans_size // 2
        glans_y = oval_y - pulse - glans_size // 2
        
        # Тень головки
        pygame.draw.circle(surface, (40, 0, 0), (glans_x + glans_size // 2 + 3, glans_y + glans_size // 2 + 3), glans_size // 2 + 1)
        
        # Сама головка (СКИН)
        pygame.draw.circle(surface, penis_skin.penis_glans_color, (glans_x + glans_size // 2, glans_y + glans_size // 2), glans_size // 2)
        
        # Блик на головке
        pygame.draw.circle(surface, (255, 255, 255), (glans_x + glans_size // 2 - 4, glans_y + glans_size // 2 - 4), 3)
        
        # ЯИЧКИ (ДВА штуки, снизу - СКИН)
        balls_y = circle_y + 80
        balls_size = int(self.oval_width * 0.8)
        left_ball_x = center_x - self.oval_width // 2 - balls_size // 2 - 5
        right_ball_x = center_x + self.oval_width // 2 + balls_size // 2 + 5
        
        # Левое яйцо (СКИН)
        pygame.draw.circle(surface, (40, 0, 0), (left_ball_x + 3, balls_y + 3), balls_size // 2)
        pygame.draw.circle(surface, penis_skin.penis_main_color, (left_ball_x, balls_y), balls_size // 2)
        
        # Правое яйцо (СКИН)
        pygame.draw.circle(surface, (40, 0, 0), (right_ball_x + 3, balls_y + 3), balls_size // 2)
        pygame.draw.circle(surface, penis_skin.penis_main_color, (right_ball_x, balls_y), balls_size // 2)
        
        # ========== ЧАСТЬ 2: РИСУЕМ ГРАНИЦЫ И ДЕТАЛИ ==========
        
        # Граница ствола
        pygame.draw.ellipse(surface, penis_skin.penis_accent_color,
                           (oval_x, oval_y - pulse, self.oval_width, self.oval_current_height + pulse), 2)
        
        # Граница головки
        pygame.draw.circle(surface, penis_skin.penis_accent_color, (glans_x + glans_size // 2, glans_y + glans_size // 2), glans_size // 2, 2)
        
        # Границы яичек
        pygame.draw.circle(surface, penis_skin.penis_accent_color, (left_ball_x, balls_y), balls_size // 2, 2)
        pygame.draw.circle(surface, penis_skin.penis_accent_color, (right_ball_x, balls_y), balls_size // 2, 2)
        
        # ========== ЧАСТЬ 3: СВЕЧЕНИЕ ==========
        if penis_skin.has_glow:
            # Свечение ствола
            pygame.draw.ellipse(surface, penis_skin.particle_color,
                               (oval_x - 3, oval_y - pulse - 3, self.oval_width + 6, self.oval_current_height + pulse + 6), 2)
            # Свечение головки
            pygame.draw.circle(surface, penis_skin.particle_color, (glans_x + glans_size // 2, glans_y + glans_size // 2), glans_size // 2 + 3, 2)
            # Свечение яичек
            pygame.draw.circle(surface, penis_skin.particle_color, (left_ball_x, balls_y), balls_size // 2 + 2, 1)
            pygame.draw.circle(surface, penis_skin.particle_color, (right_ball_x, balls_y), balls_size // 2 + 2, 1)

    def _draw_progress_bar(self, surface, center_x: int):
        """Рисование прогресс-бара"""
        charge_bar_x = (WINDOW_WIDTH - 450) // 2
        charge_bar_width = 450
        charge_bar_height = 40

        # Фон с эффектом
        pygame.draw.rect(surface, (40, 40, 60),
                        (charge_bar_x - 2, 8 + self.vertical_offset - 2,
                         charge_bar_width + 4, charge_bar_height + 4))
        pygame.draw.rect(surface, (60, 60, 90),
                        (charge_bar_x, 10 + self.vertical_offset,
                         charge_bar_width, charge_bar_height))

        # Полоса заполнения с градиентом
        fill_ratio = self.click_count / self.max_clicks
        fill_width = int(charge_bar_width * fill_ratio)
        if fill_width > 0:
            for i in range(fill_width):
                ratio = i / charge_bar_width
                r = int(100 + 155 * ratio)
                g = int(150 + 105 * ratio)
                b = int(100 - 100 * ratio)
                pygame.draw.line(surface, (r, g, b),
                               (charge_bar_x + i, 12 + self.vertical_offset),
                               (charge_bar_x + i, 48 + self.vertical_offset))

        # Граница
        pygame.draw.rect(surface, (150, 200, 255),
                        (charge_bar_x, 10 + self.vertical_offset,
                         charge_bar_width, charge_bar_height), 3)

        # Текст прогресса
        progress_text = f"{self.click_count} / {self.max_clicks}"
        text_surface = self.font_small.render(progress_text, True, COLOR_WHITE)
        text_rect = text_surface.get_rect(
            center=(charge_bar_x + charge_bar_width // 2,
                   10 + self.vertical_offset + charge_bar_height // 2))
        surface.blit(text_surface, text_rect)

        # Основная информация
        click_text = f"💦 Strokes: {self.click_count} / {self.max_clicks}"
        text_surface = self.font_large.render(click_text, True, (150, 255, 150))
        surface.blit(text_surface, (20, 70))

        achievement_text = f"🔞 Orgasms: {self.achievement_count}"
        text_surface = self.font_large.render(achievement_text, True, (255, 150, 150))
        text_rect = text_surface.get_rect(right=WINDOW_WIDTH - 20, top=70)
        surface.blit(text_surface, text_rect)

    def _draw_hair(self, surface, center_x: int, center_y: int, radius: int):
        """Рисование волос"""
        key = (center_x, center_y, radius)
        if key not in self._hair_cache:
            hair_lines = []
            hair_count = 60
            for _ in range(hair_count):
                angle = random.random() * 2 * math.pi
                hair_radius = radius * (0.8 + random.random() * 0.1)
                x1 = center_x + int(hair_radius * math.cos(angle))
                y1 = center_y + int(hair_radius * math.sin(angle))
                hair_angle = angle + (random.random() * 0.4 - 0.2)
                length = random.randint(10, 30)
                curvature = random.random() * 0.4 - 0.1
                x2 = x1 + int(length * math.cos(hair_angle + curvature))
                y2 = y1 + int(length * math.sin(hair_angle + curvature))
                thickness = random.randint(1, 3)
                hair_lines.append((x1, y1, x2, y2, thickness))
            self._hair_cache[key] = hair_lines
        
        for x1, y1, x2, y2, thickness in self._hair_cache[key]:
            pygame.draw.line(surface, COLOR_BLACK, (x1, y1), (x2, y2), thickness)

    def _draw_smiley_with_skin(self, surface):
        """Рисование смайлика с учетом скина"""
        skin = self.skin_manager.get_current_skin("smiley")
        self._draw_smiley_at_with_skin(surface, self.smiley_x, self.smiley_y, 
                                       self.smiley_size, self.smiley_state, skin, is_girl=False)
    
    def _draw_girl_smiley_with_skin(self, surface):
        """Рисование смайлика девушки с учетом скина"""
        skin = self.skin_manager.get_current_skin("girl")
        self._draw_smiley_at_with_skin(surface, self.girl_smiley_x, self.girl_smiley_y,
                                       self.girl_smiley_size, self.girl_smiley_state, skin, is_girl=True)

    def _draw_smiley_at_with_skin(self, surface, x: int, y: int, size: int, 
                                 state: SmileyState, skin, is_girl: bool = False):
        """Рисование смайла со скином"""
        center_x = x + size // 2
        center_y = y + size // 2

        pygame.draw.circle(surface, (40, 0, 0), (center_x + 5, center_y + 5), size // 2)

        # Используем цвета из скина
        pygame.draw.circle(surface, skin.smiley_color, (center_x, center_y), size // 2)
        pygame.draw.circle(surface, skin.smiley_border_color, (center_x, center_y),
                         size // 2, 2)
        
        # Свечение если оно есть
        if skin.has_glow:
            pygame.draw.circle(surface, skin.particle_color, (center_x, center_y),
                             size // 2 + 5, 2)

        eye_size = 8
        eye_y = y + 25
        
        if state != SmileyState.ORGASM:
            pygame.draw.circle(surface, (40, 40, 40), (x + 25, eye_y), eye_size)
            pygame.draw.circle(surface, (40, 40, 40), (x + 60, eye_y), eye_size)
            pygame.draw.circle(surface, COLOR_WHITE, (x + 27, eye_y + 2), 3)
            pygame.draw.circle(surface, COLOR_WHITE, (x + 62, eye_y + 2), 3)
        else:
            big_eye_size = 10
            big_eye_y = y + 20
            pygame.draw.circle(surface, (60, 60, 60), (x + 20, big_eye_y), big_eye_size)
            pygame.draw.circle(surface, (60, 60, 60), (x + 60, big_eye_y), big_eye_size)
            pygame.draw.circle(surface, COLOR_WHITE, (x + 24, big_eye_y + 3), 4)
            pygame.draw.circle(surface, COLOR_WHITE, (x + 64, big_eye_y + 3), 4)

        mouth_y = y + 60
        
        if state == SmileyState.NEUTRAL:
            pygame.draw.arc(surface, skin.smiley_mouth_color,
                          (x + 20, y + 50, 60, 30), 0, math.pi, 2)
        elif state == SmileyState.HAPPY:
            pygame.draw.line(surface, skin.smiley_mouth_color,
                           (x + 20, mouth_y), (x + 80, mouth_y), 2)
        elif state == SmileyState.VERY_HAPPY:
            pygame.draw.arc(surface, skin.smiley_mouth_color,
                          (x + 20, y + 50, 60, 30), math.pi, 2 * math.pi, 2)
        elif state == SmileyState.ORGASM:
            pygame.draw.ellipse(surface, (120, 0, 0) if not is_girl else (200, 0, 0),
                              (x + 20, y + 50, 60, 40))
            pygame.draw.ellipse(surface, skin.smiley_mouth_color, (x + 20, y + 50, 60, 40), 2)
            tongue_color = (255, 100, 150) if not is_girl else (255, 120, 150)
            pygame.draw.ellipse(surface, tongue_color, (x + 30, y + 60, 30, 20))

        if is_girl and self.mothers_name:
            nameFont = pygame.font.Font(None, 14)
            name_surface = nameFont.render(self.mothers_name, True, COLOR_WHITE)
            name_rect = name_surface.get_rect(centerx=center_x, top=y + size + 10)
            name_shadow = nameFont.render(self.mothers_name, True, COLOR_BLACK)
            surface.blit(name_shadow, (name_rect.x - 1, name_rect.y))
            surface.blit(name_shadow, (name_rect.x + 1, name_rect.y))
            surface.blit(name_shadow, (name_rect.x, name_rect.y - 1))
            surface.blit(name_shadow, (name_rect.x, name_rect.y + 1))
            surface.blit(name_surface, name_rect)

    def _draw_combo_text(self, surface, center_x: int):
        """Рисование текста комбо"""
        if self.combo_text_alpha > 0 and self.combo_text:
            text_surface = self.font_large.render(self.combo_text, True, COLOR_GOLD)
            text_rect = text_surface.get_rect(center=(center_x, 100 + self.vertical_offset))
            surface.blit(text_surface, text_rect)

    def _draw_cheating_message(self, surface):
        """Рисование сообщения про читинг"""
        cheating_text = "⚡ AUTOCLICKER DETECTED"
        text_surface = self.font_large.render(cheating_text, True, (255, 0, 0))
        text_rect = text_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        surface.blit(text_surface, text_rect)

    def run(self):
        """Основной цикл игры"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        self._on_quit()
        pygame.quit()
        sys.exit()

    def _on_quit(self):
        """Корректное завершение"""
        self.save_data["total_sessions"] = self.save_data.get("total_sessions", 0) + 1
        self._save_game()


# ============ ТОЧКА ВХОДА ============
if __name__ == "__main__":
    game = Game()
    game.run()