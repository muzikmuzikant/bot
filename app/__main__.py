import asyncio
import logging
import discord
from discord.ext import commands
from app.config import settings
from app.db import initialize_database
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("kyiv-metro-rp")

class MetroBot(commands.Bot):
    async def setup_hook(self):
        await initialize_database()
        for extension in ("app.cogs.general", "app.cogs.recruitment", "app.cogs.shifts"):
            await self.load_extension(extension)
        if settings.guild_id:
            guild = discord.Object(id=settings.guild_id)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()

intents = discord.Intents.default()
intents.members = True
bot = MetroBot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    log.info("Бот увійшов як %s", bot.user)

async def main():
    if not settings.token:
        raise RuntimeError("Не задано DISCORD_TOKEN")
    async with bot:
        await bot.start(settings.token)

if __name__ == "__main__":
    asyncio.run(main())
