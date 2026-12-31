import discord
from discord.ext import commands
from discord import app_commands
import json
import os
from flask import Flask
from threading import Thread

# --- MANTER O BOT ONLINE NO RENDER ---
app = Flask('')
@app.route('/')
def home():
    return "Infantaria de Montanha ONLINE!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- CONFIG DO BOT ---
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# --- BANCO DO PERFIL ---
ARQUIVO_DADOS = "perfis.json"

def carregar_dados():
    if not os.path.exists(ARQUIVO_DADOS):
        return {}
    with open(ARQUIVO_DADOS, "r") as f:
        return json.load(f)

def salvar_dados(dados):
    with open(ARQUIVO_DADOS, "w") as f:
        json.dump(dados, f, indent=4)

# --- QUANDO LIGAR ---
@bot.event
async def on_ready():
    print(f"ONLINE! Logado como {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Sincronizado {len(synced)} comandos")
    except Exception as e:
        print(e)

# --- /PERFIL NORMAL ---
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
    subcargos = ", ".join(cargos[:-1]) if len(cargos) > 1 else "Nenhum"

    subdivisoes = p.get("subdivisoes", [])
    texto_sub = ", ".join(subdivisoes) if subdivisoes else "Nenhuma"

    embed = discord.Embed(
        title=f"Perfil de {member.display_name}",
        description=f"{member.mention}",
        color=discord.Color.red()
    )
    embed.set_thumbnail(url=member.display_avatar.url)
