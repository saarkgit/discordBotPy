import json
import os
from typing import Dict, Any

class Config:
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self._config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from JSON file"""
        if not os.path.exists(self.config_file):
            raise FileNotFoundError(f"Config file {self.config_file} not found!")
        
        with open(self.config_file, 'r') as f:
            return json.load(f)
    
    @property
    def bot_token(self) -> str:
        """Discord bot token"""
        token = self._config.get("bot_token")
        if not token or token == "YOUR_BOT_TOKEN_HERE":
            raise ValueError("Bot token not set in config.json!")
        return token
    
    @property
    def command_prefix(self) -> str:
        """Command prefix for text commands"""
        return self._config.get("command_prefix", "!")
    
    @property
    def api_timeout(self) -> int:
        """API request timeout in seconds"""
        return self._config.get("api_timeout", 10)
    
    @property
    def max_favorites_per_user(self) -> int:
        """Maximum number of favorite servers per user"""
        return self._config.get("max_favorites_per_user", 10)