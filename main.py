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
    p = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=p)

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

ordem = ["CR", "SUBCR", "DN"]
ordem += ["CMT", "SCMT"]
ordem += ["SUP-G", "SUP"]
ordem += ["GEN", "OF", "GR"]
ordem += ["PR", "AP"]

def carregar():
    if not os.path.exists("perfis.json"):
        return {}
    with open("perfis.json", "r") as f:
        return json.load(f)

def salvar(d):
    with open("perfis.json", "w") as f:
        json.dump(d, f, indent=2)

def e_sep(n):
    if "----" in n:
        return True
    if n == "@everyone":
        return True
    return False

def pegar_cargos(m):
    lista = []
    for c in m.roles:
        if e_sep(c.name):
            continue
        lista.append(c)
    return lista

def pegar_principal(m):
    lista = pegar_cargos(m)
    if len(lista) == 0:
        return None
    melhor = None
    mp = 999
    for c in lista:
        pos = 999
        for i in range(len(ordem)):
            if ordem[i] in c.name:
                pos = i
                break
        if pos < mp:
            mp = pos
            melhor = c
    if melhor is None:
        melhor = lista[-1]
    return melhor

def garantir(uid):
    d = carregar()
    k = str(uid)
    if k not in d:
        d[k] = {}
        d[k]["medalhas"] = 0
        d[k]["advertencias"] = 0
        d[k]["patrulhamentos"] = 0
        d[k]["pvp"] = 0
        d[k]["park"] = 0
        d[k]["pvp_i"] = 0
        d[k]["park_i"] = 0
        d[k]["subs"] = []
        salvar(d)
    return d

def montar(m):
    d = carregar()
    p = d.get(str(m.id), {})
    med = p.get("medalhas", 0)
    adv = p.get("advertencias", 0)
    pat = p.get("patrulhamentos", 0)
    pvp = p.get("pvp", 0)
    park = p.get("park", 0)
    pvpi = p.get("pvp_i", 0)
    parki = p.get("park_i", 0)
    subs = p.get("subs", [])
    if m.joined_at:
        ent = m.joined_at.strftime(
            "%d/%m/%Y %H:%M:%S"
        )
    else:
        ent = "Nao achado"
    lista = pegar_cargos(m)
    princ = pegar_principal(m)
    if princ is None:
        cargo_p = "Sem cargo"
        subc = "Nenhum"
    else:
        cargo_p = princ.mention
        resto = []
        for c in lista:
            if c.id != princ.id:
                resto.append(c.mention)
        if len(resto) > 0:
            subc = ", ".join(resto)
        else:
            subc = "Nenhum"
    if len(subs) == 0:
        txt_sub = "Nenhuma"
    else:
        txt_sub = ", ".join(subs)
    e = discord.Embed()
    e.title = "Perfil de " + m.display_name
    e.description = str(m.mention)
    e.color = discord.Color.red()
    e.set_thumbnail(url=m.display_avatar.url)
    e.add_field(
        name="Entrou em",
        value=ent,
        inline=False
    )
    e.add_field(
        name="Cargo",
        value=cargo_p,
        inline=True
    )
    e.add_field(
        name="Subcargos",
        value=subc,
        inline=True
    )
    e.add_field(
        name="Subdivisoes",
        value=str(len(subs)),
        inline=False
    )
    e.add_field(
        name="Medalhas",
        value=str(med),
        inline=True
    )
    e.add_field(
        name="Advertencias",
        value=str(adv),
        inline=True
    )
    e.add_field(
        name="Patrulhamentos",
        value=str(pat),
        inline=True
    )
    e.add_field(
        name="PvP Feito",
        value=str(pvp),
        inline=True
    )
    e.add_field(
        name="Parkour Feito",
        value=str(park),
        inline=True
    )
    e.add_field(
        name="PvP Instrutor",
        value=str(pvpi),
        inline=True
    )
    e.add_field(
        name="Parkour Instrutor",
        value=str(parki),
        inline=True
    )
    e.set_footer(text="BIMTH")
    return e

class V(discord.ui.View):
    def __init__(self, m):
        super().__init__(timeout=None)
        self.m = m
    @discord.ui.button(
        label="Atualizar",
        style=discord.ButtonStyle.success
    )
    async def att(self, i2, b):
        if i2.user.id != self.m.id:
            await i2.response.send_message(
                "Nao e seu!",
                ephemeral=True
            )
            return
        novo = montar(self.m)
        await i2.response.edit_message(
            embed=novo,
            view=self
        )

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
    description="Ver perfil"
)
async def perfil(interaction):
    await interaction.response.defer()
    m = interaction.user
    garantir(m.id)
    e = montar(m)
    await interaction.followup.send(
        embed=e,
        view=V(m)
    )

