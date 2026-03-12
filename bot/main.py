import asyncio
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
import aiohttp
import os


#log_setup
logging.basicConfig(level=logging.INFO)
load_dotenv()

API_TOKEN = os.getenv('BOT_TOKEN')
BACKEND_URL = "http://127.0.0.1:8000/upload-pdf"

if not API_TOKEN:
    exit("Error: No token in .env file")

bot = Bot(token=API_TOKEN)
dp = Dispatcher()



@dp.message(Command("start"))
async def start_handler(message: types.Message):
    await message.answer("Hi, send me your lection and i will make notes for you! 📚")

@dp.message(F.document)
async def handle_docs(message: types.Message):
    if not message.document.file_name.lower().endswith('.pdf'):
        return await message.answer("I'm waiting for a PDF file!")

    msg = await message.answer("📥 File received! Sending to server...")
    
    file_info = await bot.get_file(message.document.file_id)
    file_content = await bot.download_file(file_info.file_path)

    async with aiohttp.ClientSession() as session:
        data = aiohttp.FormData()
        data.add_field('file', file_content, filename=message.document.file_name)
        data.add_field('user_id', str(message.from_user.id))

        async with session.post(BACKEND_URL, data=data) as resp:
            if resp.status == 200:
                #start confirmation
                await msg.edit_text("✨ Magic started! Wait a bit until recieving notes :) ⏳")
            else:
                await msg.edit_text("❌ Error")

                
async def main():
    # Вот эта строчка "оживляет" бота!
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())