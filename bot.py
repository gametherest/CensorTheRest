import discord
from discord.ext import commands
import sqlite3
import os
from dotenv import load_dotenv

# Load your token from the .env file
load_dotenv()
TOKEN = os.getenv("DISCORD_BOT_TOKEN")

# Setup intents (required to read messages)
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Database Setup
def init_db():
    conn = sqlite3.connect('censor.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS banned_words (word TEXT PRIMARY KEY)''')
    conn.commit()
    conn.close()

init_db()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}')

@bot.command()
@commands.has_permissions(administrator=True)
async def censor_add(ctx, word: str):
    conn = sqlite3.connect('censor.db')
    c = conn.cursor()
    try:
        c.execute("INSERT INTO banned_words (word) VALUES (?)", (word.lower(),))
        conn.commit()
        await ctx.send(f"✅ '{word}' has been added to the censor list.")
    except sqlite3.IntegrityError:
        await ctx.send(f"❌ '{word}' is already in the list.")
    finally:
        conn.close()

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    conn = sqlite3.connect('censor.db')
    c = conn.cursor()
    words = message.content.lower().split()
    
    # Check if any word in the message is in our database
    for word in words:
        c.execute("SELECT 1 FROM banned_words WHERE word = ?", (word,))
        if c.fetchone():
            try:
                await message.delete()
                await message.channel.send(f"{message.author.mention}, that word is not allowed!")
            except discord.Forbidden:
                pass # Bot lacks permission to delete
            break
    conn.close()
    
    await bot.process_commands(message)

bot.run(TOKEN)
