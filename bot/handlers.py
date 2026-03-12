from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message
import aiohttp
import io

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Hi! 🚀 I'm your AI assistant for studying.\n\n"
        "Send me a PDF document with a lecture or article, and I'll create a detailed summary for you!"
    )




@router.message(F.document)
async def handle_pdf_document(message: Message, bot: Bot):
    if not message.document.file_name.lower().endswith('.pdf'):
        await message.answer("Please send a document in PDF format 📄")
        return

    status_msg = await message.answer("File received! Reading and preparing summary, please wait... ⏳")

    try:
        file_info = await bot.get_file(message.document.file_id)
        downloaded_file = await bot.download_file(file_info.file_path)
        
        summary = await send_pdf_to_backend(
            file_bytes=downloaded_file.read(), 
            filename=message.document.file_name,
            user_id=message.from_user.id
        )

        await status_msg.edit_text(f"✨ **Done!** Here's your summary:\n\n{summary}")

    except Exception as e:
        await status_msg.edit_text(f"Oops, something went wrong while processing the file: {e}")


async def send_pdf_to_backend(file_bytes: bytes, filename: str, user_id: int) -> str:
    url = "http://127.0.0.1:8000/upload-pdf" 
    
    data = aiohttp.FormData()
    data.add_field('file',
                   file_bytes,
                   filename=filename,
                   content_type='application/pdf')
    data.add_field('user_id', str(user_id))

    async with aiohttp.ClientSession() as session:
        async with session.post(url, data=data) as response:
            if response.status == 200:
                result = await response.json()
                return result.get("summary", "Summary is empty.")
            else:
                return f"Server error: {response.status}"