import discord
from discord import app_commands
from discord.ext import commands
import datetime
import asyncio
import random
import os
from dotenv import load_dotenv
from typing import Literal

# Load environment variables from .env file
load_dotenv()

# --- CONFIGURATION ---
TOKEN = os.getenv("DISCORD_TOKEN")
BOT_ID = 1503287770599391253
DEVELOPER = "Swanic"

# Role Names
STAFF_DEPUTY_ROLE = "Staff Deputy"
STAFF_ROLE = "----- [Staff] -----"
HOST_ROLE = "Host"
MEMBER_ROLE = "Member"
PC_CHECKED_ROLE = "PC Checked"

# Channel Names (Simple versions for easier finding)
RULES_CHANNEL = "rules"
SERVER_ANNOUNCEMENT_CHANNEL = "announcement"
STAFF_ANNOUNCEMENT_CHANNEL = "staff-anouncements"
MOD_GUIDE_CHANNEL = "moderation-guide"
BOOSTER_CHANNEL = "boosters"

# Forbidden words for Anti-Raid
FORBIDDEN_WORDS = ["nuke", "raid", "destroy", "grief"]

class MyBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(command_prefix="?", intents=intents)

    async def setup_hook(self):
        # Syncing globally takes time, but for a specific guild it's instant.
        # We will use ?sync command to handle this.
        print(f"Syncing commands for {self.user}...")

bot = MyBot()

# --- UTILS & CHECKS ---

async def notify_unauthorized(interaction: discord.Interaction, required_role: str):
    await interaction.response.send_message(f"⚠️ You need to be higher than **{required_role}** to execute this command.", ephemeral=True)
    # Notify Staff Deputy
    staff_role = discord.utils.get(interaction.guild.roles, name=STAFF_DEPUTY_ROLE)
    if staff_role:
        log_channel = interaction.channel
        await log_channel.send(f"{staff_role.mention} | Unauthorized command attempt by {interaction.user.mention} in {interaction.channel.mention}.")

async def get_latest_msg(guild, channel_name):
    try:
        # Try finding by name or ID
        channel = discord.utils.get(guild.text_channels, name=channel_name)
        if not channel:
            # Try to find a channel that contains the name (more flexible)
            channel = next((c for c in guild.text_channels if channel_name.replace(" ", "").lower() in c.name.replace(" ", "").lower()), None)
            
        if channel:
            async for message in channel.history(limit=1):
                return message.content
            return "⚠️ The channel is empty."
        return f"⚠️ Channel '{channel_name}' not found. Please check the name!"
    except Exception as e:
        return f"❌ Error fetching message: {e}"

# --- EVENTS ---

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    # Aura Flex Status
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="1k Online"))

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    # Anti-Nuke / Anti-Raid Logic
    content_lower = message.content.lower()
    if any(word in content_lower for word in FORBIDDEN_WORDS):
        if not any(r.name == STAFF_DEPUTY_ROLE for r in message.author.roles):
            await message.delete()
            # Notify Staff Deputy
            staff_role = discord.utils.get(message.guild.roles, name=STAFF_DEPUTY_ROLE)
            if staff_role:
                await message.channel.send(f"{staff_role.mention} | **Nuke/Raid keyword detected!** Author: {message.author.mention} | Content: `{message.content}`")
            return

    await bot.process_commands(message)

# --- SYNC COMMAND (Prefix based to register Slash Commands) ---

@bot.command()
@commands.has_permissions(administrator=True)
async def sync(ctx):
    try:
        synced = await bot.tree.sync()
        await ctx.send(f"✅ Synced {len(synced)} slash commands!")
    except Exception as e:
        await ctx.send(f"❌ Sync failed: {e}")

# --- SLASH COMMANDS ---

@bot.tree.command(name="rules", description="Shows the server rules")
async def rules(interaction: discord.Interaction):
    await interaction.response.defer()
    content = await get_latest_msg(interaction.guild, RULES_CHANNEL)
    await interaction.followup.send(f"**Server Rules:**\n\n{content}\n\n*Developed by Swanic*")

@bot.tree.command(name="popuprules", description="Shows the popup rules")
async def popup_rules(interaction: discord.Interaction):
    await interaction.response.send_message("**Popup Rules:**\n1. Be respectful\n2. No toxicity\n3. Follow host instructions.\n\n*Developed by Swanic*")

