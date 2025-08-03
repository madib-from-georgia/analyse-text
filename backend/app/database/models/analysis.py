from sqlalchemy import Column, String, DateTime, Float, ForeignKey, Text as SQLText
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..connection import Base
import uuid

class CharacterAnalysis(Base):
    __tablename__ = "character_analyses"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    character_id = Column(String, ForeignKey("characters.id"), nullable=False)
    analysis_type = Column(String, nullable=False)  # physical, emotional, speech, etc.
    content = Column(SQLText, nullable=False)  # JSON результат анализа
    ai_service = Column(String, nullable=True)  # yandex_gpt, claude, gpt4
    confidence_score = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Связи с другими таблицами
    character = relationship("Character", back_populates="analyses")
    quotes = relationship("Quote", back_populates="analysis", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<CharacterAnalysis(id={self.id}, type={self.analysis_type})>"

    def to_dict(self):
        """Преобразование модели в словарь для JSON ответов"""
        return {
            "id": self.id,
            "character_id": self.character_id,
            "analysis_type": self.analysis_type,
            "content": self.content,
            "ai_service": self.ai_service,
            "confidence_score": self.confidence_score,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
