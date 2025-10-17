import json
import os
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class FavoritesStorage:
    """Handles storage and retrieval of user favorite servers"""
    
    def __init__(self, storage_file: str = "favorites.json"):
        self.storage_file = storage_file
        self._ensure_storage_file()
    
    def _ensure_storage_file(self):
        """Create storage file if it doesn't exist"""
        if not os.path.exists(self.storage_file):
            with open(self.storage_file, 'w') as f:
                json.dump({}, f)
    
    def _load_data(self) -> Dict[str, Dict[str, str]]:
        """Load favorites data from file"""
        try:
            with open(self.storage_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError) as e:
            logger.warning(f"Failed to load favorites data: {e}. Creating new file.")
            return {}
    
    def _save_data(self, data: Dict[str, Dict[str, str]]):
        """Save favorites data to file"""
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save favorites data: {e}")
            raise
    
    def add_favorite(self, user_id: str, name: str, address: str, max_favorites: int = 10) -> bool:
        """
        Add a server to user's favorites
        
        Args:
            user_id: Discord user ID
            name: Favorite name for the server
            address: Server address
            max_favorites: Maximum number of favorites per user
            
        Returns:
            True if added successfully, False if limit reached or name exists
        """
        data = self._load_data()
        
        if user_id not in data:
            data[user_id] = {}
        
        # Check if name already exists
        if name in data[user_id]:
            return False
        
        # Check if user has reached max favorites
        if len(data[user_id]) >= max_favorites:
            return False
        
        data[user_id][name] = address
        self._save_data(data)
        return True
    
    def remove_favorite(self, user_id: str, name: str) -> bool:
        """
        Remove a server from user's favorites
        
        Args:
            user_id: Discord user ID
            name: Favorite name to remove
            
        Returns:
            True if removed successfully, False if not found
        """
        data = self._load_data()
        
        if user_id not in data or name not in data[user_id]:
            return False
        
        del data[user_id][name]
        
        # Remove user entry if no favorites left
        if not data[user_id]:
            del data[user_id]
        
        self._save_data(data)
        return True
    
    def get_favorites(self, user_id: str) -> Dict[str, str]:
        """
        Get all favorites for a user
        
        Args:
            user_id: Discord user ID
            
        Returns:
            Dictionary mapping favorite names to addresses
        """
        data = self._load_data()
        return data.get(user_id, {})
    
    def get_favorite(self, user_id: str, name: str) -> Optional[str]:
        """
        Get a specific favorite address by name
        
        Args:
            user_id: Discord user ID
            name: Favorite name
            
        Returns:
            Server address if found, None otherwise
        """
        favorites = self.get_favorites(user_id)
        return favorites.get(name)
    
    def list_favorites(self, user_id: str) -> List[str]:
        """
        Get list of favorite names for a user
        
        Args:
            user_id: Discord user ID
            
        Returns:
            List of favorite names
        """
        favorites = self.get_favorites(user_id)
        return list(favorites.keys())
    
    def clear_favorites(self, user_id: str) -> bool:
        """
        Clear all favorites for a user
        
        Args:
            user_id: Discord user ID
            
        Returns:
            True if cleared successfully
        """
        data = self._load_data()
        
        if user_id not in data:
            return False
        
        del data[user_id]
        self._save_data(data)
        return True
    
    def get_favorite_count(self, user_id: str) -> int:
        """
        Get number of favorites for a user
        
        Args:
            user_id: Discord user ID
            
        Returns:
            Number of favorites
        """
        favorites = self.get_favorites(user_id)
        return len(favorites)