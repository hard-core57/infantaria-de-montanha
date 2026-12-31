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

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

def carregar_dados():
    if not os.path.exists("perfis.json"):
        return {}
    with open("perfis.json", "r") as f:
        return json.load(f)

@bot.event
async def on_ready():
    print("ONLINE!")
    try:
        s = await bot.tree.sync()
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
    embed.set_footer(
        text="BIMTH"
    )

    class V(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=None)
        @discord.ui.button(
            label="Atualizar",
            style=discord.ButtonStyle.success
        )
        async def att(
            self,
            i2: discord.Interaction,
            b: discord.ui.Button
        ):
            if i2.user.id != member.id:
                await i2.response.send_message(
                    "Nao e seu!",
                    ephemeral=True
                )
                return
            await i2.response.defer()
            await i2.edit_original_response(
                embed=embed,
                view=self
            )

    await interaction.followup.send(
        embed=embed,
        view=V()
    )

keep_alive()
print("TENTANDO LIGAR...")
try:
    bot.run(os.environ.get("TOKEN"))
except Exception as e:
    print("ERRO FATAL:")
    print(e)
    traceback.print_exc()
