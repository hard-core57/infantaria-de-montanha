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

    # Data que entrou COM SEGUNDOS
    entrou = member.joined_at.strftime("%d/%m/%Y às %H:%M:%S") if member.joined_at else "Não encontrado"

    # Cargos
    cargos = [c.mention for c in member.roles if c.name != "@everyone"]
    cargo_principal = cargos[-1] if cargos else "Sem cargo"
    subcargos = ", ".join(cargos[:-1]) if len(cargos) > 1 else "Nenhum"

    # Subdivisões
    subdivisoes = p.get("subdivisoes", [])
    texto_sub = ", ".join(subdivisoes) if subdivisoes else "Nenhuma"

    embed = discord.Embed(
        title=f"Perfil de {member.display_name}",
        description=f"**{member.mention}**",
        color=discord.Color.red()
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="📅 Entrou em", value=entrou, inline=False)
    embed.add_field(name="🎖️ Cargo", value=cargo_principal, inline=True)
    embed.add_field(name="📌 Subcargos", value=subcargos, inline=True)
    embed.add_field(name="🏔️ Subdivisões", value=f"{len(subdivisoes)} - {texto_sub}", inline=False)
    embed.add_field(name="🏅 Medalhas", value=str(p["medalhas"]), inline=True)
    embed.add_field(name="⚠️ Advertências", value=str(p["advertencias"]), inline=True)
    embed.add_field(name="🚓 Patrulhamentos", value=str(p["patrulhamentos"]), inline=True)
    embed.add_field(name="⚔️ Treino PvP Feito", value=str(p["treino_pvp_feito"]), inline=True)
    embed.add_field(name="🧗 Treino Parkour Feito", value=str(p["treino_parkour_feito"]), inline=True)
    embed.add_field(name="🎖️ PvP como Instrutor", value=str(p["treino_pvp_instrutor"]), inline=True)
    embed.add_field(name="🎖️ Parkour como Instrutor", value=str(p["treino_parkour_instrutor"]), inline=True)
    embed.set_footer(text="BIMTH - Infantaria de Montanha")

    # Botão de Atualizar
    class AtualizarView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=None)

        @discord.ui.button(label="🔄 Atualizar", style=discord.ButtonStyle.success)
        async def atualizar(self, interaction2: discord.Interaction, button: discord.ui.Button):
            if interaction2.user.id != member.id:
                await interaction2.response.send_message("Esse perfil não é seu!", ephemeral=True)
                return
            await interaction2.response.defer()
            # Recarrega e manda de novo
            await interaction2.edit_original_response(embed=embed, view=self)

    await interaction.followup.send(embed=embed, view=AtualizarView())
