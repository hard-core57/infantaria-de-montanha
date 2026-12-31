import discord
from discord.ext import commands
import json
import os
import traceback
from flask import Flask
from threading import Thread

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

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

ARQUIVO_DADOS = "perfis.json"

def carregar_dados():
    if not os.path.exists(ARQUIVO_DADOS):
        return {}
    with open(ARQUIVO_DADOS, "r") as f:
        return json.load(f)

@bot.event
async def on_ready():
    print(f"ONLINE! Logado como {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Sincronizado {len(synced)} comandos")
    except Exception as e:
        print(f"Erro sync: {e}")

@bot.tree.command(name="perfil", description="Ver seu perfil no BIMTH")
async def perfil(interaction: discord.Interaction):
    await interaction.response.defer()
    member = interaction.user
    dados = carregar_dados()
    p = dados.get(str(member.id), {
        "medalhas": 0,
        "advertencias": 0,
        "patrulhamentos": 0,
        "treino_pvp_feito": 0,
        "treino_parkour_feito": 0,
        "treino_pvp_instrutor": 0,
        "treino_parkour_instrutor": 0,
        "subdivisoes": []
    })
    entrou = member.joined_at.strftime("%d/%m/%Y às %H:%M:%S") if member.joined_at else "Não encontrado"
    cargos = [c.mention for c in member.roles if c.name != "@everyone"]
    cargo_principal = cargos[-1] if cargos else "Sem cargo"
    subcargos = ", ".join(cargos[:-1]) if len(cargos) > 
