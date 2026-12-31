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
    return "ONLINE!"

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

def carregar_dados():
    if not os.path.exists("perfis.json"):
        return {}
    with open("perfis.json", "r") as f:
        return json.load(f)

@bot.event
async def on_ready():
    print(f"ONLINE! {bot.user}")
    try:
        s = await bot.tree.sync()
        print(f"Sync {len(s)}")
    except Exception as e:
        print(e)

@bot.tree.command(name="perfil", description="Ver seu perfil")
async def perfil(interaction: discord.Interaction):
    await interaction.response.defer()
    member = interaction.user
    dados = carregar_dados()
    p = dados.get(str(member.id), {})
    medalhas = p.get("medalhas", 0)
    adv = p.get("advertencias", 0)
    patr = p.get("patrulhamentos", 0)
    pvp = p.get("treino_pvp_feito", 0)
    park = p.get("treino_parkour_feito", 0)
    pvp_i = p.get("treino_pvp_instrutor", 0)
    park_i = p.get("treino_parkour_instrutor", 0)
    subs = p.get("subdivisoes", [])

    if member.joined_at:
        entrou = member.joined_at.strftime("%d/%m/%Y %H:%M:%S")
    else:
        entrou = "Nao encontrado"

    cargos = []
    for c in member.roles:
        if c.name != "@everyone":
            cargos.append(c.mention)

    if len(cargos) == 0:
        cargo_p = "Sem cargo"
        subc = "Nenhum"
    else:
        cargo_p = cargos[-1]
        if len(cargos) > 1:
            subc = ", ".join(cargos[:-1])
        else:
            subc = "Nenhum"

    if len(subs) == 0:
        texto_sub = "Nenhuma"
    else:
        texto_sub = ", ".join(subs)

    embed = discord.Embed(title="Perfil de " + member.display_name)
    embed.description = str(member.mention)
    embed.color = discord.Color.red()
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="Entrou em
