# Discord Minecraft Server Status Bot

A Discord bot that checks Minecraft server status using the [mcsrvstat.us API](https://api.mcsrvstat.us/3/). The bot allows users to check server status, save favorite servers, and quickly check their saved servers.

## Features

- **Server Status Checking**: Check any Minecraft server's status, player count, version, and more
- **Favorite Servers**: Save frequently checked servers for quick access
- **Slash Commands**: Modern Discord slash command interface
- **Rich Embeds**: Beautiful status displays with server information
- **Error Handling**: Graceful handling of offline servers and API failures
- **Per-User Favorites**: Each user can have their own list of favorite servers

## Commands

- `/serverstatus <address>` - Check the status of any Minecraft server
- `/addfavorite <name> <address>` - Save a server as a favorite
- `/removefavorite <name>` - Remove a favorite server
- `/listfavorites` - Show all your saved servers
- `/favorite <name>` - Quick check a saved favorite server
- `/clearfavorites` - Clear all your favorite servers

## Setup

### Prerequisites

- Python 3.8 or higher
- A Discord bot token
- Discord server where you can invite the bot

### Installation

1. **Clone or download this repository**
   ```bash
   git clone <repository-url>
   cd discordBotPy
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the bot**
   - Open `config.json`
   - Replace `YOUR_BOT_TOKEN_HERE` with your actual Discord bot token
   - Adjust other settings if needed:
     ```json
     {
         "bot_token": "your_actual_bot_token_here",
         "command_prefix": "!",
         "api_timeout": 10,
         "max_favorites_per_user": 10
     }
     ```

4. **Create a Discord Application**
   - Go to [Discord Developer Portal](https://discord.com/developers/applications)
   - Click "New Application" and give it a name
   - Go to the "Bot" section
   - Click "Add Bot"
   - Copy the bot token and paste it in `config.json`
   - Enable "Message Content Intent" if you plan to use prefix commands

5. **Invite the bot to your server**
   - Go to the "OAuth2" > "URL Generator" section
   - Select "bot" and "applications.commands" scopes
   - Select necessary permissions (Send Messages, Use Slash Commands, Embed Links)
   - Use the generated URL to invite the bot

### Running the Bot

```bash
python bot.py
```

The bot will start up and sync its slash commands. You should see a message like:
```
Bot is ready! Logged in as YourBot#1234
Synced 6 slash commands
```

## Usage Examples

### Check Server Status
```
/serverstatus mc.hypixel.net
/serverstatus 127.0.0.1:25565
/serverstatus play.vanillahigh.com
```

### Manage Favorites
```
/addfavorite hypixel mc.hypixel.net
/addfavorite local 127.0.0.1:25565
/listfavorites
/favorite hypixel
/removefavorite local
```

## Configuration

### config.json Options

- `bot_token`: Your Discord bot token (required)
- `command_prefix`: Prefix for text commands (default: "!")
- `api_timeout`: API request timeout in seconds (default: 10)
- `max_favorites_per_user`: Maximum favorite servers per user (default: 10)

### Data Storage

- User favorites are stored in `favorites.json`
- Bot logs are saved to `bot.log`
- Configuration is in `config.json`

## API Information

This bot uses the [mcsrvstat.us API](https://api.mcsrvstat.us/3/) which provides:
- Server online/offline status
- Player count and list
- Server version and software
- MOTD (Message of the Day)
- Map information
- And more!

## Troubleshooting

### Common Issues

1. **Bot doesn't respond to slash commands**
   - Make sure the bot has the "applications.commands" scope
   - Check that slash commands are synced (look for "Synced X slash commands" in logs)
   - Try re-inviting the bot with proper permissions

2. **"Failed to check server status" errors**
   - The server might be offline or unreachable
   - Check if the server address is correct
   - Some servers block API requests

3. **Bot token errors**
   - Make sure your bot token is correct in `config.json`
   - Ensure the bot is properly created in Discord Developer Portal

4. **Permission errors**
   - Make sure the bot has "Send Messages" and "Embed Links" permissions
   - Check that the bot can see the channel where you're using commands

### Logs

Check `bot.log` for detailed error information. The bot logs all important events and errors.

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License.