@bot.tree.command(name="serverannouncements", description="Latest server announcements")
async def server_announcements(interaction: discord.Interaction):
    content = await get_latest_msg(interaction.guild, SERVER_ANNOUNCEMENT_CHANNEL)
    await interaction.response.send_message(f"**Latest Server Announcement:**\n\n{content}")

@bot.tree.command(name="latestnews", description="Latest news from the server")
async def latest_news(interaction: discord.Interaction):
    content = await get_latest_msg(interaction.guild, SERVER_ANNOUNCEMENT_CHANNEL)
    await interaction.response.send_message(f"📰 **Latest News:**\n\n{content}")

@bot.tree.command(name="latestpromo", description="See who got the latest promotion")
async def latest_promo(interaction: discord.Interaction):
    content = await get_latest_msg(interaction.guild, SERVER_ANNOUNCEMENT_CHANNEL)
    if "promoted" in content.lower() or "promo" in content.lower():
        await interaction.response.send_message(f"✨ **Latest Promotion:**\n\n{content}")
    else:
        await interaction.response.send_message("No recent promotion news found.")

@bot.tree.command(name="winners", description="Show latest tournament winners")
@app_commands.describe(type="Choose draft or popup")
async def winners(interaction: discord.Interaction, type: Literal['draft', 'popup']):
    if type == 'draft':
        await interaction.response.send_message("🏆 **Latest Draft Winners:** Team Swanic")
    else:
        await interaction.response.send_message("🏆 **Latest Popup Winners:** Team SiegeCircuit")

@bot.tree.command(name="draft", description="Check if a draft is currently being hosted")
async def draft_check(interaction: discord.Interaction):
    is_hosting = False
    async for message in interaction.channel.history(limit=50):
        if "hosting a draft" in message.content.lower():
            await interaction.response.send_message(f"🏁 **Draft in progress!** Hosted by {message.author.mention}")
            is_hosting = True
            break
    if not is_hosting:
        await interaction.response.send_message("No one is hosting a tournament.")

@bot.tree.command(name="popup", description="Check if a popup is currently being hosted")
async def popup_check(interaction: discord.Interaction):
    is_hosting = False
    async for message in interaction.channel.history(limit=50):
        if "hosting a popup" in message.content.lower():
            await interaction.response.send_message(f"🏁 **Popup in progress!** Hosted by {message.author.mention}")
            is_hosting = True
            break
    if not is_hosting:
        await interaction.response.send_message("No one is hosting a tournament.")

@bot.tree.command(name="generatedraft", description="Generate random teams from a list of players (Host+ only)")
@app_commands.describe(players="List of players separated by commas", teams="Number of teams to create")
async def generate_draft_cmd(interaction: discord.Interaction, players: str, teams: int = 2):
    if not any(r.name in [HOST_ROLE, STAFF_DEPUTY_ROLE, STAFF_ROLE] for r in interaction.user.roles):
        await notify_unauthorized(interaction, "Host+")
        return

    player_list = [p.strip() for p in players.split(",") if p.strip()]
    
    if len(player_list) < teams:
        await interaction.response.send_message(f"⚠️ Not enough players! You need at least {teams} players for {teams} teams.", ephemeral=True)
        return

    random.shuffle(player_list)
    teams_list = [[] for _ in range(teams)]
    for i, player in enumerate(player_list):
        teams_list[i % teams].append(player)

    embed = discord.Embed(
        title="🏟️ SIEGE CIRCUIT DRAFT",
        description="The teams have been randomized!",
        color=0xf6c400,
        timestamp=datetime.datetime.utcnow()
    )
    
    for i, team in enumerate(teams_list):
        embed.add_field(
            name=f"▶ TEAM {i+1} ◀",
            value="\n".join([f"• {p}" for p in team]),
            inline=True
        )
    
    embed.set_footer(text="GLHF! | Developed by Swanic")
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="modguild", description="View the moderation guide (Host+ only)")
async def mod_guide(interaction: discord.Interaction):
    if not any(r.name in [HOST_ROLE, STAFF_DEPUTY_ROLE, STAFF_ROLE] for r in interaction.user.roles):
        await notify_unauthorized(interaction, "Host+")
        return
    content = await get_latest_msg(interaction.guild, MOD_GUIDE_CHANNEL)
    await interaction.response.send_message(f"**Moderation Guide:**\n\n{content}")

