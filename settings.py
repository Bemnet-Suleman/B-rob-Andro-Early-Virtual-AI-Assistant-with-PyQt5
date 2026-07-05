import sys
from PyQt5.QtCore import QSettings, Qt

class AppSettings:
    """
    Wrapper around QSettings for theme, voice and volume persistence.
    """
    def __init__(self):
        # Organization and application names appear in registry (Windows) or .plist (macOS)
        self.qsettings = QSettings("Bemnet", "B-rob")
        
    def set_theme(self, theme: str):
        self.qsettings.setValue("theme", theme)
        
    def get_theme(self) -> str:
        return self.qsettings.value("theme", "default")
    
    def set_voice(self, voice_id: str):
        self.qsettings.setValue("voice", voice_id)
        
    def get_voice(self) -> str:
        return self.qsettings.value("voice", "")
    
    def set_volume(self, volume: int):
        self.qsettings.setValue("volume", volume)
        
    def get_volume(self) -> int:
        return int(self.qsettings.value("volume", 50))