@bot.tree.command(
    name="patrulha",
    description="Relatorio"
)
@discord.app_commands.describe(
    inicio="Inicio ex 18:00",
    fim="Fim ex 19:30",
    tempo="Tempo total",
    rondas="Rondas",
    prisoes="Prisoes",
    motivo="Motivo",
    ev1="Foto 1",
    ev2="Foto 2",
    ev3="Foto 3",
    ev4="Foto 4",
    ev5="Foto 5",
    ev6="Foto 6",
    ev7="Foto 7 extra",
    ev8="Foto 8 extra",
    ev9="Foto 9 extra",
    ev10="Foto 10 extra"
)
async def patrulha(
    interaction,
    inicio: str,
    fim: str,
    tempo: str,
    rondas: str,
    prisoes: str,
    motivo: str,
    ev1: discord.Attachment,
    ev2: discord.Attachment,
    ev3: discord.Attachment,
    ev4: discord.Attachment,
    ev5: discord.Attachment,
    ev6: discord.Attachment,
    ev7: discord.Attachment = None,
    ev8: discord.Attachment = None,
    ev9: discord.Attachment = None,
    ev10: discord.Attachment = None
):
    await interaction.response.defer()
    m = interaction.user
    try:
        h1 = inicio.split(":")
        h2 = fim.split(":")
        min1 = int(h1[0]) * 60
        min1 += int(h1[1])
        min2 = int(h2[0]) * 60
        min2 += int(h2[1])
        dif = min2 - min1
        if dif < 0:
            dif += 1440
    except:
        await interaction.followup.send(
            "Use horario assim: 18:00",
            ephemeral=True
        )
        return
    if dif < 50:
        txt = "Patrulha tem que ter "
        txt += "no minimo 50 minutos!\n"
        txt += "Sua patrulha deu "
        txt += str(dif) + " minutos."
        await interaction.followup.send(
            txt,
            ephemeral=True
        )
        return
    princ = pegar_principal(m)
    if princ is None:
        cargo_txt = "Sem cargo"
    else:
        cargo_txt = princ.name
    hoje = datetime.now().strftime("%d/%m/%Y")
    d = garantir(m.id)
    k = str(m.id)
    d[k]["patrulhamentos"] = d[k].get(
        "patrulhamentos", 0
    ) + 1
    salvar(d)
    total = d[k]["patrulhamentos"]
    num = str(total).zfill(2)
    fotos = [ev1, ev2, ev3]
    fotos += [ev4, ev5, ev6]
    if ev7 is not None:
        fotos.append(ev7)
    if ev8 is not None:
        fotos.append(ev8)
    if ev9 is not None:
        fotos.append(ev9)
    if ev10 is not None:
        fotos.append(ev10)
    t = ""
    t += "<:emoji_1:1584678211713765609> "
    t += "**RELATORIO Nº " + num + "** "
    t += "<:emoji_1:1584678211713765609>\n\n"
    t += "╭・IDENTIFICAÇÃO\n\n"
    t += "- Responsável: "
    t += m.mention + "\n"
    t += "- Cargo: " + cargo_txt + "\n\n"
    t += "╰━━━━━━━━━━━━━━━━━━━━»\n\n"
    t += "╭・INFORMAÇÕES\n\n"
    t += "- Data: " + hoje + "\n"
    t += "- Início: " + inicio + "\n"
    t += "- Fim: " + fim + "\n"
    t += "- Tempo: " + tempo + "\n"
    t += "- Duração: "
    t += str(dif) + " minutos\n\n"
    t += "╰━━━━━━━━━━━━━━━━━━━━»\n\n"
    t += "╭・EXECUÇÃO\n\n"
    t += " Rondas:\n"
    t += rondas + "\n\n"
    t += "- Prisões: " + prisoes + "\n"
    t += "- Motivo: " + motivo + "\n\n"
    t += "╰━━━━━━━━━━━━━━━━━━━━»\n\n"
    t += "╭・PROVAS\n\n"
    t += "- Total de fotos: "
    t += str(len(fotos)) + "\n"
    for i in range(len(fotos)):
        t += "- Evidência "
        t += str(i + 1) + ": "
        t += fotos[i].url + "\n"
    t += "\n╰━━━━━━━━━━━━━━━━━━━━»"
    await interaction.followup.send(t)

keep_alive()
print("TENTANDO LIGAR...")
try:
    bot.run(os.environ.get("TOKEN"))
except Exception as e:
    print("ERRO FATAL:")
    print(e)
    traceback.print_exc()
