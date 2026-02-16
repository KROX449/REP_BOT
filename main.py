import asyncio
import re
import time
import os

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.filters import Command

import database as db


TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(TOKEN)
dp = Dispatcher()

DELAY = 300  # 5 минут


@dp.message(Command("start"))
async def start(msg: Message):
    await msg.answer("✅ Репутационный бот активен")


@dp.message(Command("rep"))
async def my_rep(msg: Message):
    if not msg.from_user.username:
        await msg.answer("❌ У тебя нет username")
        return

    rep = db.get_rep(msg.from_user.username)
    await msg.answer(f"⭐ Твоя репутация: {rep}")


@dp.message(F.text)
async def rep_handler(msg: Message):

    text = msg.text.lower()

    m = re.search(r'@(\w+)\s+([+-]rep)', text)
    if not m:
        return

    target = m.group(1)
    action = m.group(2)

    user = msg.from_user

    if not user.username or not user.full_name:
        await msg.reply("❌ Заполни профиль")
        return

    now = int(time.time())

    last = db.last_vote(user.id, target)

    if last and now - last < DELAY:
        await msg.reply("⏳ Раз в 5 минут")
        return

    db.add_user(user.id, user.username, user.full_name)
    db.add_user(0, target, target)

    value = 1 if action == "+rep" else -1

    db.update_rep(target, value)
    db.save_vote(user.id, target)

    sign = "+1" if value > 0 else "-1"

    await msg.reply(f"✅ @{target} {sign}")


async def main():
    await dp.start_polling(bot)


if name == "__main__":
    asyncio.run(main())