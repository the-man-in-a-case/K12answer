import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import admin, quiz, result, wechat
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models import AdminUser

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("guorong")

app = FastAPI(
    title="果绒儿童测评答题系统",
    description="兴趣测评 → AI 报告 → 公众号转化 漏斗系统",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(quiz.router)
app.include_router(result.router)
app.include_router(admin.router)
app.include_router(wechat.router)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    _seed_admin()
    logger.info("启动完成。ARK 配置：%s", "已配置" if settings.ARK_MODEL else "未配置(将用兜底报告)")


def _seed_admin() -> None:
    db = SessionLocal()
    try:
        existing = (
            db.query(AdminUser)
            .filter(AdminUser.username == settings.ADMIN_USERNAME)
            .first()
        )
        if not existing:
            db.add(
                AdminUser(
                    username=settings.ADMIN_USERNAME,
                    password_hash=hash_password(settings.ADMIN_PASSWORD),
                    role="admin",
                )
            )
            db.commit()
            logger.info("已创建初始管理员：%s", settings.ADMIN_USERNAME)
    finally:
        db.close()


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "app": settings.APP_NAME}
