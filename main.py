import asyncio
import os
import subprocess
import sys
from getpass import getpass

try:
    import discord
except ImportError:
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "discord.py>=2.0"]
    )
    import discord
from discord import app_commands

TOKEN = os.environ.get("DISCORD_TOKEN") or getpass("Bot token: ")
GUILD_ID = int(os.environ.get("TEST_GUILD_ID") or input("Test server ID: "))
CHANNEL_ID = int(os.environ.get("TEST_CHANNEL_ID") or input("Test channel ID: "))
MAX_MESSAGES = 30

guild = discord.Object(id=GUILD_ID)


class Tester(discord.Client):
    def __init__(self):
        super().__init__(
            intents=discord.Intents.default(),
            allowed_mentions=discord.AllowedMentions.none(),
        )
        self.tree = app_commands.CommandTree(self)
        self.task: asyncio.Task | None = None

    async def setup_hook(self):
        await self.tree.sync(guild=guild)


client = Tester()


async def flood(channel, count: int, delay: float):
    sent = 0
    try:
        for i in range(1, count + 1):
            await channel.send(f"[anti-raid test] {i}/{count}")
            sent = i
            await asyncio.sleep(delay)
    except discord.HTTPException as e:
        print(f"stopped by Discord: {e.status} {e.text}")
    finally:
        print(f"sent {sent}/{count}")


@client.tree.command(name="start", description="Run a spam test", guild=guild)
@app_commands.checks.has_permissions(administrator=True)
async def start(
    interaction: discord.Interaction,
    count: app_commands.Range[int, 1, MAX_MESSAGES] = 10,
    delay: app_commands.Range[float, 0.2, 5.0] = 0.5,
):
    if interaction.channel_id != CHANNEL_ID:
        await interaction.response.send_message("Wrong channel.", ephemeral=True)
        return
    if client.task and not client.task.done():
        await interaction.response.send_message("Already running.", ephemeral=True)
        return
    client.task = asyncio.create_task(flood(interaction.channel, count, delay))
    await interaction.response.send_message("Test started.", ephemeral=True)


@client.tree.command(name="stop", description="Stop the test", guild=guild)
@app_commands.checks.has_permissions(administrator=True)
async def stop(interaction: discord.Interaction):
    if client.task:
        client.task.cancel()
    await interaction.response.send_message("Stopped.", ephemeral=True)


client.run(TOKEN)
