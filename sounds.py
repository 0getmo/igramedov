import pygame
import os


class SoundManager:
    """Управление звуками в игре"""
    
    def __init__(self):
        self.sounds_enabled = True
        self.sound_volume = 0.5
        
        # Инициализируем звуки (создаём пустые, если файлов нет)
        self.click_sound = None
        self.orgasm_sound = None
        self.combo_sound = None
        self.achievement_sound = None
        
        self._load_sounds()

    def _load_sounds(self):
        """Загрузить звуки если они есть"""
        try:
            # Проверяем наличие папки со звуками
            if not os.path.exists("sounds"):
                os.makedirs("sounds")
                print("📁 Создана папка 'sounds' - положи туда MP3 файлы")
                return

            # Пытаемся загрузить звуки
            sound_files = {
                "click": "sounds/click.mp3",
                "orgasm": "sounds/orgasm.mp3",
                "combo": "sounds/combo.mp3",
                "achievement": "sounds/achievement.mp3",
            }

            for name, path in sound_files.items():
                if os.path.exists(path):
                    try:
                        sound = pygame.mixer.Sound(path)
                        sound.set_volume(self.sound_volume)
                        setattr(self, f"{name}_sound", sound)
                        print(f"✅ Загружен звук: {name}")
                    except Exception as e:
                        print(f"❌ Ошибка загрузки {name}: {e}")

        except Exception as e:
            print(f"❌ Ошибка инициализации звуков: {e}")

    def play_click(self):
        """Звук клика"""
        if self.sounds_enabled and self.click_sound:
            try:
                self.click_sound.play()
            except:
                pass

    def play_orgasm(self):
        """Звук оргазма"""
        if self.sounds_enabled and self.orgasm_sound:
            try:
                self.orgasm_sound.play()
            except:
                pass

    def play_combo(self):
        """Звук комбо"""
        if self.sounds_enabled and self.combo_sound:
            try:
                self.combo_sound.play()
            except:
                pass

    def play_achievement(self):
        """Звук достижения"""
        if self.sounds_enabled and self.achievement_sound:
            try:
                self.achievement_sound.play()
            except:
                pass

    def toggle_sounds(self):
        """Включить/выключить звуки"""
        self.sounds_enabled = not self.sounds_enabled
        return self.sounds_enabled

    def set_volume(self, volume: float):
        """Установить громкость (0.0 - 1.0)"""
        self.sound_volume = max(0.0, min(1.0, volume))
        for sound_attr in ["click_sound", "orgasm_sound", "combo_sound", "achievement_sound"]:
            sound = getattr(self, sound_attr, None)
            if sound:
                sound.set_volume(self.sound_volume)