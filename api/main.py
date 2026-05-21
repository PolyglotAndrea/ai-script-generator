from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from config import settings
from models import (
    ScriptGenerateRequest, ScriptGenerateResponse,
    ScriptAnalyzeRequest, ScriptAnalyzeResponse,
    HotTopicRequest, HotTopicResponse,
    UserRegisterRequest, UserLoginRequest, UserResponse, QuotaResponse,
    CreatePaymentRequest, PaymentResponse,
    XiaohongshuGenerateRequest, XiaohongshuGenerateResponse,
    ContentType, HistoryItem, ToggleFavoriteRequest,
)
from ai_service import generate_script, analyze_script, generate_hot_topic_angles, generate_xiaohongshu
from auth import (
    register_user, login_user, get_current_user, get_quota_info,
    consume_quota, upgrade_subscription, get_user_by_token,
)
from payment_service import (
    create_order, get_order, get_user_orders, mark_order_paid,
    create_wechat_pay_params, verify_payment_callback, get_plan_list,
)
from storage import save_history, get_user_history, get_user_favorites, toggle_favorite, delete_history
from prompts import TEMPLATE_DESCRIPTIONS, XIAOHONGSHU_TEMPLATE_DESCRIPTIONS


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 AI Script Generator API starting...")
    print(f"   Mock AI Mode: {settings.mock_ai_mode}")
    print(f"   Free Quota: {settings.free_daily_quota}/day")
    print(f"   Paid Quota: {settings.paid_daily_quota}/day")
    yield
    print("👋 API shutting down...")


app = FastAPI(
    title="AI Script Generator API",
    description="Phase 1 MVP - 短视频口播脚本生成",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS - 允许前端访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def get_auth_token(x_token: str = Header(None)) -> str:
    """Dependency to get auth token from header"""
    if not x_token:
        raise HTTPException(status_code=401, detail="缺少认证令牌")
    return x_token


# ---- Public Endpoints ----

@app.get("/")
async def root():
    return {
        "message": "AI Script Generator API",
        "version": "0.1.0",
        "phase": "Phase 1 - 短视频口播脚本",
        "mock_mode": settings.mock_ai_mode,
    }


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/templates")
async def list_templates():
    """获取所有可用的脚本模板"""
    return {
        "templates": [
            {"id": key, **value}
            for key, value in TEMPLATE_DESCRIPTIONS.items()
        ]
    }


@app.get("/xiaohongshu/templates")
async def list_xiaohongshu_templates():
    """获取小红书图文模板"""
    return {
        "templates": [
            {"id": key, **value}
            for key, value in XIAOHONGSHU_TEMPLATE_DESCRIPTIONS.items()
        ]
    }


@app.get("/plans")
async def list_subscription_plans():
    """获取订阅计划列表"""
    return {"plans": get_plan_list()}


# ---- Auth Endpoints ----

@app.post("/auth/register", response_model=UserResponse)
async def register(request: UserRegisterRequest):
    """用户注册"""
    user = register_user(request.username, request.password)
    if not user:
        raise HTTPException(status_code=400, detail="用户名已存在")
    return user


@app.post("/auth/login")
async def login(request: UserLoginRequest):
    """用户登录"""
    token = login_user(request.username, request.password)
    if not token:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    return {"token": token, "message": "登录成功"}


@app.get("/auth/me", response_model=UserResponse)
async def get_me(token: str = Depends(get_auth_token)):
    """获取当前用户信息"""
    user = get_current_user(token)
    if not user:
        raise HTTPException(status_code=401, detail="无效的认证令牌")
    return user


@app.get("/auth/quota", response_model=QuotaResponse)
async def get_user_quota(token: str = Depends(get_auth_token)):
    """获取用户配额信息"""
    quota = get_quota_info(token)
    if not quota:
        raise HTTPException(status_code=401, detail="无效的认证令牌")
    return quota


# ---- Script Endpoints (with quota check) ----

@app.post("/scripts/generate", response_model=ScriptGenerateResponse)
async def create_script(
    request: ScriptGenerateRequest,
    token: str = Depends(get_auth_token),
):
    """生成带货口播脚本（消耗配额）"""
    # Check quota
    if not consume_quota(token):
        raise HTTPException(
            status_code=429,
            detail="今日配额已用完，请升级会员或明日再来",
        )

    try:
        result = await generate_script(request)
        # Save to history
        user = get_user_by_token(token)
        if user:
            save_history(
                user_id=user["id"],
                content_type=ContentType.SCRIPT,
                title=f"{request.product_name} - 口播脚本",
                content_preview=result.versions[0].content[:100] if result.versions else "",
                full_content=result.model_dump(),
            )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")


@app.post("/scripts/analyze", response_model=ScriptAnalyzeResponse)
async def analyze_script_endpoint(
    request: ScriptAnalyzeRequest,
    token: str = Depends(get_auth_token),
):
    """拆解脚本结构（消耗配额）"""
    if not consume_quota(token):
        raise HTTPException(
            status_code=429,
            detail="今日配额已用完，请升级会员或明日再来",
        )

    try:
        result = await analyze_script(request.script_text)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@app.post("/hot-topics/angles", response_model=HotTopicResponse)
async def create_hot_topic_angles_endpoint(
    request: HotTopicRequest,
    token: str = Depends(get_auth_token),
):
    """基于热点生成切入角度（消耗配额）"""
    if not consume_quota(token):
        raise HTTPException(
            status_code=429,
            detail="今日配额已用完，请升级会员或明日再来",
        )

    try:
        result = await generate_hot_topic_angles(
            hot_topic=request.hot_topic,
            product_name=request.product_name,
            selling_points=request.selling_points,
            target_audience=request.target_audience,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")


# ---- Xiaohongshu Endpoints ----

@app.post("/xiaohongshu/generate", response_model=XiaohongshuGenerateResponse)
async def create_xiaohongshu(
    request: XiaohongshuGenerateRequest,
    token: str = Depends(get_auth_token),
):
    """生成小红书图文内容（消耗配额）"""
    if not consume_quota(token):
        raise HTTPException(
            status_code=429,
            detail="今日配额已用完，请升级会员或明日再来",
        )

    try:
        result = await generate_xiaohongshu(request)
        # Save to history
        user = get_user_by_token(token)
        if user:
            save_history(
                user_id=user["id"],
                content_type=ContentType.XIAOHONGSHU,
                title=f"{request.product_name} - 小红书图文",
                content_preview=result.content[:100] if result.content else "",
                full_content=result.model_dump(),
            )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")


# ---- History Endpoints ----

@app.get("/history")
async def list_history(
    content_type: str = None,
    token: str = Depends(get_auth_token),
):
    """获取用户历史记录"""
    user = get_user_by_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="无效的认证令牌")

    ct = ContentType(content_type) if content_type else None
    items = get_user_history(user["id"], ct)
    return {"items": items}


@app.get("/history/favorites")
async def list_favorites(token: str = Depends(get_auth_token)):
    """获取用户收藏"""
    user = get_user_by_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="无效的认证令牌")

    items = get_user_favorites(user["id"])
    return {"items": items}


