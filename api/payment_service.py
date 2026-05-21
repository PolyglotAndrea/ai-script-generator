import secrets
import hashlib
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, List

from config import settings


# In-memory payment storage
_orders: Dict[str, dict] = {}


class PaymentPlan:
    MONTHLY = {
        "id": "monthly",
        "name": "月度会员",
        "price": 4900,  # cents (¥49)
        "duration_days": 30,
        "description": "30条脚本/天 + 脚本拆解 + 热点推送",
    }
    YEARLY = {
        "id": "yearly",
        "name": "年度会员",
        "price": 29900,  # cents (¥299)
        "duration_days": 365,
        "description": "无限脚本生成 + 全部功能 + 优先支持",
    }


PLANS = {
    "monthly": PaymentPlan.MONTHLY,
    "yearly": PaymentPlan.YEARLY,
}


def _generate_order_id() -> str:
    """Generate unique order ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_str = secrets.token_hex(4)
    return f"ORD{timestamp}{random_str.upper()}"


def _generate_nonce_str() -> str:
    return secrets.token_hex(16)


def _create_sign(params: dict, api_key: str) -> str:
    """Create WeChat Pay signature"""
    sorted_params = sorted(params.items())
    string_a = "&".join(f"{k}={v}" for k, v in sorted_params if v)
    string_sign_temp = f"{string_a}&key={api_key}"
    return hashlib.md5(string_sign_temp.encode()).hexdigest().upper()


def create_order(user_id: str, plan_id: str) -> Optional[dict]:
    """Create a payment order"""
    plan = PLANS.get(plan_id)
    if not plan:
        return None

    order_id = _generate_order_id()
    now = datetime.now()

    order = {
        "order_id": order_id,
        "user_id": user_id,
        "plan_id": plan_id,
        "plan_name": plan["name"],
        "amount": plan["price"],
        "status": "pending",  # pending, paid, cancelled
        "created_at": now,
        "paid_at": None,
        "transaction_id": None,
    }

    _orders[order_id] = order
    return order


def get_order(order_id: str) -> Optional[dict]:
    return _orders.get(order_id)


def get_user_orders(user_id: str) -> List[dict]:
    return [o for o in _orders.values() if o["user_id"] == user_id]


def mark_order_paid(order_id: str, transaction_id: str) -> bool:
    """Mark order as paid"""
    order = _orders.get(order_id)
    if not order:
        return False

    order["status"] = "paid"
    order["paid_at"] = datetime.now()
    order["transaction_id"] = transaction_id
    return True


def create_wechat_pay_params(order_id: str) -> Optional[dict]:
    """
    Create WeChat Pay JSAPI parameters.
    NOTE: This is a simplified implementation.
    In production, you should use WeChat Pay SDK and proper API calls.
    """
    if not all([settings.wechat_appid, settings.wechat_mchid, settings.wechat_api_key]):
        return None

    order = _orders.get(order_id)
    if not order:
        return None

    nonce_str = _generate_nonce_str()
    timestamp = str(int(time.time()))

    # Prepate prepay parameters
    prepay_params = {
        "appid": settings.wechat_appid,
        "mch_id": settings.wechat_mchid,
        "nonce_str": nonce_str,
        "body": f"AI脚本生成器 - {order['plan_name']}",
        "out_trade_no": order_id,
        "total_fee": order["amount"],
        "spbill_create_ip": "127.0.0.1",
        "notify_url": "https://your-domain.com/api/payments/notify",
        "trade_type": "JSAPI",
        "openid": "",  # Should be filled with user's WeChat openid
    }

    prepay_params["sign"] = _create_sign(prepay_params, settings.wechat_api_key)

    # Return frontend payment parameters
    # In real implementation, this should call WeChat unifiedorder API first
    pay_params = {
        "appid": settings.wechat_appid,
        "partnerid": settings.wechat_mchid,
        "prepayid": f"wx{secrets.token_hex(16)}",  # Mock prepayid
        "package": "Sign=WXPay",
        "noncestr": nonce_str,
        "timestamp": timestamp,
        "sign": _create_sign(
            {
                "appid": settings.wechat_appid,
                "partnerid": settings.wechat_mchid,
                "prepayid": f"wx{secrets.token_hex(16)}",
                "package": "Sign=WXPay",
                "noncestr": nonce_str,
                "timestamp": timestamp,
            },
            settings.wechat_api_key,
        ),
    }

    return pay_params


def verify_payment_callback(data: dict) -> bool:
    """Verify WeChat Pay callback signature"""
    received_sign = data.pop("sign", "")
    expected_sign = _create_sign(data, settings.wechat_api_key)
    return received_sign == expected_sign


def get_plan_list() -> List[dict]:
    """Get available subscription plans"""
    return [
        {
            "id": plan["id"],
            "name": plan["name"],
            "price": plan["price"],
            "price_yuan": plan["price"] / 100,
            "duration_days": plan["duration_days"],
            "description": plan["description"],
        }
        for plan in PLANS.values()
    ]
