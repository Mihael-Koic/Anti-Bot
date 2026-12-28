import logging
import os

import discord

from filter import WordFilter

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("filterbot")

WARN = os.getenv("WARN_USER", "true").lower() == "true"
EXEMPT_MODS = os.getenv("EXEMPT_MODS", "false").lower() == "true"

words = WordFilter.from_file(os.getenv("WORDS_FILE", "words.txt"))

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)


async def moderate(message: discord.Message):
    if message.author.bot or message.guild is None:
        return
    if EXEMPT_MODS and isinstance(message.author, discord.Member) \
            and message.channel.permissions_for(message.author).manage_messages:
        return

    hit = words.find(message.content)
    if hit is None:
        return

    try:
        await message.delete()
    except discord.NotFound:
        return
    except discord.Forbidden:
        log.warning("Nemam dozvolu 'Manage Messages' u kanalu #%s", message.channel)
        return
    log.info("Obrisana poruka od %s u #%s (riječ: %s)", message.author, message.channel, hit)

    if WARN:
        try:
            await message.channel.send(
                f"{message.author.mention}, poruka je obrisana jer sadrži uvredu.",
                delete_after=8,
            )
        except discord.HTTPException:
            log.warning("Ne mogu poslati upozorenje u #%s", message.channel)


@client.event
async def on_ready():
    log.info("Prijavljen kao %s, učitano uzoraka: %d", client.user, len(words.patterns))


@client.event
async def on_message(message):
    await moderate(message)


@client.event
async def on_raw_message_edit(payload):
    # hvata i naknadno dodane uvrede, također u starijim porukama
    await moderate(payload.message)


client.run(os.environ["DISCORD_TOKEN"], log_handler=None)