@app.post("/history/favorite")
async def favorite_toggle(
    request: ToggleFavoriteRequest,
    token: str = Depends(get_auth_token),
):
    """切换收藏状态"""
    user = get_user_by_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="无效的认证令牌")

    result = toggle_favorite(request.history_id, user["id"])
    if result is None:
        raise HTTPException(status_code=404, detail="记录不存在")

    return {"is_favorite": result}


@app.delete("/history/{history_id}")
async def remove_history(
    history_id: str,
    token: str = Depends(get_auth_token),
):
    """删除历史记录"""
    user = get_user_by_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="无效的认证令牌")

    if delete_history(history_id, user["id"]):
        return {"message": "删除成功"}
    raise HTTPException(status_code=404, detail="记录不存在")


# ---- Payment Endpoints ----

@app.post("/payments/create")
async def create_payment(
    request: CreatePaymentRequest,
    token: str = Depends(get_auth_token),
):
    """创建支付订单"""
    from auth import get_user_by_token

    user = get_user_by_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="无效的认证令牌")

    order = create_order(user["id"], request.plan.value)
    if not order:
        raise HTTPException(status_code=400, detail="无效的订阅计划")

    # Create WeChat Pay params (if configured)
    pay_params = create_wechat_pay_params(order["order_id"])

    return {
        "order_id": order["order_id"],
        "amount": order["amount"],
        "amount_yuan": order["amount"] / 100,
        "status": order["status"],
        "wechat_pay_params": pay_params,
    }


@app.post("/payments/notify")
async def payment_notify(data: dict):
    """微信支付回调通知"""
    if not verify_payment_callback(data.copy()):
        raise HTTPException(status_code=400, detail="签名验证失败")

    order_id = data.get("out_trade_no")
    transaction_id = data.get("transaction_id")

    if not order_id:
        raise HTTPException(status_code=400, detail="缺少订单号")

    # Mark order as paid
    if mark_order_paid(order_id, transaction_id or "mock_txn"):
        # Upgrade user subscription
        order = get_order(order_id)
        if order:
            from datetime import datetime, timedelta
            from auth import _tokens, _users

            user_id = order["user_id"]
            plan_id = order["plan_id"]

            # Find token for user
            user_token = None
            for t, uid in _tokens.items():
                if uid == user_id:
                    user_token = t
                    break

            if user_token:
                duration_days = 30 if plan_id == "monthly" else 365
                expires_at = datetime.now() + timedelta(days=duration_days)
                upgrade_subscription(user_token, plan_id, expires_at)

    return {"return_code": "SUCCESS", "return_msg": "OK"}


from fastapi import Query

@app.post("/payments/mock-pay")
async def mock_pay(
    order_id: str = Query(..., description="订单ID"),
    token: str = Depends(get_auth_token),
):
    """Mock payment for testing (skips real WeChat Pay)"""
    from datetime import datetime, timedelta
    from auth import _tokens, _users

    order = get_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")

    # Mark as paid
    mark_order_paid(order_id, "mock_transaction_id")

    # Upgrade subscription
    user = get_user_by_token(token)
    if not user or user["id"] != order["user_id"]:
        raise HTTPException(status_code=403, detail="无权操作此订单")

    plan_id = order["plan_id"]
    duration_days = 30 if plan_id == "monthly" else 365
    expires_at = datetime.now() + timedelta(days=duration_days)
    upgrade_subscription(token, plan_id, expires_at)

    return {
        "message": "支付成功（Mock）",
        "order_id": order_id,
        "plan": plan_id,
        "expires_at": expires_at.isoformat(),
    }


@app.get("/payments/orders")
async def list_orders(token: str = Depends(get_auth_token)):
    """获取用户订单列表"""
    from auth import get_user_by_token

    user = get_user_by_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="无效的认证令牌")

    orders = get_user_orders(user["id"])
    return {"orders": orders}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
