import discord
from discord.ext import commands
from discord import app_commands
import os
import sys
import json
import time
import shutil
import unicodedata
from colorama import init

if os.name == 'nt':
    os.system('chcp 65001 > nul')
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
init(autoreset=True)

def visual_len(text):
    n = 0
    for ch in text:
        if unicodedata.east_asian_width(ch) in ('F', 'W'):
            n += 2
        else:
            n += 1
    return n

def get_width():
    try:
        return shutil.get_terminal_size().columns
    except:
        return 80

def blue_wave(text, offset=0):
    colors = [
        (0, 255, 255), (0, 230, 255), (0, 200, 255), (0, 170, 255),
        (0, 140, 255), (0, 110, 255), (0, 80, 255), (0, 60, 255),
        (0, 40, 255), (0, 20, 255), (0, 0, 255), (0, 0, 220), (0, 0, 190)
    ]
    out = ""
    for i, ch in enumerate(text):
        r, g, b = colors[(i + offset) % len(colors)]
        out += f"\x1b[38;2;{r};{g};{b}m{ch}\x1b[0m"
    return out

def gradient_text(text, c1, c2):
    n = len(text)
    if n == 0:
        return text
    den = max(1, n - 1)
    out = ""
    for i, ch in enumerate(text):
        r = c1[0] + (c2[0] - c1[0]) * i // den
        g = c1[1] + (c2[1] - c1[1]) * i // den
        b = c1[2] + (c2[2] - c1[2]) * i // den
        out += f"\x1b[38;2;{r};{g};{b}m{ch}"
    return out + "\x1b[0m"

def centered_colored(text, colored):
    w = get_width()
    left = (w - visual_len(text)) // 2
    print(" " * left + colored)

def banner_lines():
    return [
        "██╗  ██╗  ██╗   ██╗  ███╗   ██╗",
        "╚██╗██╔╝  ╚██╗ ██╔╝  ████╗  ██║",
        " ╚███╔╝    ╚████╔╝   ██╔██╗ ██║",
        " ██╔██╗     ╚██╔╝    ██║╚██╗██║",
        "██╔╝ ██╗      ██║     ██║ ╚████║",
        "╚═╝  ╚═╝      ╚═╝     ╚═╝  ╚═══╝",
    ]

def draw_banner(offset=0):
    for i, line in enumerate(banner_lines()):
        centered_colored(line, blue_wave(line, offset + i))

def loading_screen():
    width = get_width() - 20
    if width < 20:
        width = 30
    if width > 50:
        width = 50
    frames = width + 10
    for frame in range(frames):
        os.system('cls' if os.name == 'nt' else 'clear')
        draw_banner(frame)
        print("\n" * 2)
        filled = min(frame, width)
        bar = "█" * filled + "░" * (width - filled)
        centered_colored(bar, blue_wave(bar, frame))
        time.sleep(0.05)

def draw_menu(offset=0):
    box = 40
    inner = box - 2
    lines = [
        "┌" + "─" * inner + "┐",
        "│" + "1. set new token".center(inner) + "│",
        "│" + "2. load previous token".center(inner) + "│",
        "└" + "─" * inner + "┘",
    ]
    for i, line in enumerate(lines):
        centered_colored(line, blue_wave(line, offset + i))

def ask_input(prompt, color_func, **kwargs):
    w = get_width()
    left = (w - visual_len(prompt)) // 2
    print(" " * left + color_func(prompt, **kwargs), end="")
    return input()

def save_token(token):
    with open("token.json", "w") as file:
        json.dump({"token": token}, file)

def load_token():
    try:
        with open("token.json", "r") as file:
            data = json.load(file)
            return data.get("token")
    except FileNotFoundError:
        centered_colored("error: token.json not found.", gradient_text("error: token.json not found.", (255, 0, 0), (255, 150, 0)))
        return None
    except json.JSONDecodeError:
        centered_colored("error: invalid json format in token.json.", gradient_text("error: invalid json format in token.json.", (255, 0, 0), (255, 150, 0)))
        return None

