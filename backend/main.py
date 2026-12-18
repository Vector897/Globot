"""
FastAPI主应用
"""
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import uvicorn
import logging
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# Import modules
from database import get_db, Base, engine
from models import Customer, Message
from core.crew_stock_research import build_company_research_crew

from api.v2.demo_routes import router as demo_router
from api.v2.market_sentinel_routes import router as market_sentinel_router
from api.v2.maritime_routes import router as maritime_router
from api.v2.hedge_routes import router as hedge_router
from api.v2.visual_risk_routes import router as visual_risk_router


# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 创建FastAPI应用
app = FastAPI(
    title="Globot API",
    description="Decision-support API for supply-chain disruption review", version="0.1.0"
)


# 注册路由
app.include_router(demo_router)
app.include_router(market_sentinel_router)
app.include_router(maritime_router)
app.include_router(hedge_router)
app.include_router(visual_risk_router)
from api.analytics import router as analytics_router
app.include_router(analytics_router)

from api.deps import get_current_user

@app.get("/api/protected")
def read_protected(request: Request, user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Test protected route with Admin Whitelist Check and Stats
    """
    # Clerk JWT claims often store email in 'email' or custom claims.
    # Standard Clerk session token might not have email directly in root.
    
    # Check whitelist
    import os
    whitelist = os.getenv("ADMIN_WHITELIST", "").split(",")
    # Clean whitespace
    whitelist = [e.strip() for e in whitelist]
    
    # 1. Try to get email from JWT claims (preferred if configured)
    user_email = user.get("email", "")
    
    # 2. If not in JWT, check the Mock Header (Hackathon workaround)
    if not user_email:
        user_email = request.headers.get("X-User-Email", "")
    
    is_admin = False
    if user_email and user_email in whitelist:
        is_admin = True
    
    # Collect Stats if Admin
    stats = {}
    if is_admin:
        try:
            total_users = db.query(Customer).count()
            total_messages = db.query(Message).count()
            stats = {
                "total_users": total_users,
                "total_messages": total_messages
            }
        except Exception as e:
            logger.error(f"Error fetching stats: {e}")
            stats = {"error": "Failed to fetch stats"}
        
    return {
        "message": "You are authenticated",
        "user_id": user.get("sub"),
        "email": user_email,
        "is_admin": is_admin,
        "claims": user,
        "stats": stats
    }


# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== 数据模型 ==========

class CompanyResearchRequest(BaseModel):
    """公司研究请求"""
    company: str
    question: str
    ticker: Optional[str] = None

# ========== API路由 ==========

@app.get("/")
def read_root():
    """根路径"""
    return {
        "message": "Globot API",
        "version": "0.1.0",
        "status": "running"
    }

# ========== Company Research CrewAI ==========

@app.post("/api/company-research")
def run_company_research(request: CompanyResearchRequest):
    """运行公司研究CrewAI流水线"""
    try:
        crew, tasks = build_company_research_crew(
            company=request.company,
            question=request.question,
            ticker=request.ticker,
        )
        result = crew.kickoff()
        # CrewAI returns a rich object; cast to string for API response.
        return {
            "company": request.company,
            "ticker": request.ticker,
            "question": request.question,
            "result": str(result)
        }
    except Exception as e:
        logger.error(f"Company research crew failed: {e}")
        raise HTTPException(status_code=500, detail=f"Company research failed: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
