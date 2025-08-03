from sqlalchemy import Column, String, DateTime, Text as SQLText, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..connection import Base
import uuid

class Text(Base):
    __tablename__ = "texts"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    filename = Column(String, nullable=False)
    original_format = Column(String, nullable=False)  # txt, pdf, fb2, epub
    content = Column(SQLText, nullable=False)
    text_metadata = Column(SQLText, nullable=True)  # JSON строка
    nlp_result = Column(SQLText, nullable=True)  # JSON строка с результатами NLP
    processed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Связи с другими таблицами
    project = relationship("Project", back_populates="texts")
    characters = relationship("Character", back_populates="text", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Text(id={self.id}, filename={self.filename})>"

    def to_dict(self):
        """Преобразование модели в словарь для JSON ответов"""
        return {
            "id": self.id,
            "project_id": self.project_id,
            "filename": self.filename,
            "original_format": self.original_format,
            "content": self.content,
            "metadata": self.text_metadata,
            "processed_at": self.processed_at.isoformat() if self.processed_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def to_dict_without_content(self):
        """Преобразование модели в словарь без содержимого (для списков)"""
        result = self.to_dict()
        result.pop("content", None)  # Убираем содержимое для экономии трафика
        return result
