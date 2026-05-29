from sqlalchemy import Column, String, Integer, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class ChatMessage(Base):
    __tablename__ = 'chat_messages'
    id = Column(Integer, primary_key=True, autoincrement=True)
    parent_msgid = Column(String(64), index=True)
    open_kfid = Column(String(64))
    user_id = Column(String(64))
    sender_name = Column(String(64))
    content = Column(Text)
    send_time = Column(Integer)


class ChatSummary(Base):
    __tablename__ = 'chat_summaries'
    id = Column(Integer, primary_key=True, autoincrement=True)
    parent_msgid = Column(String(64), unique=True, index=True)
    ai_summary = Column(Text)
    model_used = Column(String(32))


class ImageRecord(Base):
    __tablename__ = 'image_records'
    id = Column(Integer, primary_key=True, autoincrement=True)
    media_id = Column(String(128), unique=True, index=True)
    image_summary = Column(Text, comment="AI视觉解析的文字内容")
    created_at = Column(Integer)