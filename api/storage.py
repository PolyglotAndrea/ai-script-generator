import secrets
from datetime import datetime
from typing import Dict, List, Optional

from models import ContentType, HistoryItem


# In-memory storage for user history and favorites
_history: Dict[str, dict] = {}


def _generate_id() -> str:
    return secrets.token_hex(12)


def save_history(
    user_id: str,
    content_type: ContentType,
    title: str,
    content_preview: str,
    full_content: dict,
) -> HistoryItem:
    """Save a generated content to user's history"""
    history_id = _generate_id()
    now = datetime.now()

    item = {
        "id": history_id,
        "user_id": user_id,
        "content_type": content_type,
        "title": title,
        "content_preview": content_preview[:200] + "..." if len(content_preview) > 200 else content_preview,
        "full_content": full_content,
        "is_favorite": False,
        "created_at": now,
    }

    _history[history_id] = item
    return _history_item_to_response(item)


def get_user_history(user_id: str, content_type: Optional[ContentType] = None) -> List[HistoryItem]:
    """Get user's history, optionally filtered by content type"""
    items = []
    for item in _history.values():
        if item["user_id"] == user_id:
            if content_type is None or item["content_type"] == content_type:
                items.append(_history_item_to_response(item))

    # Sort by created_at desc
    items.sort(key=lambda x: x.created_at, reverse=True)
    return items


def get_user_favorites(user_id: str) -> List[HistoryItem]:
    """Get user's favorite items"""
    items = []
    for item in _history.values():
        if item["user_id"] == user_id and item["is_favorite"]:
            items.append(_history_item_to_response(item))

    items.sort(key=lambda x: x.created_at, reverse=True)
    return items


def toggle_favorite(history_id: str, user_id: str) -> Optional[bool]:
    """Toggle favorite status. Returns new status or None if not found."""
    item = _history.get(history_id)
    if not item or item["user_id"] != user_id:
        return None

    item["is_favorite"] = not item["is_favorite"]
    return item["is_favorite"]


def get_history_item(history_id: str, user_id: str) -> Optional[dict]:
    """Get a specific history item"""
    item = _history.get(history_id)
    if not item or item["user_id"] != user_id:
        return None
    return item


def delete_history(history_id: str, user_id: str) -> bool:
    """Delete a history item"""
    item = _history.get(history_id)
    if not item or item["user_id"] != user_id:
        return False

    del _history[history_id]
    return True


def _history_item_to_response(item: dict) -> HistoryItem:
    return HistoryItem(
        id=item["id"],
        user_id=item["user_id"],
        content_type=item["content_type"],
        title=item["title"],
        content_preview=item["content_preview"],
        full_content=item["full_content"],
        is_favorite=item["is_favorite"],
        created_at=item["created_at"],
    )
