from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class Duration(str, Enum):
    SHORT = "30s"
    MEDIUM = "60s"
    LONG = "3min"


class Tone(str, Enum):
    FRIENDLY = "亲切推荐"
    URGENT = "紧迫促单"
    PROFESSIONAL = "专业权威"
    CASUAL = "轻松随意"


class TemplateType(str, Enum):
    PAIN_REVERSE = "pain_reverse"
    PRICE_ANCHOR = "price_anchor"
    SCENE = "scene"
    TRUST = "trust"


class SubscriptionStatus(str, Enum):
    FREE = "free"
    PAID = "paid"
    PRO = "pro"


# --- Script Models ---

class ScriptGenerateRequest(BaseModel):
    template_type: TemplateType = Field(default=TemplateType.PAIN_REVERSE)
    product_name: str = Field(..., min_length=1, max_length=100)
    selling_points: str = Field(..., min_length=1, max_length=500)
    target_audience: str = Field(..., min_length=1, max_length=200)
    price: Optional[str] = Field(default=None, max_length=50)
    duration: Duration = Field(default=Duration.MEDIUM)
    tone: Tone = Field(default=Tone.FRIENDLY)


class ScriptVersion(BaseModel):
    version: str
    style: str
    content: str
    rating: int = Field(ge=0, le=100)
    tips: List[str]
    structure: str


class ScriptGenerateResponse(BaseModel):
    product_name: str
    template_type: str
    versions: List[ScriptVersion]
    generated_at: datetime


class ScriptAnalyzeRequest(BaseModel):
    script_text: str = Field(..., min_length=50, max_length=5000)


class TimelineItem(BaseModel):
    time_range: str
    purpose: str
    technique: str


class ScriptAnalyzeResponse(BaseModel):
    duration_estimate: str
    structure_type: str
    timeline: List[TimelineItem]
    reusable_template: str
    golden_phrases: List[str]
    suitable_categories: List[str]
    improvements: List[str]


class HotTopicRequest(BaseModel):
    hot_topic: str = Field(..., min_length=1, max_length=200)
    product_name: str = Field(..., min_length=1, max_length=100)
    selling_points: str = Field(..., min_length=1, max_length=500)
    target_audience: str = Field(..., min_length=1, max_length=200)


class HotTopicAngle(BaseModel):
    title: str
    logic: str
    script_framework: str
    engagement_estimate: str


class HotTopicResponse(BaseModel):
    hot_topic: str
    angles: List[HotTopicAngle]


# --- User & Auth Models ---

class UserRegisterRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)


class UserLoginRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)


class UserResponse(BaseModel):
    id: str
    username: str
    subscription_status: SubscriptionStatus
    daily_quota_used: int
    daily_quota_total: int
    daily_quota_reset_at: datetime
    created_at: datetime


class QuotaResponse(BaseModel):
    daily_quota_used: int
    daily_quota_total: int
    daily_quota_remaining: int
    daily_quota_reset_at: datetime
    subscription_status: SubscriptionStatus


# --- Payment Models ---

class SubscriptionPlan(str, Enum):
    MONTHLY = "monthly"
    YEARLY = "yearly"


class CreatePaymentRequest(BaseModel):
    plan: SubscriptionPlan


class PaymentResponse(BaseModel):
    order_id: str
    amount: int
    status: str
    created_at: datetime


class WeChatPayOrderResponse(BaseModel):
    appid: str
    partnerid: str
    prepayid: str
    package: str = "Sign=WXPay"
    noncestr: str
    timestamp: str
    sign: str


# --- Xiaohongshu Models ---

class XiaohongshuStyle(str, Enum):
    EMOTIONAL = "emotional"
    DRY_GOODS = "dry_goods"
    SUSPENSE = "suspense"


class XiaohongshuGenerateRequest(BaseModel):
    template_type: XiaohongshuStyle = Field(default=XiaohongshuStyle.EMOTIONAL)
    product_name: str = Field(..., min_length=1, max_length=100)
    selling_points: str = Field(..., min_length=1, max_length=500)
    target_audience: str = Field(..., min_length=1, max_length=200)
    price: Optional[str] = Field(default=None, max_length=50)
    style: str = Field(default="亲切分享")


class XiaohongshuTitleVersion(BaseModel):
    version: str
    style: str
    title: str
    hook_analysis: str


class XiaohongshuTag(BaseModel):
    tag: str
    category: str
    heat: str


class XiaohongshuImageSuggestion(BaseModel):
    image_number: int
    title: str
    description: str
    composition: str
    color_tone: str
    text_layout: str


class XiaohongshuGenerateResponse(BaseModel):
    product_name: str
    template_type: str
    titles: List[XiaohongshuTitleVersion]
    content: str
    tags: List[XiaohongshuTag]
    image_suggestions: List[XiaohongshuImageSuggestion]
    generated_at: datetime


# --- History Models ---

class ContentType(str, Enum):
    SCRIPT = "script"
    XIAOHONGSHU = "xiaohongshu"


class HistoryItem(BaseModel):
    id: str
    user_id: str
    content_type: ContentType
    title: str
    content_preview: str
    full_content: dict
    is_favorite: bool
    created_at: datetime


class ToggleFavoriteRequest(BaseModel):
    history_id: str


class ExportImageRequest(BaseModel):
    history_id: str
    export_type: str = Field(default="script", description="script or xiaohongshu")
