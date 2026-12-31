import discord
from discord.ext import commands
import json
import os
import traceback
from datetime import datetime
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

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

ordem = [
    "CR",
    "SUBCR",
    "DN",
    "CMT",
    "SCMT",
    "SUP-G",
    "SUP",
    "GEN",
    "OF",
    "GR",
    "PR",
    "AP"
]

def carregar_dados():
    if not os.path.exists("perfis.json"):
        return {}
    with open("perfis.json", "r") as f:
        return json.load(f)

def salvar_dados(d):
    with open("perfis.json", "w") as f:
        json.dump(d, f, indent=2)

def e_separador(nome):
    if "----" in nome:
        return True
    if nome == "@everyone":
        return True
    return False

def pegar_cargos(member):
    cargos = []
    for c in member.roles:
        if e_separador(c.name):
            continue
        cargos.append(c)
    return cargos

def pegar_cargo_principal(member):
    cargos = pegar_cargos(member)
    if len(cargos) == 0:
        return None
    melhor = None
    melhor_pos = 999
    for c in cargos:
        pos = 999
        for i in range(len(ordem)):
            if ordem[i] in c.name:
                pos = i
                break
        if pos < melhor_pos:
            melhor_pos = pos
            melhor = c
    if melhor is None:
        melhor = cargos[-1]
    return melhor

def garantir_perfil(uid):
    dados = carregar_dados()
    if str(uid) not in dados:
        dados[str(uid)] = {
            "medalhas": 0,
            "advertencias": 0,
            "patrulhamentos": 0,
            "treino_pvp_feito": 0,
            "treino_parkour_feito": 0,
            "treino_pvp_instrutor": 0,
            "treino_parkour_instrutor": 0,
            "subdivisoes": []
        }
        salvar_dados(dados)
    return dados

@bot.event
async def on_ready():
    print("ONLINE!")
    try:
        await bot.tree.sync()
        print("Sync OK")
    except Exception as e:
        print(e)

@bot.tree.command(
    name="perfil",
    description="Ver seu perfil"
)
async def perfil(
    interaction: discord.Interaction
):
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
        entrou = member.joined_at.strftime(
            "%d/%m/%Y %H:%M:%S"
        )
    else:
        entrou = "Nao encontrado"
    cargos = pegar_cargos(member)
    cargo_obj = pegar_cargo_principal(member)
    if cargo_obj is None:
        cargo_p = "Sem cargo"
        subc = "Nenhum"
    else:
        cargo_p = cargo_obj.mention
        resto = []
        for c in cargos:
            if c.id != cargo_obj.id:
                resto.append(c.mention)
        if len(resto) > 0:
            subc = ", ".join(resto)
        else:
            subc = "Nenhum"
    if len(subs) == 0:
        texto_sub = "Nenhuma"
    else:
        texto_sub = ", ".join(subs)
    embed = discord.Embed(
        title="Perfil de " + member.display_name
    )
    embed.description = str(member.mention)
    embed.color = discord.Color.red()
    embed.set_thumbnail(
        url=member.display_avatar.url
    )
    embed.add_field(
        name="Entrou em",
        value=entrou,
        inline=False
    )
    embed.add_field(
        name="Cargo",
        value=cargo_p,
        inline=True
    )
    embed.add_field(
        name="Subcargos",
        value=subc,
        inline=True
    )
    embed.add_field(
        name="Subdivisoes",
        value=str(len(subs)) + " - " + texto_sub,
        inline=False
    )
    embed.add_field(
        name="Medalhas",
        value=str(medalhas),
        inline=True
    )
    embed.add_field(
        name="Advertencias",
        value=str(adv),
        inline=True
    )
    embed.add_field(
        name="Patrulhamentos",
        value=str(patr),
        inline=True
    )
    embed.add_field(
        name="PvP Feito",
        value=str(pvp),
        inline=True
    )
    embed.add_field(
        name="Parkour Feito",
        value=str(park),
        inline=True
    )
    embed.add_field(
        name="PvP Instrutor",
        value=str(pvp_i),
        inline=True
    )
    embed.add_field(
        name="Parkour Instrutor",
        value=str(park_i),
        inline=True
    )
    embed.set_footer(text="BIMTH")
    await interaction.followup.send(embed=embed)

@bot.tree.command(
    name="patrulha",
    description="Enviar relatorio de patrulha"
)
@discord.app_commands.describe(
    inicio="Horario de inicio ex: 18:00",
    fim="Horario de encerramento ex: 19:30",
    tempo="Tempo total ex: 1h30min",
    rondas="Rondas e atividades realizadas",
    prisoes="Prisoes necessarias",
    motivo="Motivo da prisao",
    evidencias="Link das evidencias / prints"
)
async def patrulha(
    interaction: discord.Interaction,
    inicio: str,
    fim: str,
    tempo: str,
    rondas: str,
    prisoes: str = "N/A",
    motivo: str = "N/A",
    evidencias: str = "Sem evidencias"
):
    await interaction.response.defer()
    member = interaction.user
    cargo_obj = pegar_cargo_principal(member)
    if cargo_obj is None:
        cargo_txt = "Sem cargo"
    else:
        cargo_txt = cargo_obj.name
    data_hoje = datetime.now().strftime("%d/%m/%Y")
    dados = garantir_perfil(member.id)
    dados[str(member.id)]["patrulhamentos"] = dados[str(member.id)].get("patrulhamentos", 0) + 1
    salvar_dados(dados)
    total = dados[str(member.id)]["patrulhamentos"]
    numero = str(total).zfill(2)
    texto = ""
    texto += "<:emoji_1:1584678211713765609> "
    texto += "**RELATORIO DE PATRULHA Nº " + numero + "** "
    texto += "<:emoji_1:1584678211713765609>\n\n"
    texto += "╭・IDENTIFICAÇÃO\n\n"
    texto += "- Responsável: " + member.mention + "\n"
    texto += "- Cargo: " + cargo_txt + "\n\n"
    texto += "╰━━━━━━━━━━━━━━━━━━━━»\n\n"
    texto += "╭・INFORMAÇÕES DA PATRULHA\n\n"
    texto += "- Data: " + data_hoje + "\n"
    texto += "- Horário de início: " + inicio + "\n"
    texto += "- Horário de encerramento: " + fim + "\n"
    texto += "- Tempo total: " + tempo + "\n\n"
    texto += "╰━━━━━━━━━━━━━━━━━━━━»\n\n"
    texto += "╭・EXECUÇÃO\n\n"
    texto += " Rondas e atividades realizadas:\n"
    texto += rondas + "\n\n"
    texto += "- Prisões necessárias: " + prisoes + "\n"
    texto += "- Motivo da prisão: " + motivo + "\n\n"
    texto += "╰━━━━━━━━━━━━━━━━━━━━»\n\n"
    texto += "╭・REGISTRO DE PROVAS\n\n"
    texto += "- Evidências da patrulha: " + evidencias + "\n\n"
    texto += "╰━━━━━━━━━━━━━━━━━━━━»"
    await interaction.followup.send(texto)

keep_alive()
print("TENTANDO LIGAR...")
try:
    bot.run(os.environ.get("TOKEN"))
except Exception as e:
    print("ERRO FATAL:")
    print(e)
    traceback.print_exc()
