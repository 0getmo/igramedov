import json
import os
from typing import Dict, Any

SAVE_FILE = "savegame.json"

class SaveManager:
    """Управление сохранениями игры"""
    
    @staticmethod
    def get_default_save() -> Dict[str, Any]:
        """Получить сохранение по умолчанию"""
        return {
            # Основной прогресс
            "achievement_count": 0,
            "total_clicks": 0,
            "best_combo": 1,
            "butt_button_unlocked": False,
            "mothers_name": "",
            
            # Статистика времени
            "total_playtime": 0,  # в секундах
            "total_sessions": 0,  # количество сеансов
            "last_session_time": 0,
            
            # Размеры пениса
            "oval_width": 15,  # ширина пениса
            "oval_current_height": 150,  # высота пениса
            "oval_max_height": 200,  # максимальная высота
            "oval_increase_step": 3,  # шаг увеличения
            
            # Состояния
            "is_beige_circle_visible": True,  # видимость фимоза
            
            # Счётчики для достижений
            "combo_x3_count": 0,
            "speed_demon_max_cpm": 0,
            "orgasms_in_sex_mode": 0,
            
            # Достижения
            "achievements_unlocked": {
                "FIRST_NUT": False,
                "SPEED_DEMON": False,
                "COLLECTOR": False,
                "MARATHON": False,
                "PERFECT_COMBO": False,
                "BUTT_MASTER": False,
                "QUICK_NUT": False,
                "MARATHON_RUNNER": False,
                "LEGENDARY": False,
                "CLICKING_LEGEND": False,
                "SUPER_CLICKER": False,
                "COMBO_MASTER": False,
                "SEXPERT": False,
                "PHIMOSIS_FIGHTER": False,
                "BIG_DICK_ENERGY": False,
                "PATIENT": False,
                "SPEEDRUNNER": False,
                "IDLE_CLICKER": False,
                "COMBO_GURU": False,
                "PERSISTENCE": False,
            },
            
            # Скины
            "skins": {},
            
            # Версия сохранения (для совместимости)
            "save_version": 1,
        }

    @staticmethod
    def load_save() -> Dict[str, Any]:
        """Загрузить сохранение из файла"""
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                    save_data = json.load(f)
                print("✅ Сохранение загружено!")
                return save_data
            except Exception as e:
                print(f"❌ Ошибка загрузки сохранения: {e}")
                return SaveManager.get_default_save()
        print("📝 Новая игра!")
        return SaveManager.get_default_save()

    @staticmethod
    def save_game(game_data: Dict[str, Any]):
        """Сохранить игру в файл"""
        try:
            with open(SAVE_FILE, 'w', encoding='utf-8') as f:
                json.dump(game_data, f, ensure_ascii=False, indent=2)
            print("💾 Игра сохранена!")
            return True
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
            return False

    @staticmethod
    def delete_save():
        """Удалить сохранение (новая игра)"""
        if os.path.exists(SAVE_FILE):
            try:
                os.remove(SAVE_FILE)
                print("✅ Прогресс сброшен! Новая игра!")
                return True
            except Exception as e:
                print(f"❌ Ошибка при удалении: {e}")
                return False
        return True

    @staticmethod
    def get_save_info() -> Dict[str, Any]:
        """Получить информацию о сохранении"""
        save_data = SaveManager.load_save()
        
        return {
            "has_save": os.path.exists(SAVE_FILE),
            "orgasms": save_data.get("achievement_count", 0),
            "playtime": save_data.get("total_playtime", 0),
            "mothers_name": save_data.get("mothers_name", "Unknown"),
            "sex_mode_unlocked": save_data.get("butt_button_unlocked", False),
            "penis_width": save_data.get("oval_width", 15),
            "penis_height": save_data.get("oval_current_height", 150),
        }