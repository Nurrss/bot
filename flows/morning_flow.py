async def send_morning(bot, user_id: int):
    await bot.send_message(
        user_id,
        "🌅 Доброе утро!\nВечером я спрошу, что получилось."
    )
