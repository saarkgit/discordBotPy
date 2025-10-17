import aiohttp
import asyncio
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)

class MinecraftServerAPI:
    """Client for interacting with the mcsrvstat.us API"""
    
    BASE_URL = "https://api.mcsrvstat.us/3"
    
    def __init__(self, timeout: int = 10):
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(timeout=self.timeout)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def get_server_status(self, address: str) -> Dict[str, Any]:
        """
        Get server status from mcsrvstat.us API
        
        Args:
            address: Server address (IP or domain)
            
        Returns:
            Dictionary containing server status information
            
        Raises:
            aiohttp.ClientError: If API request fails
            ValueError: If server address is invalid
        """
        if not address or not address.strip():
            raise ValueError("Server address cannot be empty")
        
        # Clean the address
        address = address.strip()
        
        # Remove protocol if present
        if address.startswith(('http://', 'https://')):
            address = address.split('://', 1)[1]
        
        # Remove port if it's the default Minecraft port
        if address.endswith(':25565'):
            address = address[:-6]
        
        url = f"{self.BASE_URL}/{address}"
        
        if not self.session:
            raise RuntimeError("API client not initialized. Use async context manager.")
        
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_server_data(data)
                else:
                    raise aiohttp.ClientError(f"API returned status {response.status}")
        
        except aiohttp.ClientError as e:
            logger.error(f"API request failed for {address}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error checking server {address}: {e}")
            raise aiohttp.ClientError(f"Failed to check server status: {e}")
    
    def _parse_server_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse and clean server data from API response
        
        Args:
            data: Raw API response data
            
        Returns:
            Cleaned server data dictionary
        """
        result = {
            'online': data.get('online', False),
            'ip': data.get('ip', 'Unknown'),
            'port': data.get('port', 25565),
            'version': 'Unknown',
            'motd': 'No MOTD available',
            'players': {
                'online': 0,
                'max': 0,
                'list': []
            },
            'software': 'Unknown',
            'map': 'Unknown'
        }
        
        # Parse version
        if 'version' in data:
            result['version'] = data['version']
        
        # Parse MOTD
        if 'motd' in data:
            motd = data['motd']
            if isinstance(motd, dict) and 'clean' in motd:
                result['motd'] = motd['clean']
            elif isinstance(motd, list) and motd:
                result['motd'] = motd[0]
            elif isinstance(motd, str):
                result['motd'] = motd
        
        # Parse players
        if 'players' in data:
            players = data['players']
            result['players']['online'] = players.get('online', 0)
            result['players']['max'] = players.get('max', 0)
            max_players = result['players']['max']
            
            # Parse player list
            if 'list' in players and players['list']:
                player_list = players['list']
                if isinstance(player_list, list):
                    # Convert player data to strings (handle both string and dict formats)
                    processed_players = []
                    for player in player_list[:20]:  # Limit to 20 players
                        # if isinstance(player, dict):
                            # If player is a dict, extract the name
                        player_name = player.get('name', str(player))
                        # else:
                        #     # If player is already a string
                        #     player_name = str(player)
                        processed_players.append(player_name)
                    result['players']['list'] = processed_players
        
        # Parse software
        if 'software' in data:
            result['software'] = data['software']
        
        # Parse map
        if 'map' in data:
            result['map'] = data['map']
        
        return result
    
    def format_server_embed_data(self, server_data: Dict[str, Any], address: str) -> Dict[str, Any]:
        """
        Format server data for Discord embed
        
        Args:
            server_data: Parsed server data
            address: Original server address
            
        Returns:
            Dictionary with formatted embed data
        """
        status = "🟢 Online" if server_data['online'] else "🔴 Offline"
        
        embed_data = {
            'title': f"Server Status: {address}",
            'color': 0x00ff00 if server_data['online'] else 0xff0000,
            'fields': [
                {
                    'name': 'Status',
                    'value': status,
                    'inline': True
                },
                {
                    'name': 'IP:Port',
                    'value': f"{server_data['ip']}:{server_data['port']}",
                    'inline': True
                }
            ]
        }
        
        if server_data['online']:
            embed_data['fields'].extend([
                {
                    'name': 'Version',
                    'value': server_data['version'],
                    'inline': True
                },
                {
                    'name': 'Software',
                    'value': server_data['software'],
                    'inline': True
                },
                {
                    'name': 'Map',
                    'value': server_data['map'],
                    'inline': True
                },
                {
                    'name': 'Players',
                    'value': f"{server_data['players']['online']}/{server_data['players']['max']}",
                    'inline': True
                }
            ])
            
            # Add MOTD
            if server_data['motd'] and server_data['motd'] != 'No MOTD available':
                embed_data['fields'].append({
                    'name': 'MOTD',
                    'value': server_data['motd'][:1024],  # Discord field limit
                    'inline': False
                })
            
            # Add player list if available
            if server_data['players']['list']:
                player_list = ', '.join(server_data['players']['list'])
                if len(player_list) > 1024:
                    player_list = player_list[:1021] + "..."
                
                embed_data['fields'].append({
                    'name': 'Online Players',
                    'value': player_list,
                    'inline': False
                })
        
        return embed_data