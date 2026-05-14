import discord
from discord.ext import commands
from discord import app_commands
import os
import json
from colorama import init, Fore, Style

init(autoreset=True)

def save_token(token):
    with open("token.json", "w") as file:
        json.dump({"token": token}, file)

def load_token():
    try:
        with open("token.json", "r") as file:
            data = json.load(file)
            return data.get("token")
    except FileNotFoundError:
        print(Fore.RED + "error: token.json not found.")
        return None
    except json.JSONDecodeError:
        print(Fore.RED + "error: invalid json format in token.json.")
        return None

def display_logo():
    logo = '''
██╗   ██╗  ██╗   ██╗  ███╗   ██╗
╚██╗ ██╔╝  ╚██╗ ██╔╝  ████╗  ██║
 ╚████╔╝    ╚████╔╝   ██╔██╗ ██║
 ██╔═██╗     ╚██╔╝    ██║╚██╗██║
 ██║  ██║      ██║     ██║ ╚████║
 ╚═╝  ╚═╝      ╚═╝     ╚═╝  ╚═══╝ thank you zqsoc
'''
    os.system('cls' if os.name == 'nt' else 'clear')  
    print(Fore.BLUE + logo)

def display_status(connected):
    if connected:
        print(Fore.GREEN + "status: connected")
    else:
        print(Fore.RED + "status: disconnected")

def token_management():
    os.system('cls' if os.name == 'nt' else 'clear')
    print(Fore.CYAN + "xyn spammer\n")
    print("1. set new token")
    print("2. load previous token")
    
    print()

    choice = input(Fore.YELLOW + "choose an option (1, 2): ")

    if choice == "1":
        new_token = input(Fore.GREEN + "enter the new token: ")
        save_token(new_token)
        print(Fore.GREEN + "token successfully set!")
        return new_token
    elif choice == "2":
        token = load_token()
        if token:
            print(Fore.GREEN + f"previous token loaded: {token}")
            return token
        else:
            print(Fore.RED + "no token found.")
            return None
    else:
        print(Fore.RED + "invalid choice. please try again.")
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
    print("connected as " + Fore.YELLOW + f"{bot.user}")

    try:
        await bot.tree.sync()  
        print(Fore.GREEN + "commands successfully synchronized.")
    except exception as e:
        display_status(False)
        print(Fore.RED + f"error during synchronization: {e}")

if __name__ == "__main__":
    token = token_management()
    if token:
        try:
            bot.run(token)
        except discord.errors.LoginFailure:
            print(Fore.RED + "can't connect to token. please check your token.")
            input(Fore.YELLOW + "press enter to go back to the menu...")
            token = token_management()  
            if token:
                bot.run(token)  
        except Exception as e:
            print(Fore.RED + f"an unexpected error occurred: {e}")
            input(Fore.YELLOW + "press enter to restart the menu")
            token = token_management()  
            if token:
                bot.run(token)  
    else:
        print(Fore.RED + "unable to load or set a token please re run code and try again")
