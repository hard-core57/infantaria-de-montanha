import discord
from discord.ext import commands
from discord import app_commands
import datetime, os
from flask import Flask
from threading import Thread

app = Flask('')
@app.route('/')
def home():
    return "Infantaria de Montanha ONLINE!"
def run():
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 8080)))
Thread(target=run, daemon=True).start()

TOKEN = os.environ.get("TOKEN")

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

def embed_bim(titulo, descricao, cor=0x1a5c2a):
    e = discord.Embed(title=titulo, description=descricao, color=cor, timestamp=datetime.datetime.now())
    e.set_footer(text="Infantaria de Montanha • Disciplina, Honra e Lealdade")
    if bot.user and bot.user.avatar:
        e.set_thumbnail(url=bot.user.avatar.url)
    return e

@bot.event
async def on_ready():
    print(f"✅ {bot.user} ONLINE!")
    try:
        await bot.tree.sync()
        print("Comandos sincronizados!")
    except Exception as e:
        print(e)

@bot.tree.command(name="cargo", description="Dar ou tirar cargo de um membro")
async def cargo(interaction: discord.Interaction, membro: discord.Member, cargo: discord.Role):
    if cargo in membro.roles:
        await membro.remove_roles(cargo)
        await interaction.response.send_message(embed=embed_bim("🎖️ CARGO REMOVIDO", f"Cargo {cargo.mention} removido de {membro.mention}"))
    else:
        await membro.add_roles(cargo)
        await interaction.response.send_message(embed=embed_bim("🎖️ CARGO ATRIBUÍDO", f"{membro.mention} agora é {cargo.mention}"))

@bot.tree.command(name="advertir", description="Advertir um membro")
async def advertir(interaction: discord.Interaction, membro: discord.Member, motivo: str):
    await interaction.response.send_message(embed=embed_bim("⚠️ ADVERTÊNCIA", f"{membro.mention} foi advertido.\n**Motivo:** {motivo}\n**Por:** {interaction.user.mention}", 0xffaa00))

@bot.tree.command(name="mutar", description="Mutar um membro por minutos")
async def mutar(interaction: discord.Interaction, membro: discord.Member, minutos: int, motivo: str = "Sem motivo"):
    await membro.timeout(datetime.timedelta(minutes=minutos))
    await interaction.response.send_message(embed=embed_bim("🔇 MUTADO", f"{membro.mention} mutado por {minutos} min.\n**Motivo:** {motivo}", 0xffaa00))

@bot.tree.command(name="kick", description="Expulsar um membro")
async def kick(interaction: discord.Interaction, membro: discord.Member, motivo: str = "Sem motivo"):
    await membro.kick(reason=motivo)
    await interaction.response.send_message(embed=embed_bim("👢 EXPULSO", f"{membro.mention} foi expulso.\n**Motivo:** {motivo}", 0xff6600))

@bot.tree.command(name="ban", description="Banir um membro")
async def ban(interaction: discord.Interaction, membro: discord.Member, motivo: str = "Sem motivo"):
    await membro.ban(reason=motivo)
    await interaction.response.send_message(embed=embed_bim("🔨 BANIDO", f"{membro.mention} foi banido.\n**Motivo:** {motivo}", 0xff0000))

@bot.tree.command(name="limpar", description="Limpar mensagens")
async def limpar(interaction: discord.Interaction, quantidade: int):
    await interaction.channel.purge(limit=quantidade)
    await interaction.response.send_message(embed=embed_bim("🧹 LIMPEZA", f"{quantidade} mensagens apagadas."), ephemeral=True)

@bot.tree.command(name="anuncio", description="Fazer um anúncio bonito")
async def anuncio(interaction: discord.Interaction, titulo: str, mensagem: str):
    await interaction.response.send_message(embed=embed_bim(f"📢 {titulo}", mensagem))

@bot.tree.command(name="info", description="Ver info de um membro")
async def info(interaction: discord.Interaction, membro: discord.Member):
    e = embed_bim(f"👤 {membro.display_name}", f"**ID:** {membro.id}\n**Entrou:** {membro.joined_at.strftime('%d/%m/%Y')}\n**Cargos:** {', '.join([c.mention for c in membro.roles[1:]]) if len(membro.roles)>1 else 'Nenhum'}")
    if membro.avatar:
        e.set_thumbnail(url=membro.avatar.url)
    await interaction.response.send_message(embed=e)

bot.run(TOKEN)
