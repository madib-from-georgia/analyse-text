from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text as SQLText
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..connection import Base
import uuid

class Quote(Base):
    __tablename__ = "quotes"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    character_id = Column(String, ForeignKey("characters.id"), nullable=False)
    text = Column(SQLText, nullable=False)
    context = Column(SQLText, nullable=True)
    position = Column(Integer, nullable=True)  # позиция в тексте
    quote_type = Column(String, nullable=True)  # self_description, others_about, actions
    analysis_id = Column(String, ForeignKey("character_analyses.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Связи с другими таблицами
    character = relationship("Character", back_populates="quotes")
    analysis = relationship("CharacterAnalysis", back_populates="quotes")

    def __repr__(self):
        return f"<Quote(id={self.id}, type={self.quote_type})>"

    def to_dict(self):
        """Преобразование модели в словарь для JSON ответов"""
        return {
            "id": self.id,
            "character_id": self.character_id,
            "text": self.text,
            "context": self.context,
            "position": self.position,
            "quote_type": self.quote_type,
            "analysis_id": self.analysis_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
