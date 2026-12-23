from datetime import datetime
from zoneinfo import ZoneInfo
import discord
from discord import app_commands
from discord.ext import commands
from sqlalchemy import select
from app.config import settings
from app.db import Session
from app.models import Shift
from app.services import create_shift, register_for_shift, record_attendance, write_audit

KYIV = ZoneInfo("Europe/Kyiv")
def can_manage(member, allowed_ids):
    if member.guild_permissions.administrator:
        return True
    return any(role.id in allowed_ids for role in getattr(member, "roles", []))

class Shifts(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="shift_create", description="Створити РП-зміну")
    async def shift_create(self, interaction: discord.Interaction, title: str, department: str,
                           starts_at: str, capacity: app_commands.Range[int, 1, 50]):
        if not can_manage(interaction.user, settings.shift_manager_role_ids | settings.management_role_ids):
            await interaction.response.send_message("Недостатньо прав для створення змін.", ephemeral=True)
            return
        try:
            start = datetime.strptime(starts_at, "%Y-%m-%d %H:%M").replace(tzinfo=KYIV)
        except ValueError:
            await interaction.response.send_message("Формат дати: РРРР-ММ-ДД ГГ:ХХ (київський час).", ephemeral=True)
            return
        if start <= datetime.now(KYIV):
            await interaction.response.send_message("Дата зміни має бути в майбутньому.", ephemeral=True)
            return
        shift_id = await create_shift(title, department, start, capacity, interaction.user.id)
        await write_audit(interaction.user.id, "shift_created", f"shift:{shift_id}", title)
        await interaction.response.send_message(f"Створено зміну №{shift_id}: {title} · {department}.", ephemeral=True)

    @app_commands.command(name="shift_join", description="Записатися на РП-зміну")
    async def shift_join(self, interaction: discord.Interaction, shift_id: int):
        result = await register_for_shift(shift_id, interaction.user.id)
        messages = {"ok":"Вас записано. Запис не є підтвердженням присутності.",
                    "already":"Ви вже записані на цю зміну.","full":"Вільних місць більше немає.",
                    "closed":"Зміну не знайдено або реєстрацію закрито."}
        if result == "ok":
            await write_audit(interaction.user.id, "shift_joined", f"shift:{shift_id}")
        await interaction.response.send_message(messages[result], ephemeral=True)

    @app_commands.command(name="shift_list", description="Переглянути відкриті РП-зміни")
    async def shift_list(self, interaction: discord.Interaction):
        async with Session() as session:
            rows = (await session.scalars(select(Shift).where(Shift.status == "open").order_by(Shift.starts_at).limit(10))).all()
        if not rows:
            await interaction.response.send_message("Наразі відкритих змін немає.", ephemeral=True)
            return
        embed = discord.Embed(title="Найближчі РП-зміни", color=discord.Color.blurple())
        for row in rows:
            start = row.starts_at
            if start.tzinfo is None:
                start = start.replace(tzinfo=KYIV)
            embed.add_field(name=f"№{row.id} · {row.title}",
                            value=f"{start.astimezone(KYIV):%d.%m.%Y %H:%M} · {row.department} · {row.capacity} місць\n/shift_join shift_id:{row.id}",
                            inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="shift_attendance", description="Підтвердити присутність і години")
    async def shift_attendance(self, interaction: discord.Interaction, shift_id: int,
                               employee: discord.Member, minutes: app_commands.Range[int, 1, 720]):
        if not can_manage(interaction.user, settings.shift_manager_role_ids | settings.management_role_ids):
            await interaction.response.send_message("Недостатньо прав для підтвердження зміни.", ephemeral=True)
            return
        ok = await record_attendance(shift_id, employee.id, minutes, interaction.user.id)
        if not ok:
            await interaction.response.send_message("Учасника не знайдено, він не має особової справи або години вже підтверджені.", ephemeral=True)
            return
        await write_audit(interaction.user.id, "attendance_confirmed", f"shift:{shift_id}", f"employee:{employee.id};minutes:{minutes}")
        await interaction.response.send_message(f"Підтверджено {employee.mention}: {minutes // 60} год {minutes % 60} хв.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Shifts(bot))
