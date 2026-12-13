import os
import discord
from discord import (
    CategoryChannel,
    ForumChannel,
    StageChannel,
    TextChannel,
    Thread,
    VoiceChannel, user,
)
from discord.abc import PrivateChannel
from discord.ext import commands
from dotenv import load_dotenv
from runbot import Bot

load_dotenv()

# Discord configuration
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix ="!", intents=intents)

global image_url

# --- BOT LOGIN ---
Sally = Bot()
@bot.event
async def on_ready():

    #Sync slash commands with discord
    await bot.tree.sync()
    print(f'We have logged in as {bot.user}')

    #confirms sally channel with get_channel
    channel: VoiceChannel | StageChannel | ForumChannel | TextChannel | CategoryChannel | Thread | PrivateChannel | None = bot.get_channel(Sally.channel)
    print(Sally.channel)
    if channel:
        print ("Found Channel")
    else:
        print("Could not find channel!!!")

    #creates chat thread with system prompt and messages channel when verified
    try:
        print("Initializing Sally's profile context...")
        sally_data = Sally.on_ready()
        Sally.print_attributes()

        # Guard against backend or model load errors safely
        if "error" in sally_data:
            print(f"❌ LM Studio Error: {sally_data['error']}")
            print(f"Verify if model '{Sally.model}' is loaded in the server UI.")
        else:
            print(sally_data)
            print("Sally initialized successfully!")
            await channel.send('WARNING Sally03 Online!!!')

    except Exception as e:  # noqa: BLE001
        print(f"Failed to prime the AI profile: {e}")


# --- BOT MESSAGE ---
@bot.event
async def on_message(message):

    #prevents bot from talking to its self and talking outside of sally channel
    image_url = None
    if message.author == bot.user:
        return
    if message.channel.id != Sally.channel:
        return

    #Begin Typing
    await message.channel.typing()
    #Prompts Sally with "User Says... Sally do a flip"
    discord_input = f"{message.author} Says... {message.content}"
    print(discord_input)
    if message.attachments:
        # Gets the URL of the first attached file
        image_url = message.attachments[0].url
        print(image_url)

    try:
        if image_url is None:
            content = Sally.on_message(discord_input)
        else:
            content = Sally.on_image(discord_input,image_url)

        # More error handling to output to print out to channel
        if "error" in content:
            print(f"❌ Native API Error payload: {content}")
            err_details = content["error"]
            err_msg = err_details.get("message", err_details) if isinstance(err_details, dict) else err_details
            await message.channel.send("*(Uh Oh Sally Shit the Bed!:*)")
            print(err_msg)
            return

        #gets the current message response field from the API, prints and sends to channel
        user_ai_output = content['output'][-1]['content']
        print(f"Sally: {user_ai_output}")
        await message.channel.send(user_ai_output)

    #Sends error message to channel if something breaks
    except Exception as e:
        print(f"Error communicating with backend: {e}")
        await message.channel.send("*(Uh Oh Sally Shit the Bed!: error parsing native output structure)*")


#--- BOT COMMANDS ---
@bot.tree.command(name="hello", description="Say hello")
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message(f"Hello {interaction.user.mention}!")

bot.run(token=os.getenv(key="DISCORD_TOKEN"))


