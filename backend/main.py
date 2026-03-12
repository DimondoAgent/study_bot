import os
import shutil
import httpx
from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks
from backend.rag.chunker import process_pdf

app = FastAPI()
UPLOAD_DIR = "storage"
os.makedirs(UPLOAD_DIR, exist_ok=True)

#backend -> telegram
async def send_to_telegram(user_id: str, text: str):
    bot_token = os.getenv("BOT_TOKEN")
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    async with httpx.AsyncClient() as client:
        chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
        for chunk in chunks:
            response = await client.post(url, json={
                "chat_id": user_id, 
                "text": chunk, 
                "parse_mode": "Markdown"
            })
            if response.status_code != 200:
                print(f"⚠️ Markdown error, sending without formatting: {response.text}")
                await client.post(url, json={
                    "chat_id": user_id, 
                    "text": chunk
                })


async def handle_pdf_task(file_path: str, user_id: str):
    print(f"🚀 Starting processing for user {user_id}...")
    try:
        print("📄 Transferring PDF processing...")
        #PDF -> Gemini
        summary = process_pdf(file_path, user_id)
        
        print(f"🤖 The answer (length: {len(summary)} characters)")
        
        print("📤 Result to tg")
        await send_to_telegram(user_id, f"📝 Notes are ready:\n\n{summary}")
        print("✅ Ready!")
        
    except Exception as e:
        print(f"❌ ERROR IN TASK: {e}")
        await send_to_telegram(user_id, f"❌ ERROR: {e}")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
            print("🗑 Temporary file deleted.")

@app.post("/upload-pdf")
async def upload_pdf(background_tasks: BackgroundTasks, user_id: str = Form(...), file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, f"{user_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    background_tasks.add_task(handle_pdf_task, file_path, user_id)
    
    return {"status": "started"}