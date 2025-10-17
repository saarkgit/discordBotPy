import discord
from discord import app_commands
from discord.ext import commands
import asyncio
import logging
from typing import Optional

from api_client import MinecraftServerAPI
from storage import FavoritesStorage
from config import Config

logger = logging.getLogger(__name__)

class ServerCommands(commands.Cog):
    """Cog containing all server-related slash commands"""
    
    def __init__(self, bot: commands.Bot, config: Config):
        self.bot = bot
        self.config = config
        self.favorites = FavoritesStorage()
    
    @app_commands.command(name="serverstatus", description="Check the status of a Minecraft server")
    @app_commands.describe(address="Server address (IP or domain)")
    async def server_status(self, interaction: discord.Interaction, address: str):
        """Check server status and display information"""
        await interaction.response.defer()
        
        try:
            async with MinecraftServerAPI(timeout=self.config.api_timeout) as api:
                server_data = await api.get_server_status(address)
                embed_data = api.format_server_embed_data(server_data, address)
                
                embed = discord.Embed(
                    title=embed_data['title'],
                    color=embed_data['color']
                )
                
                for field in embed_data['fields']:
                    embed.add_field(
                        name=field['name'],
                        value=field['value'],
                        inline=field.get('inline', True)
                    )
                
                await interaction.followup.send(embed=embed)
                
        except ValueError as e:
            await interaction.followup.send(f"❌ Invalid server address: {e}")
        except Exception as e:
            logger.error(f"Error checking server {address}: {e}")
            await interaction.followup.send(f"❌ Failed to check server status: {e}")
    
    @app_commands.command(name="addfavorite", description="Add a server to your favorites")
    @app_commands.describe(
        name="Name for this favorite server",
        address="Server address (IP or domain)"
    )
    async def add_favorite(self, interaction: discord.Interaction, name: str, address: str):
        """Add a server to user's favorites"""
        user_id = str(interaction.user.id)
        
        # Validate name
        if not name or len(name.strip()) == 0:
            await interaction.response.send_message("❌ Favorite name cannot be empty!")
            return
        
        name = name.strip()
        
        # Check if name already exists
        if self.favorites.get_favorite(user_id, name):
            await interaction.response.send_message(f"❌ You already have a favorite named '{name}'!")
            return
        
        # Check if user has reached max favorites
        if self.favorites.get_favorite_count(user_id) >= self.config.max_favorites_per_user:
            await interaction.response.send_message(
                f"❌ You've reached the maximum of {self.config.max_favorites_per_user} favorite servers!"
            )
            return
        
        # Try to add the favorite
        if self.favorites.add_favorite(user_id, name, address, self.config.max_favorites_per_user):
            await interaction.response.send_message(
                f"✅ Added '{name}' ({address}) to your favorites!"
            )
        else:
            await interaction.response.send_message("❌ Failed to add favorite. Please try again.")
    
    @app_commands.command(name="removefavorite", description="Remove a server from your favorites")
    @app_commands.describe(name="Name of the favorite to remove")
    async def remove_favorite(self, interaction: discord.Interaction, name: str):
        """Remove a server from user's favorites"""
        user_id = str(interaction.user.id)
        
        if self.favorites.remove_favorite(user_id, name):
            await interaction.response.send_message(f"✅ Removed '{name}' from your favorites!")
        else:
            await interaction.response.send_message(f"❌ No favorite named '{name}' found!")
    
    @app_commands.command(name="listfavorites", description="List all your favorite servers")
    async def list_favorites(self, interaction: discord.Interaction):
        """List all user's favorite servers"""
        user_id = str(interaction.user.id)
        favorites = self.favorites.get_favorites(user_id)
        
        if not favorites:
            await interaction.response.send_message("📝 You don't have any favorite servers yet!")
            return
        
        embed = discord.Embed(
            title="Your Favorite Servers",
            color=0x00ff00
        )
        
        for name, address in favorites.items():
            embed.add_field(
                name=name,
                value=address,
                inline=True
            )
        
        embed.set_footer(text=f"Total: {len(favorites)} servers")
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="favorite", description="Quick check a saved favorite server")
    @app_commands.describe(name="Name of your favorite server")
    async def check_favorite(self, interaction: discord.Interaction, name: str):
        """Quick check a saved favorite server"""
        user_id = str(interaction.user.id)
        address = self.favorites.get_favorite(user_id, name)
        
        if not address:
            await interaction.response.send_message(f"❌ No favorite named '{name}' found!")
            return
        
        # Defer the response since we need to make an API call
        await interaction.response.defer()
        
        try:
            async with MinecraftServerAPI(timeout=self.config.api_timeout) as api:
                server_data = await api.get_server_status(address)
                embed_data = api.format_server_embed_data(server_data, address)
                
                embed = discord.Embed(
                    title=f"Favorite: {name} ({address})",
                    color=embed_data['color']
                )
                
                for field in embed_data['fields']:
                    embed.add_field(
                        name=field['name'],
                        value=field['value'],
                        inline=field.get('inline', True)
                    )
                
                await interaction.followup.send(embed=embed)
                
        except Exception as e:
            logger.error(f"Error checking favorite {name} ({address}): {e}")
            await interaction.followup.send(f"❌ Failed to check favorite '{name}': {e}")
    
    @app_commands.command(name="clearfavorites", description="Clear all your favorite servers")
    async def clear_favorites(self, interaction: discord.Interaction):
        """Clear all user's favorite servers"""
        user_id = str(interaction.user.id)
        
        if self.favorites.clear_favorites(user_id):
            await interaction.response.send_message("✅ Cleared all your favorite servers!")
        else:
            await interaction.response.send_message("📝 You don't have any favorite servers to clear!")
    
    @server_status.error
    @add_favorite.error
    @remove_favorite.error
    @list_favorites.error
    @check_favorite.error
    @clear_favorites.error
    async def command_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        """Handle command errors"""
        logger.error(f"Command error: {error}")
        
        if not interaction.response.is_done():
            await interaction.response.send_message("❌ An error occurred while processing your command!")
        else:
            await interaction.followup.send("❌ An error occurred while processing your command!")