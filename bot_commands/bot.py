import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
from src.db.mongo import connect, close, users

# Load environment variables
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

# Set up intents - removing privileged intents to avoid authentication errors
intents = discord.Intents.none()
intents.guilds = True
intents.guild_messages = True
intents.guild_reactions = True
intents.emojis_and_stickers = True
intents.presences = True

# scopes for activities

# intents.message_content = True  # Commented out to avoid privileged intent error
# NOTE: Without message_content intent, traditional text commands like !ping won't work.
# Only slash commands like /ping will function properly.

# Initialize bot
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    
    # Connect to MongoDB
    try:
        connect()
        print("MongoDB connected successfully")
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
    
    print('------')
    
    # Sync slash commands
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

@bot.command()
async def ping(ctx):
    """Responds with Pong!"""
    await ctx.send('Pong!')

#Format in which to formulate your message :
# [Name] [restrictions]
# It's just so I can take into account each player's restriction to avoid any event that would feel unfair.
# For example if you don't have a mic, or if you refuse to show your face etc, or if you think your work/study hours might hinder your capacity to play
@bot.command()
async def inscription(ctx, *, name: str = None, restrictions: str = None):
    """Inscription to Kings Game, please, set name for rename and restrictions !"""
    if not name:
        # await ctx.send("Please provide a name for the inscription.")
        # return
        name = ctx.author.name
    
    try:
        # Check if user already exists
        existing_user = users.find_one({"discordId": str(ctx.author.id)})
        
        if existing_user:
            # Update existing user - remove $set as it's added by Users.update_one
            users.update_one(
                {"discordId": str(ctx.author.id)},
                {"name": name, "restrictions": restrictions or ""}
            )
            await ctx.send(f"Your inscription has been updated! Name: {name}" + 
                          (f", Restrictions: {restrictions}" if restrictions else ", no restrictions provided."))
        else:
            # Create new user
            new_user = {
                "name": name,
                "discordId": str(ctx.author.id),
                "restrictions": restrictions or ""
            }
            users.insert_one(new_user)
            await ctx.send(f"Inscription successful! Name: {name}" + 
                          (f", Restrictions: {restrictions}" if restrictions else ", no restrictions provided."))
            
    except Exception as e:
        await ctx.send(f"There was an error processing your inscription. Please try again later.")
        print(f"Error during inscription: {e}")

@bot.command()
async def hello(ctx):
    """Greets the user"""
    try:
        print(ctx.author)
        await ctx.send(f'Hello {ctx.author.mention}!')
    except Exception as e:
        await ctx.send("There was an error processing your request.")
        print(f"Error in hello command: {e}")

# Slash commands
@bot.tree.command(name="ping", description="Responds with Pong!")
async def slash_ping(interaction: discord.Interaction):
    await interaction.response.send_message("Pong!")
    
@bot.tree.command(name="hello", description="Greets the user")
async def slash_hello(interaction: discord.Interaction):
    try:
        print(interaction.user)
        await interaction.response.send_message(f"Hello {interaction.user.mention}!")
    except Exception as e:
        await interaction.response.send_message("There was an error processing your request.", ephemeral=True)
        print(f"Error in slash hello command: {e}")

@bot.tree.command(name="inscription", description="Inscription to Kings Game")
@app_commands.describe(name="Your name for the game", restrictions="Any restrictions you have")
async def slash_inscription(interaction: discord.Interaction, name: str, restrictions: str = None):
    try:
        # Check if user already exists
        existing_user = users.find_one({"discordId": str(interaction.user.id)})

        if existing_user:
            # Update existing user - remove $set as it's added by Users.update_one
            users.update_one(
                {"discordId": str(interaction.user.id)},
                {"name": name, "restrictions": restrictions or ""}
            )
            await interaction.response.send_message(
                f"Your inscription has been updated! Name: {name}" +
                (f", Restrictions: {restrictions}" if restrictions else ", no restrictions provided."),
                ephemeral=False
            )
        else:
            # Create new user
            new_user = {
                "name": name,
                "discordId": str(interaction.user.id),
                "restrictions": restrictions or ""
            }
            users.insert_one(new_user)
            await interaction.response.send_message(
                f"Inscription successful! Name: {name}" +
                (f", Restrictions: {restrictions}" if restrictions else ", no restrictions provided."),
                ephemeral=False
            )
    except Exception as e:
        await interaction.response.send_message(
            "There was an error processing your inscription. Please try again later.",
            ephemeral=True
        )
        print(f"Error during slash inscription: {e}")


@bot.tree.command(name="members", description="List all members who have registered for the game")
async def slash_members(interaction: discord.Interaction):
    try:
        members = users.find({})
        if not members:
            await interaction.response.send_message("No members have registered yet.", ephemeral=False)
            return
        
        member_list = []
        for member in members:
            member_info = f"**{member['name']}** (ID: {member['discordId']})"
            if member.get('restrictions'):
                member_info += f" - Restrictions: {member['restrictions']}"
            member_list.append(member_info)

        await interaction.response.send_message("\n".join(member_list), ephemeral=False)
    except Exception as e:
        await interaction.response.send_message("There was an error retrieving the members list.", ephemeral=True)
        print(f"Error in slash members command: {e}")

# Make sure to close MongoDB connection when shutting down
def cleanup():
    try:
        close()
        print("MongoDB connection closed")
    except:
        pass

# Register cleanup on bot shutdown
import atexit
atexit.register(cleanup)

# Run the bot
if __name__ == '__main__':
    bot.run(TOKEN)
