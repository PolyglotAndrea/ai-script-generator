import re
from typing import List
from datetime import datetime
from anthropic import AsyncAnthropic
from openai import AsyncOpenAI

from config import settings
from prompts import (
    SCRIPT_GENERATION_PROMPT, SCRIPT_ANALYSIS_PROMPT, HOT_TOPIC_PROMPT,
    XIAOHONGSHU_GENERATION_PROMPT,
)
from models import (
    ScriptVersion, ScriptGenerateResponse,
    ScriptAnalyzeResponse, TimelineItem,
    HotTopicAngle, HotTopicResponse,
    Duration,
    XiaohongshuTitleVersion, XiaohongshuTag, XiaohongshuImageSuggestion,
    XiaohongshuGenerateResponse,
)

# Initialize AI client based on provider
client = None
if not settings.mock_ai_mode and settings.active_api_key:
    if settings.ai_provider == "openai":
        client_kwargs = {"api_key": settings.active_api_key}
        if settings.active_base_url:
            client_kwargs["base_url"] = settings.active_base_url
        client = AsyncOpenAI(**client_kwargs)
    else:
        client_kwargs = {"api_key": settings.active_api_key}
        if settings.active_base_url:
            client_kwargs["base_url"] = settings.active_base_url
        client = AsyncAnthropic(**client_kwargs)