@bot.tree.command(name="staffannouncement", description="Latest staff announcements (Staff+ only)")
async def staff_announcement(interaction: discord.Interaction):
    if not any(r.name in [STAFF_ROLE, STAFF_DEPUTY_ROLE] for r in interaction.user.roles):
        await interaction.response.send_message(f"⚠️ You need to be **{STAFF_ROLE}** to execute this command.", ephemeral=True)
        return
    content = await get_latest_msg(interaction.guild, STAFF_ANNOUNCEMENT_CHANNEL)
    await interaction.response.send_message(f"**Latest Staff Announcement:**\n\n{content}")

@bot.tree.command(name="pcchecked", description="See who is PC checked")
async def pc_checked(interaction: discord.Interaction):
    role = discord.utils.get(interaction.guild.roles, name=PC_CHECKED_ROLE)
    if role:
        members = [m.display_name for m in role.members]
        await interaction.response.send_message(f"🖥️ **PC Checked Users:**\n" + "\n".join(members) if members else "No one has this role.")
    else:
        await interaction.response.send_message("PC Checked role not found.")

@bot.tree.command(name="booster", description="See everyone who boosted the server")
async def booster(interaction: discord.Interaction):
    channel = discord.utils.get(interaction.guild.text_channels, name=BOOSTER_CHANNEL)
    if channel:
        boosters = []
        async for message in channel.history(limit=50):
            if message.author not in boosters:
                boosters.append(message.author.display_name)
        await interaction.response.send_message(f"🚀 **Server Boosters:**\n" + "\n".join(boosters))
    else:
        await interaction.response.send_message("Booster channel not found.")

@bot.tree.command(name="playing", description="Check where you've been pinged to play")
async def playing_calls(interaction: discord.Interaction):
    mentions = []
    async for message in interaction.channel.history(limit=500):
        if interaction.user.mentioned_in(message) and ("playing" in message.content.lower() or "come" in message.content.lower()):
            mentions.append(f"✅ {message.author.display_name}: {message.content} ({message.jump_url})")
    
    if mentions:
        await interaction.response.send_message(f"🎮 **Playing Calls:**\n" + "\n".join(mentions[:5]))
    else:
        await interaction.response.send_message("No recent 'playing' calls found.")

@bot.tree.command(name="atme", description="See your mentions from the last 1 hour")
async def at_me(interaction: discord.Interaction):
    now = datetime.datetime.utcnow()
    one_hour_ago = now - datetime.timedelta(hours=1)
    mentions = []
    
    async for message in interaction.channel.history(limit=200, after=one_hour_ago):
        if interaction.user.mentioned_in(message):
            mentions.append(f"[{message.created_at.strftime('%H:%M')}] {message.author.display_name}: {message.jump_url}")
            
    if mentions:
        await interaction.response.send_message(f"🔔 **Your mentions in the last hour:**\n" + "\n".join(mentions))
    else:
        await interaction.response.send_message("No mentions in the last hour.")

@bot.tree.command(name="vc", description="Check who is in a specific VC")
@app_commands.describe(channel_name="Select a VC to check")
async def vc_check(interaction: discord.Interaction, channel_name: str):
    channel = discord.utils.get(interaction.guild.voice_channels, name=channel_name)
    
    if channel_name == "Draft Stage":
        # Simplified for slash commands: we will show both if it's draft stage
        caps = [m.display_name for m in channel.members if m.voice.self_deaf == False]
        aud = [m.display_name for m in channel.members]
        await interaction.response.send_message(f"🏟️ **Draft Stage Info:**\n**Captains ({len(caps)}):** {', '.join(caps)}\n**Audience ({len(aud)}):** {', '.join(aud)}")
    elif channel:
        members = [m.display_name for m in channel.members]
        await interaction.response.send_message(f"🔊 **Users in {channel_name} ({len(members)}):** " + ", ".join(members))
    else:
        await interaction.response.send_message("Channel not found. Make sure to use the exact name.", ephemeral=True)

@vc_check.autocomplete('channel_name')
async def vc_autocomplete(interaction: discord.Interaction, current: str):
    vcs = [
        "🟥┃Team 1 Call", "🟧┃Team 2 Call", "🟩┃Team 3 Call", 
        "🟦┃Team 4 Call", "🟪┃Team 5 Call", "SUB VC", "Draft Stage", "draft"
    ]
    return [
        app_commands.Choice(name=vc, value=vc)
        for vc in vcs if current.lower() in vc.lower()
    ]

if __name__ == "__main__":
    bot.run(TOKEN)
