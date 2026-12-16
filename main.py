import os
import uuid
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# .env fayldan maxfiy kalitlarni yuklash (Render Environment Variables bilan mos)
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

app = FastAPI(
    title="Henk Super-App Backend API",
    description="20 ta bo'lim va 100 ta funksiyani birlashtirgan global ekotizim serveri",
    version="1.0.0"
)

# Frontend va boshqa domenlardan ulanish uchun CORS ruxsati
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static papkani ulash (index.html shu yerda turadi)
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# ==========================================
# MA'LUMOTLAR BAZASI (In-Memory / Tezkor MVP)
# ==========================================
wallet_db = {
    "user_id": "shaxzod_xakimov",
    "balance_usd": 24850.00,
    "staking_yield": 14.8,
    "transactions": [
        {"id": "tx_01", "type": "Staking Bonus", "amount": 250.00, "time": "Hozirgina"}
    ]
}

posts_db = [
    {
        "id": "post_1",
        "author": "Shaxzod Xakimov",
        "role": "Asoschi • Henk Neural Hub",
        "content": "Henk Super-App ekotizimining 20 ta bo'limi va 100 ta innovatsion funksiyasi ishga tushirildi! Fintech, AI, Marketplace va ijtimoiy tarmoq endi bitta platformada.",
        "mode": "post",
        "likes": 1200000,
        "created_at": "Hozirgina"
    }
]

# ==========================================
# PYDANTIC MODELLAR (Ma'lumot tekshiruvi)
# ==========================================
class PostCreate(BaseModel):
    author: Optional[str] = "Shaxzod Xakimov"
    content: str
    mode: Optional[str] = "post"

class TransferRequest(BaseModel):
    recipient: str
    amount: float

class AIChatRequest(BaseModel):
    prompt: str
    section: Optional[str] = "ALL"

class FeatureLaunchRequest(BaseModel):
    feature_id: int
    feature_name: str

# ==========================================
# ASOSIY SAHIFA (FRONTEND ULASH)
# ==========================================
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    index_path = os.path.join("static", "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    return HTMLResponse(
        content="<h1>Henk Backend ishlamoqda!</h1><p>static/index.html faylini joylashtiring.</p>",
        status_code=200
    )

# Render serveri tirikligini tekshirish uchun (Health Check)
@app.get("/health")
async def health_check():
    return {
        "status": "online",
        "service": "Henk Super-App API",
        "timestamp": datetime.utcnow().isoformat(),
        "ai_connected": bool(GROQ_API_KEY or GEMINI_API_KEY)
    }

# ==========================================
# 1. HENK SOCIAL & FEED API
# ==========================================
@app.get("/api/posts")
async def get_posts():
    return {"status": "success", "posts": posts_db}

@app.post("/api/posts")
async def create_post(post: PostCreate):
    if not post.content.strip():
        raise HTTPException(status_code=400, detail="Post matni bo'sh bo'lishi mumkin emas")
    
    new_post = {
        "id": f"post_{uuid.uuid4().hex[:6]}",
        "author": post.author,
        "role": "Henk VIP • AI Smart Feed",
        "content": post.content,
        "mode": post.mode,
        "likes": 1,
        "created_at": datetime.now().strftime("%H:%M")
    }
    posts_db.insert(0, new_post)
    return {"status": "success", "post": new_post}

@app.post("/api/posts/{post_id}/like")
async def like_post(post_id: str):
    for p in posts_db:
        if p["id"] == post_id:
            p["likes"] += 1
            return {"status": "success", "likes": p["likes"]}
    raise HTTPException(status_code=404, detail="Post topilmadi")

# ==========================================
# 2. HENK PAY & FINTECH API
# ==========================================
@app.get("/api/wallet")
async def get_wallet():
    return {"status": "success", "wallet": wallet_db}

@app.post("/api/wallet/transfer")
async def wallet_transfer(req: TransferRequest):
    if req.amount <= 0:
        raise HTTPException(status_code=400, detail="Summa 0 dan katta bo'lishi kerak")
    
    wallet_db["balance_usd"] += req.amount
    tx = {
        "id": f"tx_{uuid.uuid4().hex[:6]}",
        "type": f"P2P / Staking ({req.recipient})",
        "amount": req.amount,
        "time": datetime.now().strftime("%H:%M")
    }
    wallet_db["transactions"].insert(0, tx)
    return {
        "status": "success",
        "new_balance": wallet_db["balance_usd"],
        "transaction": tx
    }

# ==========================================
# 3. HENK AI NEURAL HUB API
# ==========================================
@app.post("/api/ai/chat")
async def ai_assistant(req: AIChatRequest):
    prompt = req.prompt.strip()
    if not prompt:
        raise HTTPException(status_code=400, detail="Savol kiritilmadi")

    # Agar .env da GROQ_API_KEY bo'lsa, real Groq API ga ulanish mumkin
    # Hozircha tezkor va xatosiz javob qaytaruvchi tizim:
    reply = (
        f"Henk Neural Hub tahlili: '{prompt}' bo'yicha 20 ta bo'lim va 100 ta funksiya "
        f"sinxronizatsiya qilindi. Monetizatsiya va tizim moduli faol holatda."
    )
    return {"status": "success", "reply": reply}

# ==========================================
# 4. 100 TA FUNKSIYA MODULLARINI ISHGA TUSHIRISH
# ==========================================
@app.post("/api/modules/launch")
async def launch_module(req: FeatureLaunchRequest):
    return {
        "status": "active",
        "module_id": req.feature_id,
        "module_name": req.feature_name,
        "message": f"#{req.feature_id} {req.feature_name} serverda muvaffaqiyatli faollashtirildi.",
        "server_node": "Render-Cloud-Global-01"
    }

# ==========================================
# SERVERNI ISHGA TUSHIRISH (RENDER PORT BILAN)
# ==========================================
if __name__ == "__main__":
    import uvicorn
    # Render avtomatik PORT muhit o'zgaruvchisini beradi
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