def display_logo():
    os.system('cls' if os.name == 'nt' else 'clear')
    draw_banner()

def display_status(connected):
    if connected:
        centered_colored("status: connected", gradient_text("status: connected", (0, 255, 0), (0, 255, 255)))
    else:
        centered_colored("status: disconnected", gradient_text("status: disconnected", (255, 0, 0), (255, 200, 0)))

def token_management():
    loading_screen()
    os.system('cls' if os.name == 'nt' else 'clear')
    draw_banner()
    print("\n" * 3)
    draw_menu()
    print("\n" * 2)

    choice = ask_input("choose an option (1, 2): ", blue_wave, offset=8)

    if choice == "1":
        os.system('cls' if os.name == 'nt' else 'clear')
        draw_banner()
        print("\n" * 6)
        new_token = ask_input("enter the new token: ", blue_wave, offset=6)
        save_token(new_token)
        print()
        centered_colored("token successfully set!", blue_wave("token successfully set!", 3))
        time.sleep(1)
        return new_token
    elif choice == "2":
        os.system('cls' if os.name == 'nt' else 'clear')
        draw_banner()
        print("\n" * 6)
        token = load_token()
        if token:
            msg = f"previous token loaded: {token}"
            centered_colored(msg, blue_wave(msg, 3))
            time.sleep(1.5)
            return token
        else:
            centered_colored("no token found.", blue_wave("no token found.", 3))
            time.sleep(1.5)
            return None
    else:
        centered_colored("invalid choice. please try again.", blue_wave("invalid choice. please try again.", 3))
        time.sleep(1.2)
        return None

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.typing = False
intents.presences = False

bot = commands.Bot(command_prefix="!", intents=intents)

class SpamButton(discord.ui.View):
    def __init__(self, message):
        super().__init__()
        self.message = message

    @discord.ui.button(label="spam", style=discord.ButtonStyle.red)
    async def spam_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        for _ in range(5):
            await interaction.followup.send(self.message)

@bot.tree.command(name="spam", description="spams a message 5 times per interaction")
@app_commands.describe(message="the message you want to spam")
async def spam(interaction: discord.Interaction, message: str):
    view = SpamButton(message)
    embed = discord.Embed(
        title="spam setup",
        description=f"your spam message has been set.\n\n**message:** {message}",
        color=discord.Color.blurple()
    )
    embed.set_footer(text="press the spam button below to start!")
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

@bot.event
async def on_ready():
    display_logo()
    display_status(True)
    text = f"connected as {bot.user}"
    centered_colored(text, blue_wave(text, 5))

    try:
        await bot.tree.sync()
        text = "commands successfully synchronized."
        centered_colored(text, gradient_text(text, (0, 255, 0), (0, 255, 255)))
    except Exception as e:
        display_status(False)
        text = f"error during synchronization: {e}"
        centered_colored(text, gradient_text(text, (255, 0, 0), (255, 150, 0)))

if __name__ == "__main__":
    token = token_management()
    if token:
        try:
            bot.run(token)
        except discord.errors.LoginFailure:
            text = "can't connect to token. please check your token."
            centered_colored(text, gradient_text(text, (255, 0, 0), (255, 150, 0)))
            ask_input("press enter to go back to the menu...", gradient_text, c1=(255, 255, 0), c2=(255, 150, 0))
            token = token_management()
            if token:
                bot.run(token)
        except Exception as e:
            text = f"an unexpected error occurred: {e}"
            centered_colored(text, gradient_text(text, (255, 0, 0), (255, 150, 0)))
            ask_input("press enter to restart the menu", gradient_text, c1=(255, 255, 0), c2=(255, 150, 0))
            token = token_management()
            if token:
                bot.run(token)
    else:
        text = "unable to load or set a token please re run code and try again"
        centered_colored(text, gradient_text(text, (255, 0, 0), (255, 150, 0)))
