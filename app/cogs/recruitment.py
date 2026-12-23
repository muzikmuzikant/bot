import discord
from discord import app_commands
from discord.ext import commands
from sqlalchemy import select
from app.config import settings
from app.db import Session
from app.models import Application, Employee
from app.services import write_audit

class ReviewView(discord.ui.View):
    def __init__(self, application_id: int):
        super().__init__(timeout=None)
        self.application_id = application_id

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        is_admin = interaction.user.guild_permissions.administrator
        has_hr_role = any(role.id in (settings.hr_role_ids or set()) for role in getattr(interaction.user, "roles", []))
        if not (is_admin or has_hr_role):
            await interaction.response.send_message("Ця дія доступна лише адміністраторам або кадровому відділу.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Прийняти", style=discord.ButtonStyle.success)
    async def approve(self, interaction: discord.Interaction, button: discord.ui.Button):
        async with Session() as session:
            application = await session.get(Application, self.application_id)
            if not application or application.status != "pending":
                await interaction.response.send_message("Заявку вже розглянуто.", ephemeral=True)
                return
            application.status = "approved"
            application.reviewed_by = interaction.user.id
            employee = await session.scalar(select(Employee).where(Employee.discord_id == application.discord_id))
            if not employee:
                session.add(Employee(discord_id=application.discord_id, roblox_username=application.roblox_username,
                                     character_name=application.character_name, department=application.department,
                                     position="Стажист"))
            candidate_id, app_id = application.discord_id, application.id
            await session.commit()
        member = interaction.guild.get_member(candidate_id) if interaction.guild else None
        if member and settings.employee_role_id:
            role = interaction.guild.get_role(settings.employee_role_id)
            if role:
                await member.add_roles(role, reason=f"Заявка Kyiv Metro RP №{app_id}")
        await write_audit(interaction.user.id, "application_approved", f"application:{app_id}", f"candidate:{candidate_id}")
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(view=self)
        if member:
            try:
                await member.send("Вашу заявку Kyiv Metro RP схвалено. Вас прийнято як стажиста.")
            except discord.Forbidden:
                pass

    @discord.ui.button(label="Відхилити", style=discord.ButtonStyle.danger)
    async def reject(self, interaction: discord.Interaction, button: discord.ui.Button):
        async with Session() as session:
            application = await session.get(Application, self.application_id)
            if not application or application.status != "pending":
                await interaction.response.send_message("Заявку вже розглянуто.", ephemeral=True)
                return
            application.status = "rejected"
            application.reviewed_by = interaction.user.id
            candidate_id, app_id = application.discord_id, application.id
            await session.commit()
        await write_audit(interaction.user.id, "application_rejected", f"application:{app_id}", f"candidate:{candidate_id}")
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(view=self)
        try:
            user = await interaction.client.fetch_user(candidate_id)
            await user.send("Вашу заявку Kyiv Metro RP відхилено. Дякуємо за інтерес до проєкту.")
        except (discord.Forbidden, discord.NotFound):
            pass

class ApplicationModal(discord.ui.Modal, title="Заявка на роботу"):
    roblox = discord.ui.TextInput(label="Roblox username", max_length=64)
    character = discord.ui.TextInput(label="Ім'я персонажа", max_length=100)
    department = discord.ui.TextInput(label="Бажаний підрозділ", max_length=80)
    motivation = discord.ui.TextInput(label="Мотивація", style=discord.TextStyle.paragraph, max_length=1000)

    async def on_submit(self, interaction: discord.Interaction):
        if not settings.application_channel_id:
            await interaction.response.send_message("Канал кадрового відділу ще не налаштований.", ephemeral=True)
            return
        async with Session() as session:
            pending = await session.scalar(select(Application).where(Application.discord_id == interaction.user.id, Application.status == "pending"))
            employee = await session.scalar(select(Employee).where(Employee.discord_id == interaction.user.id))
            if pending or employee:
                await interaction.response.send_message("У вас уже є активна заявка або особова справа.", ephemeral=True)
                return
            row = Application(discord_id=interaction.user.id, roblox_username=str(self.roblox).strip(),
                              character_name=str(self.character).strip(), department=str(self.department).strip(),
                              motivation=str(self.motivation).strip())
            session.add(row)
            await session.commit()
            await session.refresh(row)
            app_id = row.id
        channel = interaction.client.get_channel(settings.application_channel_id)
        if channel is None:
            try:
                channel = await interaction.client.fetch_channel(settings.application_channel_id)
            except discord.NotFound:
                await interaction.response.send_message("Канал заявок не знайдено. Зверніться до адміністрації.", ephemeral=True)
                return
        embed = discord.Embed(title=f"Заявка на роботу №{app_id}", color=discord.Color.orange())
        embed.add_field(name="Кандидат", value=f"{interaction.user.mention} · {interaction.user.id}", inline=False)
        embed.add_field(name="Roblox", value=str(self.roblox), inline=True)
        embed.add_field(name="Персонаж", value=str(self.character), inline=True)
        embed.add_field(name="Підрозділ", value=str(self.department), inline=False)
        embed.add_field(name="Мотивація", value=str(self.motivation), inline=False)
        await channel.send(embed=embed, view=ReviewView(app_id))
        await interaction.response.send_message("Заявку передано на розгляд адміністрації. Рішення надійде у приватні повідомлення.", ephemeral=True)

class Recruitment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="apply", description="Подати заявку на роботу в Kyiv Metro RP")
    async def apply(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ApplicationModal())

async def setup(bot):
    await bot.add_cog(Recruitment(bot))
