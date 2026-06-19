import os
import re
import sys
import discord
from discord import app_commands
from dotenv import load_dotenv

load_dotenv("config.env")
load_dotenv()

APP_NAME = "ISLA MORTAL"
DEFAULT_COLOR = 0x00FF99


def parse_color(value: str | None) -> int:
    if not value:
        return DEFAULT_COLOR
    cleaned = value.strip().replace("#", "")
    if re.fullmatch(r"[0-9a-fA-F]{6}", cleaned):
        return int(cleaned, 16)
    return DEFAULT_COLOR


def build_embed(
    titulo: str,
    descripcion: str,
    color: str | None = None,
    imagen: str | None = None,
    miniatura: str | None = None,
    pie: str | None = None,
) -> discord.Embed:
    embed = discord.Embed(
        title=titulo,
        description=descripcion,
        color=parse_color(color),
    )
    embed.set_author(name=APP_NAME)
    embed.timestamp = discord.utils.utcnow()
    embed.set_footer(text=pie or "ISLA MORTAL | SCUM Server")

    if imagen and imagen.startswith(("http://", "https://")):
        embed.set_image(url=imagen)
    if miniatura and miniatura.startswith(("http://", "https://")):
        embed.set_thumbnail(url=miniatura)
    return embed


class IslaMortalBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        guild_id = os.getenv("GUILD_ID")
        if guild_id and guild_id.isdigit():
            guild = discord.Object(id=int(guild_id))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
            print(f"Comandos sincronizados en servidor {guild_id}")
        else:
            await self.tree.sync()
            print("Comandos globales sincronizados")

    async def on_ready(self):
        print(f"Bot conectado como {self.user}")
        print("Usa /marco en Discord para crear marcos informativos.")


client = IslaMortalBot()


@client.tree.command(name="marco", description="Crea un marco informativo profesional en el canal elegido.")
@app_commands.describe(
    canal="Canal donde se publicara el marco",
    titulo="Titulo principal del marco",
    descripcion="Texto informativo del marco",
    color="Color hexadecimal. Ejemplo: #00ff99",
    imagen="URL opcional de imagen grande",
    miniatura="URL opcional de miniatura",
    pie="Texto opcional del pie del marco",
)
async def marco(
    interaction: discord.Interaction,
    canal: discord.TextChannel,
    titulo: str,
    descripcion: str,
    color: str = "#00ff99",
    imagen: str | None = None,
    miniatura: str | None = None,
    pie: str | None = None,
):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message(
            "No tienes permisos para crear marcos.", ephemeral=True
        )
        return

    embed = build_embed(titulo, descripcion, color, imagen, miniatura, pie)
    await canal.send(embed=embed)
    await interaction.response.send_message(
        f"Marco publicado en {canal.mention}.", ephemeral=True
    )


@client.tree.command(name="warzone", description="Publica un aviso rapido de Warzone en el canal elegido.")
@app_commands.describe(canal="Canal donde se publicara el aviso")
async def warzone(interaction: discord.Interaction, canal: discord.TextChannel):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message(
            "No tienes permisos para crear avisos.", ephemeral=True
        )
        return

    embed = build_embed(
        "WARZONE ACTIVADA",
        "La zona de guerra acaba de comenzar. Entra preparado, revisa tu equipo y lucha por sobrevivir.",
        "#ff3b30",
        pie="ISLA MORTAL | Evento PvP",
    )
    await canal.send(embed=embed)
    await interaction.response.send_message(
        f"Aviso de Warzone publicado en {canal.mention}.", ephemeral=True
    )


@client.tree.command(name="reglas", description="Publica un marco basico de reglas del servidor.")
@app_commands.describe(canal="Canal donde se publicaran las reglas")
async def reglas(interaction: discord.Interaction, canal: discord.TextChannel):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message(
            "No tienes permisos para publicar reglas.", ephemeral=True
        )
        return

    embed = build_embed(
        "REGLAS DE ISLA MORTAL",
        "Respeta a la comunidad. No uses exploits. No hagas spam. Sigue las normas de raid, comercio y zonas PvP publicadas por el staff.",
        "#00ff99",
        pie="ISLA MORTAL | Normas del servidor",
    )
    embed.add_field(name="Staff", value="Las decisiones del staff deben respetarse.", inline=False)
    embed.add_field(name="Reportes", value="Abre ticket con pruebas claras si necesitas ayuda.", inline=False)
    await canal.send(embed=embed)
    await interaction.response.send_message(
        f"Reglas publicadas en {canal.mention}.", ephemeral=True
    )


def main():
    secret = os.getenv("BOT_SECRET")
    if not secret:
        print("Falta BOT_SECRET en config.env")
        print("Abre config.env y pega la clave privada de tu bot.")
        input("Pulsa ENTER para cerrar...")
        sys.exit(1)
    client.run(secret)


if __name__ == "__main__":
    main()
