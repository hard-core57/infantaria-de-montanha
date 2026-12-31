import discord
from discord.ext import commands
import json
import os
import traceback
from flask import Flask
from threading import Thread

# --- MANTER ONLINE ---
app = Flask('')
@app.route('/')
def home():
    return "Infantaria de Montanha ONLINE!"

def run():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- CONFIG BOT ---
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# --- BANCO ---
ARQUIVO_DADOS = "perfis.json"

def carregar_dados():
    if not os.path.exists(ARQUIVO_DADOS):
        return {}
    with open(ARQUIVO_DADOS, "r") as f:
        return json.load(f)

# --- QUANDO LIGAR ---
@bot.event
async def on_ready():
    print(f"ONLINE! Logado como {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Sincronizado {len(synced)} comandos")
    except Exception as e:
        print(f"Erro sync: {e}")

# --- /PERFIL NORMAL ---
@bot.tree.command(name
