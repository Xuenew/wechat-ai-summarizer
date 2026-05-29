from database.database import SessionLocal
from database.models import ChatMessage, ChatSummary, ImageRecord
import time

def check_msg_exists(parent_msgid: str) -> bool:
    with SessionLocal() as db:
        return db.query(ChatMessage).filter(ChatMessage.parent_msgid == parent_msgid).first() is not None

def save_merged_messages_bulk(msg_list: list):
    with SessionLocal() as db:
        db.add_all(msg_list)
        db.commit()

def save_summary(parent_msgid, ai_summary, model_used):
    with SessionLocal() as db:
        if not db.query(ChatSummary).filter(ChatSummary.parent_msgid == parent_msgid).first():
            summary = ChatSummary(parent_msgid=parent_msgid, ai_summary=ai_summary, model_used=model_used)
            db.add(summary)
            db.commit()

def get_image_summary(media_id: str):
    """直接返回缓存的图片总结文字"""
    with SessionLocal() as db:
        record = db.query(ImageRecord).filter(ImageRecord.media_id == media_id).first()
        return record.image_summary if record else None

def save_image_summary(media_id: str, image_summary: str):
    with SessionLocal() as db:
        if not db.query(ImageRecord).filter(ImageRecord.media_id == media_id).first():
            img = ImageRecord(media_id=media_id, image_summary=image_summary, created_at=int(time.time()))
            db.add(img)
            db.commit()