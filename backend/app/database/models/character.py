from sqlalchemy import Column, String, DateTime, Integer, Float, ForeignKey, Text as SQLText
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..connection import Base
import uuid

class Character(Base):
    __tablename__ = "characters"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    text_id = Column(String, ForeignKey("texts.id"), nullable=False)
    name = Column(String, nullable=False)
    aliases = Column(SQLText, nullable=True)  # JSON массив альтернативных имен
    mentions_count = Column(Integer, default=0)
    first_mention = Column(Integer, nullable=True)
    importance_score = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Связи с другими таблицами
    text = relationship("Text", back_populates="characters")
    analyses = relationship("CharacterAnalysis", back_populates="character", cascade="all, delete-orphan")
    quotes = relationship("Quote", back_populates="character", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Character(id={self.id}, name={self.name})>"

    def to_dict(self):
        """Преобразование модели в словарь для JSON ответов"""
        return {
            "id": self.id,
            "text_id": self.text_id,
            "name": self.name,
            "aliases": self.aliases,
            "mentions_count": self.mentions_count,
            "first_mention": self.first_mention,
            "importance_score": self.importance_score,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
