from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import api_router
from app.core.config import get_settings
from app.core.security import get_password_hash
from app.dependencies import engine
from app.models.base import Base
from app.models.admin import Admin
from app.models.enums import AdminRole
from app.models.teacher import Teacher
from app.models.objection_type import ObjectionType
from app.models.script import Script
from app.models.script_feedback import ScriptFeedback
from app.services.ai_service import ai_service
from sqlalchemy.orm import Session
from sqlalchemy import inspect, text

settings = get_settings()


def _migrate_script_columns(db: Session):
    inspector = inspect(engine)
    columns = [c["name"] for c in inspector.get_columns("scripts")]
    if "review_status" not in columns:
        db.execute(text("ALTER TABLE scripts ADD COLUMN review_status VARCHAR(20) DEFAULT 'approved'"))
    if "submitter_id" not in columns:
        db.execute(text("ALTER TABLE scripts ADD COLUMN submitter_id INTEGER"))
    if "submitter_name" not in columns:
        db.execute(text("ALTER TABLE scripts ADD COLUMN submitter_name VARCHAR(50) DEFAULT ''"))
    if "rejected_reason" not in columns:
        db.execute(text("ALTER TABLE scripts ADD COLUMN rejected_reason TEXT DEFAULT ''"))
    db.commit()


def init_db():
    Base.metadata.create_all(bind=engine)
    db = Session(bind=engine)
    try:
        _migrate_script_columns(db)

        # Init default admin
        admin = db.query(Admin).filter(Admin.username == settings.ADMIN_DEFAULT_USERNAME).first()
        if not admin:
            admin = Admin(
                username=settings.ADMIN_DEFAULT_USERNAME,
                password_hash=get_password_hash(settings.ADMIN_DEFAULT_PASSWORD),
                name="超级管理员",
                role=AdminRole.ADMIN,
            )
            db.add(admin)
            db.commit()

        # Init default objection types
        if db.query(ObjectionType).count() == 0:
            defaults = [
                ObjectionType(stage="课前", name="试听未报", description="家长带孩子试听后，未立即报名付费", sort_order=1),
                ObjectionType(stage="课前", name="课程规划争议", description="家长对课程安排、级别划分有异议", sort_order=2),
                ObjectionType(stage="课中", name="出勤率低", description="孩子经常缺课或迟到，家长不重视", sort_order=3),
                ObjectionType(stage="课中", name="学习效果质疑", description="家长认为学习进步不明显，怀疑课程价值", sort_order=4),
                ObjectionType(stage="课中", name="低意向/退课", description="家长表达退课或暂停上课的意向", sort_order=5),
                ObjectionType(stage="课中", name="师生匹配问题", description="家长对授课老师不满意，要求更换", sort_order=6),
                ObjectionType(stage="结转", name="续费犹豫", description="到期前家长对是否续费持观望态度", sort_order=7),
                ObjectionType(stage="结转", name="竞品对比", description="家长在多家机构之间比较，摇摆不定", sort_order=8),
                ObjectionType(stage="结转", name="价格敏感", description="家长认为课程价格偏高，希望优惠", sort_order=9),
                ObjectionType(stage="结转", name="长期价值疑虑", description="家长质疑编程学习的长期价值和必要性", sort_order=10),
            ]
            for item in defaults:
                db.add(item)
            db.commit()

        # Init sample scripts
        if db.query(Script).count() == 0:
            scripts = [
                Script(stage="结转", objection_type_id=9, emotion_tag="焦虑", content="家长您好，我完全理解您对投入的关注。我们最近刚好有一个老生专属回馈计划，如果您本周内确认续费，可以锁定当前的优惠价格，同时赠送2节专项提升课。", key_logic="利用限时优惠制造紧迫感，同时用赠课提升价值感", taboo="不要一上来就降价，也不要承诺无法兑现的长期折扣", upgrade_strategy="如果价格仍是障碍，可申请分期付款或赠送实物编程教具"),
                Script(stage="课中", objection_type_id=4, emotion_tag="抵触", content="家长您好，学习编程和学语言一样，有沉默期是正常的。我可以把{孩子姓名}最近3节课的代码作品和知识点掌握报告发给您，其实{孩子姓名}在逻辑结构上的进步已经非常明显了。", key_logic="用具体数据和作品替代主观感受，降低家长的焦虑", taboo="不要反驳家长的感受，也不要空口说'孩子很优秀'", upgrade_strategy="如果家长仍不认可，可安排一次1对1的学习成果展示课，由教学主管亲自沟通"),
            ]
            for s in scripts:
                db.add(s)
            db.commit()

        # Init pending review scripts for demo
        if db.query(Script).filter(Script.review_status == "pending").count() == 0:
            pending_scripts = [
                Script(stage="课前", objection_type_id=1, emotion_tag="平和", content="家长您好，孩子试听后的反馈其实很不错，只是可能需要一点时间消化。我可以把试听课的作品集发给您，您看一下孩子在课堂上的专注度和完成度，很多小朋友都是这样慢慢爱上编程的。", key_logic="用试听作品展示孩子兴趣，降低家长决策压力", taboo="不要催促家长立刻决定，也不要贬低孩子的兴趣", upgrade_strategy="如果家长仍犹豫，可赠送一次免费体验课或安排老学员家长分享", review_status="pending", is_active=False, submitter_id=1, submitter_name="张老师"),
                Script(stage="课中", objection_type_id=5, emotion_tag="焦虑", content="家长您好，{孩子姓名}最近出勤确实有些波动。我想了解一下是不是时间安排上有冲突？我们可以帮您调整到一个更合适的时段，保证学习连续性对编程思维培养非常关键。", key_logic="先共情了解原因，再提供解决方案（调时段），避免指责", taboo="不要直接批评家长不重视，也不要单纯强调缺课影响", upgrade_strategy="如果是时间冲突，协调排课；如果是兴趣问题，安排一次趣味项目课重燃兴趣", review_status="pending", is_active=False, submitter_id=1, submitter_name="张老师"),
            ]
            for s in pending_scripts:
                db.add(s)
            db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    try:
        yield
    finally:
        await ai_service.close()


app = FastAPI(
    title="异议处理话术系统",
    description="AI 辅助的少儿编程机构异议处理话术系统",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS 配置：生产环境应限制为具体域名
cors_origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()]
if not cors_origins:
    cors_origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get("/health")
def health_check():
    return {"status": "ok"}
