"""
The `profile` command.
Shows a mem
"""

import asyncio
import io

from pathlib import Path
from PIL import Image, ImageDraw
import discord
from discord.ext import commands

from modules.utils.get_fetched_member import get_fetched_member
from modules.utils.is_admin import discord_user_is_admin
from modules.utils.logger import get_logger
from modules.utils.paste_at import paste_at


logger = get_logger(__name__)


class Profile(commands.Cog):
    """
    The `profile` command class.
    """

    def __init__(self, bot):
        self.bot = bot
        self.assets = {}

        self.load_assets()

    def load_assets(self):
        """
        Loads and caches profile assets.
        """

        base = Path("assets/icons/brawlers")
        brawler_base = Path("assets/portraits/")
        icon_base = Path("assets/profile_icons/")

        asset_paths = {
            "gadget": (base / "gadget" / "empty_gadget.png", ('w', 28)),
            "gadget_buffie": (base / "gadget" / "empty_buffie.png", ('w', 28)),

            "star_power": (base / "star_power" / "empty_star_power.png",
                           ('w', 28)),
            "star_power_buffie": (base / "star_power" / "empty_buffie.png",
                                  ('w', 28)),

            "hypercharge": (base / "hypercharge" / "empty_hypercharge.png",
                            ('h', 80)),
            "hypercharge_buffie": (base / "hypercharge" / "empty_buffie.png",
                                   ('h', 80)),

            "gear": (base / "gear" / "empty_gear.png", ('w', 24)),
            "epic_gear": (base / "gear" / "empty_epic.png", ('w', 24)),
            "mythic_gear": (base / "gear" / "empty_mythic.png", ('w', 24)),

            **{
                f"level_{i}": (base / "level" / f"{i}.png", ('w', 28))
                for i in range(1, 12)
            },

            "wood": (base / "trophy" / "wood.png", ('h', 32)),
            "bronze": (base / "trophy" / "bronze.png", ('h', 32)),
            "silver": (base / "trophy" / "silver.png", ('h', 32)),
            "gold": (base / "trophy" / "gold.png", ('h', 32)),
            "prestige_1": (base / "trophy" / "prestige_1.png", ('h', 32)),
            "prestige_2": (base / "trophy" / "prestige_2.png", ('h', 32)),
            "prestige_3": (base / "trophy" / "prestige_3.png", ('h', 32)),

            "icon": (icon_base / "28001041.png", ('w', 32)),

            **{
                path.stem: (path, ('h', 100))
                for path in brawler_base.glob("*.png")
            },
        }

        for name, (path, (ratio_type, size)) in asset_paths.items():
            try:
                image = Image.open(path).convert("RGBA")

                if ratio_type == 'w':
                    width = size
                    height = round(image.height * (width / image.width))

                elif ratio_type == 'h':
                    height = size
                    width = round(image.width * (height / image.height))

                else:
                    logger.error("File '%s' have an invalid qualifier (%s).",
                                 path, ratio_type)
                    return

                self.assets[name] = image.resize(
                    (width, height),
                    Image.Resampling.LANCZOS
                )

            except FileNotFoundError:
                logger.warning("Asset not found: %s", path)

        logger.info("Loaded %d profile assets.", len(self.assets))

    def render_brawler_profile(self, brawler):
        """
        Render a profile card for a single brawler.

        Args:
            brawler (dict): Brawler data containing its name, power, gadgets,
                star powers, gears, hypercharges, and buffie information.

        Returns:
            io.BytesIO: PNG image buffer containing the 200x100 profile card.
        """

        image_width = 200
        image_height = 100

        image = Image.new(
            "RGB",
            (image_width, image_height),
            color=(35, 39, 42)
        )

        draw = ImageDraw.Draw(image)

        draw.rounded_rectangle(
            (5, 5, image_width - 5, image_height - 5),
            radius=10,
            fill=(47, 49, 54),
            outline=(255, 200, 50),
            width=2
        )

        # Places the hypercharge logoin the background
        if len(brawler["hyperCharges"]) == 1:
            hyper_type = "hypercharge" + \
                ("_buffie" if brawler["buffies"]["hyperCharge"] else "")
            paste_at(image, self.assets[hyper_type],
                     image_width * 0.75, image_height * 0.5)

        # Places the brawler portrait
        paste_at(image, self.assets[brawler["name"].lower().replace(" ", "_")],
                 0, 0, "top_left")

        # Places the gadgets / star powers logo
        offset = 16
        for i in range(4):
            if i < 2:
                select_image = "gadget" + \
                    ("_buffie" if brawler["buffies"]["gadget"] else "")

                if i > len(brawler["gadgets"]) - 1:
                    continue

            else:
                select_image = "star_power" + \
                    ("_buffie" if brawler["buffies"]["starPower"] else "")

                if i - 2 > len(brawler["starPowers"]) - 1:
                    continue

            paste_at(
                image,
                self.assets[select_image],
                image_width * 0.75 + (-1)**(i % 2) * offset,
                image_height * 0.6 - (-1)**(i // 2) * offset,
            )

        # Places the level logo
        paste_at(image, self.assets[f"level_{brawler["power"]}"],
                 image_width * 0.99, image_height * 0.01, "top_right")

        gears = {
            "gear": ["SPEED", "HEALTH", "DAMAGE", "VISION", "SHIELD",
                     "GADGET COOLDOWN"],
            "epic_gear": ["RELOAD SPEED", "SUPER CHARGE", "PET POWER"],
        }
        # Places the gears
        for i, gear in enumerate(brawler["gears"]):
            gear_type = next(
                (key for key, values in gears.items() if gear["name"].lower()
                 in [v.lower() for v in values]),
                "mythic_gear"
            )
            paste_at(image, self.assets[gear_type],
                     offset + image_width * 0.1 * i, image_height, "left")

        image_buffer = io.BytesIO()
        image.save(image_buffer, format="PNG")
        image_buffer.seek(0)

        return image_buffer

    def render_brawler_sheet(self, member):
        """
        Render a profile sheet containing all brawlers owned by a member.

        The sheet displays up to 10 profile cards per row, with 10 pixels
        of spacing between cards.

        Args:
            member (dict): Member data containing a ``brawlers`` list.

        Returns:
            io.BytesIO: PNG image buffer containing the complete profile sheet.
        """

        columns = 10
        image_width = 200
        image_height = 100

        rows = (len(member["brawlers"]) + columns - 1) // columns

        sheet = Image.new(
            "RGB",
            (columns * image_width + 10 * (columns - 1),
             rows * image_height + 10 * (rows - 1)),
            (35, 39, 42)
        )

        for i, brawler in enumerate(member["brawlers"]):
            profile = self.render_brawler_profile(brawler)
            profile = Image.open(profile).convert("RGB")

            x = (i % columns) * (image_width + 10)
            y = (i // columns) * (image_height + 10)

            sheet.paste(profile, (x, y))

        buffer = io.BytesIO()
        sheet.save(buffer, format="PNG")
        buffer.seek(0)

        return buffer

    @commands.command()
    async def profile(self, ctx, player: str = None):
        """
        The `profile` command.
        """
        logger.info("`profile` command used by `%s` (%s)", ctx.author,
                    ctx.author.id)

        if player is None:
            author_tag = self.bot.state.linker.get(str(ctx.author.id), '')

            if author_tag == '':
                await ctx.send("Author is not linked yet!")
                return

            if author_tag is None:
                await ctx.send("User not in club!")
                return

        else:
            if not discord_user_is_admin(self.bot, ctx.author.id):
                await ctx.send(
                    "You must be an admin to use `profile` "
                    "for another player!"
                )
                return

            member = get_fetched_member(self.bot, "name", player)

            if member is None:
                await ctx.send(f"Could not find player `{player}`!")
                return

            author_tag = member["tag"]

        member = get_fetched_member(self.bot, "tag", author_tag)

        sheet_buffer = await asyncio.to_thread(
            self.render_brawler_sheet,
            member
        )

        await ctx.send(
            file=discord.File(
                sheet_buffer,
                filename="brawlers.png"
            )
        )


async def setup(bot):
    """
    The function used to load the `member` command.
    """
    logger.info("Loading `profile` cog.")

    await bot.add_cog(Profile(bot))
