"""Система скинов для Смайликов и Пениса"""
from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass
class Skin:
    """Класс скина"""
    id: str
    name: str
    description: str
    skin_type: str  # "smiley", "penis", "both"
    unlock_requirement: int  # количество оргазмов для разблокировки
    price: int  # цена в игровой валюте (если нужна)
    
    # Цвета для смайликов
    smiley_color: Tuple[int, int, int] = None
    smiley_border_color: Tuple[int, int, int] = None
    smiley_mouth_color: Tuple[int, int, int] = None
    
    # Цвета для пениса
    penis_main_color: Tuple[int, int, int] = None
    penis_glans_color: Tuple[int, int, int] = None
    penis_accent_color: Tuple[int, int, int] = None
    
    # Эффекты
    has_glow: bool = False
    has_particles: bool = False
    particle_color: Tuple[int, int, int] = None
    
    unlocked: bool = False


class SkinManager:
    """Менеджер скинов"""
    
    def __init__(self):
        self.skins: Dict[str, Skin] = {}
        self.current_smiley_skin = "default_smiley"
        self.current_penis_skin = "default_penis"
        self.current_girl_skin = "default_girl"
        self._initialize_skins()
    
    def _initialize_skins(self):
        """Инициализация всех скинов"""
        
        # ============ СМАЙЛИКИ ============
        smiley_skins = [
            Skin(
                "default_smiley", "Classic Yellow", "The original yellow smiley",
                "smiley", 0,
                price=0,
                smiley_color=(255, 255, 200),
                smiley_border_color=(80, 60, 0),
                smiley_mouth_color=(100, 60, 0),
                unlocked=True
            ),
            Skin(
                "cool_smiley", "Cool Shades", "Smiley with cool sunglasses",
                "smiley", 5,
                price=0,
                smiley_color=(255, 255, 100),
                smiley_border_color=(50, 50, 50),
                smiley_mouth_color=(100, 60, 0),
                has_glow=True,
                particle_color=(255, 215, 0)
            ),
            Skin(
                "fire_smiley", "Fire Mode", "Burning with passion!",
                "smiley", 15,
                price=0,
                smiley_color=(255, 100, 0),
                smiley_border_color=(180, 40, 0),
                smiley_mouth_color=(255, 0, 0),
                has_glow=True,
                has_particles=True,
                particle_color=(255, 50, 0)
            ),
            Skin(
                "ice_smiley", "Frozen", "Cool and collected",
                "smiley", 25,
                price=0,
                smiley_color=(100, 200, 255),
                smiley_border_color=(0, 100, 200),
                smiley_mouth_color=(50, 150, 255),
                has_glow=True,
                particle_color=(100, 200, 255)
            ),
            Skin(
                "gold_smiley", "Golden God", "Legendary status",
                "smiley", 50,
                price=0,
                smiley_color=(255, 215, 0),
                smiley_border_color=(180, 140, 0),
                smiley_mouth_color=(200, 150, 0),
                has_glow=True,
                has_particles=True,
                particle_color=(255, 215, 0)
            ),
            Skin(
                "neon_smiley", "Neon Lights", "Cyberpunk vibes",
                "smiley", 75,
                price=0,
                smiley_color=(0, 255, 200),
                smiley_border_color=(0, 150, 150),
                smiley_mouth_color=(255, 0, 255),
                has_glow=True,
                has_particles=True,
                particle_color=(0, 255, 200)
            ),
            Skin(
                "rainbow_smiley", "Rainbow", "All the colors!",
                "smiley", 100,
                price=0,
                smiley_color=(255, 165, 0),
                smiley_border_color=(200, 100, 0),
                smiley_mouth_color=(100, 60, 0),
                has_glow=True,
                has_particles=True,
                particle_color=(255, 0, 255)
            ),
            Skin(
                "demon_smiley", "Demon Mode", "Pure evil",
                "smiley", 150,
                price=0,
                smiley_color=(150, 0, 150),
                smiley_border_color=(80, 0, 80),
                smiley_mouth_color=(255, 0, 0),
                has_glow=True,
                has_particles=True,
                particle_color=(150, 0, 150)
            ),
        ]
        
        for skin in smiley_skins:
            self.skins[skin.id] = skin
        
        # ============ ДЕВУШКИ ============
        girl_skins = [
            Skin(
                "default_girl", "Pink Beauty", "Original pink smiley",
                "smiley", 0,
                price=0,
                smiley_color=(255, 182, 193),
                smiley_border_color=(150, 60, 80),
                smiley_mouth_color=(150, 60, 80),
                unlocked=True
            ),
            Skin(
                "angel_girl", "Angel", "Innocent and pure",
                "smiley", 8,
                price=0,
                smiley_color=(255, 240, 245),
                smiley_border_color=(200, 150, 180),
                smiley_mouth_color=(200, 100, 150),
                has_glow=True,
                particle_color=(255, 200, 200)
            ),
            Skin(
                "devil_girl", "Devil", "Naughty girl",
                "smiley", 20,
                price=0,
                smiley_color=(200, 50, 100),
                smiley_border_color=(150, 0, 50),
                smiley_mouth_color=(255, 0, 50),
                has_glow=True,
                particle_color=(200, 50, 100)
            ),
            Skin(
                "mermaid_girl", "Mermaid", "Sea goddess",
                "smiley", 35,
                price=0,
                smiley_color=(100, 200, 255),
                smiley_border_color=(50, 150, 200),
                smiley_mouth_color=(0, 150, 200),
                has_glow=True,
                has_particles=True,
                particle_color=(100, 200, 255)
            ),
            Skin(
                "vampire_girl", "Vampire", "Eternal beauty",
                "smiley", 60,
                price=0,
                smiley_color=(200, 100, 150),
                smiley_border_color=(100, 0, 50),
                smiley_mouth_color=(200, 0, 0),
                has_glow=True,
                particle_color=(200, 50, 100)
            ),
        ]
        
        for skin in girl_skins:
            self.skins[skin.id] = skin
        
        # ============ ПЕНИС ============
        penis_skins = [
            Skin(
                "default_penis", "Natural", "Standard appearance",
                "penis", 0,
                price=0,
                penis_main_color=(255, 230, 190),
                penis_glans_color=(255, 215, 160),
                penis_accent_color=(150, 80, 50),
                unlocked=True
            ),
            Skin(
                "golden_penis", "Golden Rod", "King of the castle",
                "penis", 10,
                price=0,
                penis_main_color=(255, 215, 0),
                penis_glans_color=(200, 165, 0),
                penis_accent_color=(180, 140, 0),
                has_glow=True,
                has_particles=True,
                particle_color=(255, 215, 0)
            ),
            Skin(
                "diamond_penis", "Diamond", "Hard as diamond",
                "penis", 30,
                price=0,
                penis_main_color=(100, 200, 255),
                penis_glans_color=(150, 220, 255),
                penis_accent_color=(50, 150, 255),
                has_glow=True,
                has_particles=True,
                particle_color=(100, 200, 255)
            ),
            Skin(
                "fire_penis", "Inferno", "Burning hot",
                "penis", 45,
                price=0,
                penis_main_color=(255, 100, 0),
                penis_glans_color=(255, 150, 50),
                penis_accent_color=(200, 50, 0),
                has_glow=True,
                has_particles=True,
                particle_color=(255, 50, 0)
            ),
            Skin(
                "shadow_penis", "Shadow", "Dark and mysterious",
                "penis", 70,
                price=0,
                penis_main_color=(80, 80, 100),
                penis_glans_color=(120, 120, 150),
                penis_accent_color=(50, 50, 70),
                has_glow=True,
                particle_color=(100, 100, 150)
            ),
            Skin(
                "rainbow_penis", "Rainbow", "Colorful monster",
                "penis", 110,
                price=0,
                penis_main_color=(255, 100, 200),
                penis_glans_color=(100, 200, 255),
                penis_accent_color=(100, 255, 100),
                has_glow=True,
                has_particles=True,
                particle_color=(255, 150, 100)
            ),
        ]
        
        for skin in penis_skins:
            self.skins[skin.id] = skin
    
    def get_available_skins(self, orgasm_count: int, skin_type: str = None) -> Dict[str, Skin]:
        """Получить доступные скины по требованиям разблокировки"""
        available = {}
        for skin_id, skin in self.skins.items():
            if skin_type and skin.skin_type != skin_type:
                continue
            
            # Скин разблокирован если оргазмов достаточно
            if orgasm_count >= skin.unlock_requirement:
                skin.unlocked = True
            
            available[skin_id] = skin
        
        return available
    
    def get_smiley_skins(self, orgasm_count: int) -> Dict[str, Skin]:
        """Получить скины для смайлика"""
        return {k: v for k, v in self.get_available_skins(orgasm_count).items() 
                if "smiley" in v.skin_type or v.skin_type == "both"}
    
    def get_girl_skins(self, orgasm_count: int) -> Dict[str, Skin]:
        """Получить скины для девушки"""
        return {k: v for k, v in self.get_available_skins(orgasm_count).items() 
                if v.id.startswith("default_girl") or v.id.endswith("_girl")}
    
    def get_penis_skins(self, orgasm_count: int) -> Dict[str, Skin]:
        """Получить скины для пениса"""
        return {k: v for k, v in self.get_available_skins(orgasm_count).items() 
                if "penis" in v.skin_type or v.skin_type == "both"}
    
    def set_smiley_skin(self, skin_id: str):
        """Установить скин для смайлика"""
        if skin_id in self.skins:
            self.current_smiley_skin = skin_id
            return True
        return False
    
    def set_girl_skin(self, skin_id: str):
        """Установить скин для девушки"""
        if skin_id in self.skins:
            self.current_girl_skin = skin_id
            return True
        return False
    
    def set_penis_skin(self, skin_id: str):
        """Установить скин для пениса"""
        if skin_id in self.skins:
            self.current_penis_skin = skin_id
            return True
        return False
    
    def get_current_skin(self, skin_type: str) -> Skin:
        """Получить текущий скин"""
        if skin_type == "smiley":
            return self.skins[self.current_smiley_skin]
        elif skin_type == "girl":
            return self.skins[self.current_girl_skin]
        elif skin_type == "penis":
            return self.skins[self.current_penis_skin]
        return None
    
    def to_dict(self) -> dict:
        """Сохранить состояние скинов"""
        return {
            "current_smiley_skin": self.current_smiley_skin,
            "current_girl_skin": self.current_girl_skin,
            "current_penis_skin": self.current_penis_skin,
            "unlocked": {skin_id: skin.unlocked for skin_id, skin in self.skins.items()}
        }
    
    def from_dict(self, data: dict):
        """Загрузить состояние скинов"""
        if "current_smiley_skin" in data:
            self.current_smiley_skin = data["current_smiley_skin"]
        if "current_girl_skin" in data:
            self.current_girl_skin = data["current_girl_skin"]
        if "current_penis_skin" in data:
            self.current_penis_skin = data["current_penis_skin"]
        if "unlocked" in data:
            for skin_id, unlocked in data["unlocked"].items():
                if skin_id in self.skins:
                    self.skins[skin_id].unlocked = unlocked