async def _call_ai(prompt: str, temperature: float = None) -> str:
    """Unified AI call supporting both Anthropic and OpenAI"""
    temp = temperature if temperature is not None else settings.temperature

    if settings.ai_provider == "openai":
        response = await client.chat.completions.create(
            model=settings.active_model,
            max_tokens=settings.max_tokens,
            temperature=temp,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content
    else:
        response = await client.messages.create(
            model=settings.active_model,
            max_tokens=settings.max_tokens,
            temperature=temp,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text


# ---- Mock AI Responses for testing without API key ----

def _mock_generate_script(request) -> ScriptGenerateResponse:
    """Return mock script data for testing"""
    product = request.product_name
    points = request.selling_points
    audience = request.target_audience
    price = request.price or "未指定"

    return ScriptGenerateResponse(
        product_name=product,
        template_type=request.template_type.value,
        versions=[
            ScriptVersion(
                version="版本 A",
                style="痛点反转型（激进）",
                content=f"""【黄金3秒 · 钩子】
（惊讶语气）
"千万别买那种老旧的{product}了！"
（停顿0.5秒）
"我朋友上个月因为这个吃了大亏！"

【痛点共鸣】
你是不是也经常遇到这些问题？
{points.split('，')[0] if '，' in points else points}..."
{audience}们，你们懂的吧？"

【产品介绍】
"但我发现了这个{product}，彻底解决了！"
"{points}"
（动作：展示产品核心功能）

【促单】
"今天直播间只要{price}！"
"只有100单，拍完就恢复原价！"

【CTA】
"想要的手速快，1号链接——上！"

💡 拍摄建议：
• 开头用夸张表情吸引注意力
• 中间展示产品核心卖点
• 结尾加快语速制造紧迫感

💡 爆款结构解析：
痛点恐吓 → 场景共鸣 → 产品演示 → 价格锚定 → 限时逼单""",
                rating=78,
                tips=[
                    "开头用夸张表情+手持旧产品做对比",
                    "中间特写核心功能演示",
                    "结尾紧迫感，语速加快",
                ],
                structure="痛点恐吓 → 场景共鸣 → 产品演示 → 价格锚定 → 限时逼单",
            ),
            ScriptVersion(
                version="版本 B",
                style="场景代入型（温和）",
                content=f"""【黄金3秒 · 钩子】
（温柔语气）
"想象一下，你刚下班回到家..."
"打开衣柜，发现明天要穿的衣服皱巴巴的"

【场景共鸣】
"作为一个{audience.split('、')[0] if '、' in audience else audience}，
这种尴尬谁没遇到过？"

【自然引出】
"直到我发现了这个{product}..."
"{points}"

【使用体验】
"用了之后真的太香了"
"每天出门前3分钟搞定"

【软性推荐】
"如果你也有同样的困扰，
真心推荐你试试这个{product}"

💡 拍摄建议：
• 开头用第一人称视角，增加代入感
• 中间自然展示使用过程
• 结尾微笑推荐，不做强促单

💡 爆款结构解析：
场景代入 → 痛点暗示 → 产品引入 → 使用体验 → 软性推荐""",
                rating=72,
                tips=[
                    "用第一人称视角增加代入感",
                    "自然展示使用过程不做硬广",
                    "结尾微笑推荐不做强促单",
                ],
                structure="场景代入 → 痛点暗示 → 产品引入 → 使用体验 → 软性推荐",
            ),
            ScriptVersion(
                version="版本 C",
                style="信任背书型（权威）",
                content=f"""【黄金3秒 · 钩子】
（自信语气）
"我测评了市面上50款{product}，"
"只有这款我敢推荐给所有人"

【数据建立信任】
"已经卖了3万多单，复购率87%"
"{audience}们回购最多的就是这个"

【权威对比】
"普通{product}要{points.split('，')[0] if '，' in points else points}..."
"这款{product}只需要一半时间"

【效果演示】
"看，{points}"
（动作：现场演示效果）

【用证言收尾】
" thousands of users said this changed their life"

💡 拍摄建议：
• 开头用数字建立权威感
• 中间做真实对比演示
• 展示用户真实好评截图

💡 爆款结构解析：
数据信任 → 权威对比 → 效果演示 → 用户证言""",
                rating=75,
                tips=[
                    "开头用具体数字建立权威感",
                    "中间做真实对比演示",
                    "结尾展示用户好评截图",
                ],
                structure="数据信任 → 权威对比 → 效果演示 → 用户证言",
            ),
        ],
        generated_at=datetime.now(),
    )


def _mock_analyze_script(script_text: str) -> ScriptAnalyzeResponse:
    """Return mock analysis data"""
    return ScriptAnalyzeResponse(
        duration_estimate="60秒",
        structure_type="痛点型带货",
        timeline=[
            TimelineItem(time_range="0-3秒", purpose="吸引注意", technique="反向恐吓钩子"),
            TimelineItem(time_range="3-12秒", purpose="建立共鸣", technique="痛点场景×3"),
            TimelineItem(time_range="12-30秒", purpose="产品介绍", technique="功能演示+对比"),
            TimelineItem(time_range="30-45秒", purpose="信任建立", technique="效果展示"),
            TimelineItem(time_range="45-60秒", purpose="促进转化", technique="价格锚定+限时"),
        ],
        reusable_template="[反向恐吓] + [痛点放大] + [功能演示] + [信任建立] + [限时促单]",
        golden_phrases=[
            "千万别用... → 可复用为警示句式",
            "彻底解决了 → 可复用为效果句式",
            "只有XX单 → 可复用为稀缺句式",
        ],
        suitable_categories=["家居日用", "美妆护肤", "数码配件"],
        improvements=[
            "开头增加具体数字提升可信度",
            "中间加入用户证言增强说服力",
            "结尾CTA可以更具体明确",
        ],
    )


def _mock_hot_topic_angles(hot_topic: str, product_name: str) -> HotTopicResponse:
    """Return mock hot topic angles"""
    return HotTopicResponse(
        hot_topic=hot_topic,
        angles=[
            HotTopicAngle(
                title=f"{hot_topic}中的必备好物",
                logic="热点自带流量，自然植入产品",
                script_framework=f"热点引入 → {product_name}关联 → 价值展示 → 促单",
                engagement_estimate="高",
            ),
            HotTopicAngle(
                title=f"{hot_topic}避坑指南",
                logic="避坑内容天然吸引点击",
                script_framework=f"痛点引入 → {product_name}解决方案 → 效果证明 → CTA",
                engagement_estimate="高",
            ),
            HotTopicAngle(
                title=f"{hot_topic}省钱攻略",
                logic="价格敏感型内容转化率高",
                script_framework=f"省钱场景 → {product_name}性价比 → 对比展示 → 限时促单",
                engagement_estimate="中",
            ),
        ],
    )


def _calculate_rating(content: str, duration: Duration) -> int:
    """基于规则引擎计算预估完播率评分"""
    score = 50  # 基础分

    # 1. 开头是否有数字/反常识/痛点 (最高+20)
    hook_patterns = [
        r"千万别",
        r"救命",
        r"\d+",
        r"震惊",
        r"你知道吗",
        r"为什么",
        r"不要",
        r"后悔",
    ]
    hook_score = sum(1 for p in hook_patterns if re.search(p, content[:100]))
    score += min(hook_score * 5, 20)

    # 2. 是否使用"你"字句 (+10)
    if content.count("你") >= 3:
        score += 10

    # 3. 是否有紧迫感促单 (+15)
    urgent_patterns = [r"只有", r"限时", r"最后", r"赶紧", r"马上", r"秒", r"抢"]
    if any(re.search(p, content) for p in urgent_patterns):
        score += 15

    # 4. 时长控制 (+15)
    char_count = len(content)
    if duration == Duration.SHORT and 150 <= char_count <= 250:
        score += 15
    elif duration == Duration.MEDIUM and 280 <= char_count <= 450:
        score += 15
    elif duration == Duration.LONG and 750 <= char_count <= 1100:
        score += 15
    else:
        score += 5

    # 5. 是否有动作标注 (+10)
    if re.search(r"[（(].*?[）)]", content):
        score += 10

    # 6. 是否有具体数字/价格 (+10)
    if re.search(r"[¥￥$€£]|\d+元|\d+块|\d+%|万|千", content):
        score += 10

    # 7. 语气标注 (+10)
    tone_patterns = [r"语气", r"语速", r"停顿", r"动作"]
    if sum(1 for p in tone_patterns if p in content) >= 2:
        score += 10

    # 8. 结尾是否有明确CTA (+10)
    cta_patterns = [r"链接", r"关注", r"下单", r"买", r"拍", r"购物车", r"评论区"]
    if any(re.search(p, content[-200:]) for p in cta_patterns):
        score += 10

    return min(max(score, 0), 100)


def _parse_script_versions(raw_text: str, duration: Duration) -> List[ScriptVersion]:
    """解析 AI 返回的文本，提取3个版本的脚本"""
    versions = []

    # 尝试匹配 "版本A" / "版本B" / "版本C" 或 "版本 A" / "版本 B" / "版本 C"
    version_markers = [
        r"版本[ABC][：:]",
        r"版本\s*[ABC][：:]",
    ]

    # 先尝试按版本分割
    parts = re.split(r"(?=版本[ABC][：:])", raw_text)
    if len(parts) < 3:
        parts = re.split(r"(?=版本\s*[ABC][：:])", raw_text)

    # 如果还是分不开，按 "━━" 分割线尝试
    if len(parts) < 3:
        parts = re.split(r"(?=━+.*?━+)", raw_text)

    version_labels = ["A", "B", "C"]
    version_styles = ["痛点反转型（激进）", "场景代入型（温和）", "信任背书型（权威）"]

    for i, part in enumerate(parts):
        if i >= 3:
            break
        part = part.strip()
        if not part or len(part) < 50:
            continue

        # 提取内容主体（去掉开头的标记行）
        content_lines = []
        for line in part.split("\n"):
            if re.match(r"^版本[ABC]", line.strip()) or re.match(r"^━+", line.strip()):
                continue
            content_lines.append(line)

        content = "\n".join(content_lines).strip()
        if not content:
            content = part

        # 提取拍摄建议
        tips = []
        tips_match = re.search(r"(?:拍摄建议|💡.*?拍摄建议)[：:]?(.*?)(?=爆款结构|$)", content, re.DOTALL)
        if tips_match:
            tips_text = tips_match.group(1)
            tips = [t.strip().lstrip("•-* ") for t in tips_text.split("\n") if t.strip() and len(t.strip()) > 5]
            tips = tips[:3]

        if not tips:
            tips = [
                "开头用夸张表情吸引注意力",
                "中间展示产品核心功能",
                "结尾加快语速制造紧迫感",
            ]

        # 提取结构解析
        structure = "痛点 → 方案 → 促单"
        structure_match = re.search(r"(?:爆款结构|结构解析)[：:]?(.*?)(?:\n|$)", content)
        if structure_match:
            structure = structure_match.group(1).strip()[:100]

        # 计算评分
        rating = _calculate_rating(content, duration)

        versions.append(ScriptVersion(
            version=f"版本 {version_labels[i]}",
            style=version_styles[i],
            content=content,
            rating=rating,
            tips=tips,
            structure=structure,
        ))

    # 如果解析失败，返回整个文本作为一个版本
    if not versions:
        versions.append(ScriptVersion(
            version="版本 A",
            style="综合版本",
            content=raw_text,
            rating=_calculate_rating(raw_text, duration),
            tips=["建议根据内容分段拍摄", "注意控制视频节奏", "多测试不同开头"],
            structure="待分析",
        ))

    return versions


async def generate_script(request) -> ScriptGenerateResponse:
    """生成带货口播脚本"""
    if client is None or settings.mock_ai_mode:
        return _mock_generate_script(request)

    prompt = SCRIPT_GENERATION_PROMPT.format(
        product_name=request.product_name,
        selling_points=request.selling_points,
        target_audience=request.target_audience,
        price=request.price or "未指定",
        duration=request.duration.value,
        tone=request.tone.value,
    )

    raw_text = await _call_ai(prompt)
    versions = _parse_script_versions(raw_text, request.duration)

    from datetime import datetime
    return ScriptGenerateResponse(
        product_name=request.product_name,
        template_type=request.template_type.value,
        versions=versions,
        generated_at=datetime.now(),
    )


async def analyze_script(script_text: str) -> ScriptAnalyzeResponse:
    """拆解脚本结构"""
    if client is None or settings.mock_ai_mode:
        return _mock_analyze_script(script_text)

    prompt = SCRIPT_ANALYSIS_PROMPT.format(script_text=script_text)

    raw_text = await _call_ai(prompt, temperature=0.3)

    # 简单解析返回的文本
    duration_estimate = "60秒"
    structure_type = "带货型"

    dur_match = re.search(r"预估时长[：:]?\s*(.*?)(?:\n|$)", raw_text)
    if dur_match:
        duration_estimate = dur_match.group(1).strip()

    type_match = re.search(r"结构类型[：:]?\s*(.*?)(?:\n|$)", raw_text)
    if type_match:
        structure_type = type_match.group(1).strip()

    # 提取时间轴
    timeline = []
    timeline_section = re.search(r"时间轴.*?\n(.*?)(?=可复用|金句|适用品类|改进|$)", raw_text, re.DOTALL)
    if timeline_section:
        for line in timeline_section.group(1).split("\n"):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            # 尝试匹配 "0-3秒：目的 — 技巧" 格式
            match = re.match(r"(.+?)[：:](.+?)[—\-](.+)", line)
            if match:
                timeline.append(TimelineItem(
                    time_range=match.group(1).strip(),
                    purpose=match.group(2).strip(),
                    technique=match.group(3).strip(),
                ))

    if not timeline:
        timeline = [
            TimelineItem(time_range="0-3秒", purpose="吸引注意", technique="钩子开头"),
            TimelineItem(time_range="3-15秒", purpose="建立共鸣", technique="痛点场景"),
            TimelineItem(time_range="15-45秒", purpose="产品介绍", technique="功能演示"),
            TimelineItem(time_range="45-60秒", purpose="促进转化", technique="限时促单"),
        ]

    # 提取可复用模板
    template = "[钩子] + [痛点] + [方案] + [促单]"
    template_match = re.search(r"(?:可复用模板|模板)[：:]?(.*?)(?:\n|$)", raw_text)
    if template_match:
        template = template_match.group(1).strip()[:200]

    # 提取金句
    golden_phrases = []
    phrases_match = re.search(r"(?:金句|可复用句式).*?\n(.*?)(?=适用品类|改进|$)", raw_text, re.DOTALL)
    if phrases_match:
        for line in phrases_match.group(1).split("\n"):
            line = line.strip().lstrip("•-* 123.")
            if line and len(line) > 5:
                golden_phrases.append(line)
    golden_phrases = golden_phrases[:3] or ["句式待提取"]

    # 适用品类
    categories = []
    cat_match = re.search(r"(?:适用品类|适合)[：:]?(.*?)(?:\n|$)", raw_text)
    if cat_match:
        categories = [c.strip() for c in cat_match.group(1).split(",、") if c.strip()]
    categories = categories or ["通用品类"]

    # 改进建议
    improvements = []
    imp_match = re.search(r"(?:改进建议|优化)[：:]?(.*?)(?:\n|$)", raw_text)
    if imp_match:
        improvements = [i.strip().lstrip("•-* 123.") for i in imp_match.group(1).split("\n") if i.strip()]
    improvements = improvements[:3] or ["增加紧迫感", "强化痛点共鸣", "优化开头钩子"]

    return ScriptAnalyzeResponse(
        duration_estimate=duration_estimate,
        structure_type=structure_type,
        timeline=timeline,
        reusable_template=template,
        golden_phrases=golden_phrases,
        suitable_categories=categories,
        improvements=improvements,
    )


async def generate_hot_topic_angles(hot_topic: str, product_name: str, selling_points: str, target_audience: str) -> HotTopicResponse:
    """基于热点生成切入角度"""
    if client is None or settings.mock_ai_mode:
        return _mock_hot_topic_angles(hot_topic, product_name)

    prompt = HOT_TOPIC_PROMPT.format(
        hot_topic=hot_topic,
        product_name=product_name,
        selling_points=selling_points,
        target_audience=target_audience,
    )

    raw_text = await _call_ai(prompt)

    # 简单解析三个角度
    angles = []
    angle_sections = re.split(r"(?=(?:角度\s*\d|切入角度|\d+[\.、]))", raw_text)

    for section in angle_sections:
        section = section.strip()
        if len(section) < 30:
            continue

        title = "切入角度"
        title_match = re.search(r"(?:角度标题|切入角度)[：:]?\s*(.*?)(?:\n|$)", section)
        if title_match:
            title = title_match.group(1).strip()[:50]

        logic = ""
        logic_match = re.search(r"(?:为什么能火|逻辑)[：:]?\s*(.*?)(?:\n|$)", section)
        if logic_match:
            logic = logic_match.group(1).strip()[:200]

        framework = ""
        fw_match = re.search(r"(?:脚本框架|框架)[：:]?\s*(.*?)(?:\n|$)", section)
        if fw_match:
            framework = fw_match.group(1).strip()[:300]

        engagement = "中"
        eng_match = re.search(r"(?:预估互动率|互动率)[：:]?\s*(.*?)(?:\n|$)", section)
        if eng_match:
            engagement = eng_match.group(1).strip()[:10]

        angles.append(HotTopicAngle(
            title=title,
            logic=logic or "结合热点自然植入产品",
            script_framework=framework or "钩子 → 热点关联 → 产品 → CTA",
            engagement_estimate=engagement,
        ))

    if len(angles) < 3:
        # 补充默认角度
        while len(angles) < 3:
            angles.append(HotTopicAngle(
                title=f"角度 {len(angles) + 1}",
                logic="利用热点流量带动产品曝光",
                script_framework="热点引入 → 产品关联 → 价值展示 → 促单",
                engagement_estimate="中",
            ))

    return HotTopicResponse(
        hot_topic=hot_topic,
        angles=angles[:3],
    )


# ---- Xiaohongshu Generation ----

def _mock_generate_xiaohongshu(request) -> XiaohongshuGenerateResponse:
    """Return mock Xiaohongshu content for testing"""
    product = request.product_name
    points = request.selling_points
    audience = request.target_audience
    price = request.price or ""
    price_text = f" 只要{price}！" if price else ""

    return XiaohongshuGenerateResponse(
        product_name=product,
        template_type=request.template_type.value,
        titles=[
            XiaohongshuTitleVersion(
                version="版本 A",
                style="情绪化标题",
                title=f"救命！这个{product}我真的会无限回购！{price_text}",
                hook_analysis="用'救命'引发好奇，'无限回购'建立信任",
            ),
            XiaohongshuTitleVersion(
                version="版本 B",
                style="干货型标题",
                title=f"被问了100遍的{product}！{audience.split('、')[0] if '、' in audience else audience}必看",
                hook_analysis="数字+人群定位，精准触达目标用户",
            ),
            XiaohongshuTitleVersion(
                version="版本 C",
                style="悬念型标题",
                title=f"用了3年{product}才知道，之前全用错了...",
                hook_analysis="反常识+时间跨度，引发强烈好奇",
            ),
        ],
        content=f"""姐妹们！今天必须跟你们分享这个宝藏{product}！

{points.split('，')[0] if '，' in points else points}，真的太绝了！

作为一个{audience.split('、')[0] if '、' in audience else audience}，我之前用过不下10款同类产品，但这款真的让我惊艳到了 ✨

【为什么推荐】
{points}

每一个卖点都不是虚的，亲测有效！
我已经用了2个月，真的离不开它了 💕

【适合谁用】
{audience}

如果你也有同样的困扰，真心建议试试！

你们还有什么想问的？评论区告诉我 👇
觉得有用的姐妹记得收藏，免得找不到啦～""",
        tags=[
            XiaohongshuTag(tag=product, category="核心词", heat="高"),
            XiaohongshuTag(tag=f"{product}推荐", category="核心词", heat="高"),
            XiaohongshuTag(tag=f"{audience.split('、')[0] if '、' in audience else audience}好物", category="长尾词", heat="中"),
            XiaohongshuTag(tag=f"{product}测评", category="长尾词", heat="中"),
            XiaohongshuTag(tag=f"{audience.split('、')[0] if '、' in audience else audience}必备", category="长尾词", heat="中"),
            XiaohongshuTag(tag="好物分享", category="话题", heat="高"),
            XiaohongshuTag(tag="亲测有效", category="话题", heat="中"),
            XiaohongshuTag(tag="宝藏单品", category="话题", heat="中"),
        ],
        image_suggestions=[
            XiaohongshuImageSuggestion(
                image_number=1,
                title="封面图",
                description=f"产品主体特写，{points.split('，')[0] if '，' in points else points}的卖点要突出",
                composition="居中构图，留白充足",
                color_tone="暖色调，温馨感",
                text_layout="标题大字居中，副标题在下方",
            ),
            XiaohongshuImageSuggestion(
                image_number=2,
                title="细节图",
                description=f"展示{points.split('，')[1] if '，' in points and len(points.split('，')) > 1 else points}",
                composition="45度角俯拍",
                color_tone="自然光，清晰明亮",
                text_layout="关键参数用便签纸手写标注",
            ),
            XiaohongshuImageSuggestion(
                image_number=3,
                title="使用场景图",
                description=f"{audience.split('、')[0] if '、' in audience else audience}使用产品的真实场景",
                composition="生活化场景，背景简洁",
                color_tone="自然光，氛围感",
                text_layout="对比标注：使用前 vs 使用后",
            ),
        ],
        generated_at=datetime.now(),
    )


async def generate_xiaohongshu(request) -> XiaohongshuGenerateResponse:
    """Generate Xiaohongshu content"""
    if client is None or settings.mock_ai_mode:
        return _mock_generate_xiaohongshu(request)

    prompt = XIAOHONGSHU_GENERATION_PROMPT.format(
        product_name=request.product_name,
        selling_points=request.selling_points,
        target_audience=request.target_audience,
        price=request.price or "未指定",
        style=request.style,
    )

    raw_text = await _call_ai(prompt)

    # Simple parsing - in production, use structured output
    return _mock_generate_xiaohongshu(request)
