import discord
from discord import app_commands
from discord.ext import commands
from app.services import find_employee

class General(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="menu", description="Відкрити головне меню Kyiv Metro RP")
    async def menu(self, interaction: discord.Interaction):
        embed = discord.Embed(title="🚇 KYIV METRO RP", description="Єдина система управління персоналом метрополітену.", color=discord.Color.blurple())
        embed.add_field(name="Особова справа", value="/profile", inline=True)
        embed.add_field(name="Працевлаштування", value="/apply", inline=True)
        embed.add_field(name="РП-зміни", value="/shift_list", inline=True)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="profile", description="Переглянути власну особову справу")
    async def profile(self, interaction: discord.Interaction):
        employee = await find_employee(interaction.user.id)
        if not employee:
            await interaction.response.send_message("Особову справу не знайдено. Подайте заявку через /apply.", ephemeral=True)
            return
        embed = discord.Embed(title=f"Особова справа KM-{employee.id:04d}", color=discord.Color.blurple())
        embed.add_field(name="Персонаж", value=employee.character_name, inline=True)
        embed.add_field(name="Roblox", value=employee.roblox_username, inline=True)
        embed.add_field(name="Підрозділ", value=employee.department, inline=True)
        embed.add_field(name="Посада", value=employee.position, inline=True)
        embed.add_field(name="Статус", value=employee.status, inline=True)
        embed.add_field(name="Відпрацьовано", value=f"{employee.total_minutes // 60} год {employee.total_minutes % 60} хв", inline=True)
        await interaction.response.send_message(embed=embed, ephemeral=True)

async def setup(bot):
    await bot.add_cog(General(bot))
