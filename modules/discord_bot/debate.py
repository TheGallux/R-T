"""
Daily debate fetching, translation, and Discord publishing.
"""

import asyncio
import datetime

from zoneinfo import ZoneInfo
import requests

from discord.ext import commands, tasks
from deep_translator import MyMemoryTranslator

from modules.utils.logger import get_logger


logger = get_logger(__name__)


class DebateLoop(commands.Cog):
    """
    The `debate` loop class.
    """
    BASE_URL = "https://api.redlisten.com"
    ENDPOINT = "/r/changemyview/top?t=day&limit=1"
    URL = BASE_URL + ENDPOINT

    def __init__(self, bot):
        self.bot = bot
        logger.info("Initialized `debate` cog")

        self.debate.start()

    @tasks.loop(time=datetime.time(hour=8, minute=0,
                                   tzinfo=ZoneInfo("Europe/Paris")))
    async def debate(self):
        """
        Fetch, translate, and publish the daily debate.
        """
        headers = {
            "Authorization": f"Bearer {self.bot.state.rl_api_key}",
            "User-Agent": "DailyDebateFetcher/1.0",
        }

        response = await asyncio.to_thread(
            requests.get,
            self.URL,
            headers=headers,
            timeout=15
        )
        response.raise_for_status()

        data = response.json()
        posts = data.get("data", {}).get("children", [])
        if not posts:
            raise ValueError("No posts found in the response.")

        top_title_en = posts[0]["data"]["title"]
        clean_title_en = top_title_en \
            .removeprefix("CMV: ") \
            .removeprefix("cmv: ")

        translator = MyMemoryTranslator(
            source="en-US",
            target="fr-FR"
        )

        translated_title = await asyncio.to_thread(
            translator.translate,
            clean_title_en
        )

        logger.debug("Translated '%s' to '%s'",
                     top_title_en, translated_title)

        channel_id = self.bot.state.debate_channel
        channel = self.bot.state.guild.get_channel(channel_id)

        if channel is None:
            channel = await self.bot.state.guild.fetch_channel(channel_id)

        message = await channel.send(
            f"## :speaking_head: Débat du jour\n\n"
            f"{translated_title}"
        )

        await message.create_thread(
            name=f"Débat du jour : {translated_title}",
            auto_archive_duration=1440
        )

        logger.info("Daily debate successfully published.")

    @debate.before_loop
    async def before_debate(self):
        """
        Wait until the bot is ready before starting the loop.
        """
        await self.bot.wait_until_ready()


async def setup(bot):
    """
    The function used to load the `debate` loop.
    """
    logger.info("Loading `debate` cog.")

    await bot.add_cog(DebateLoop(bot))
