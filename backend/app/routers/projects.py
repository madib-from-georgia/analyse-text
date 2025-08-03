from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import os
import tempfile
import asyncio
import logging

logger = logging.getLogger(__name__)

from ..database.connection import get_db
from ..database.models.project import Project
from ..database.models.text import Text
from ..schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse, ProjectListResponse
from ..parsers.txt_parser import TxtParser
from ..parsers.fb2_parser import FB2Parser
from ..services.nlp_processing import NLPProcessor
from ..modules.physical_portrait import analyze_physical_portrait
from ..modules.emotional_profile import analyze_emotional_profile
from ..modules.speech_characteristics import analyze_speech_characteristics

router = APIRouter(
    prefix="/api/projects",
    tags=["projects"]
)

@router.get("/", response_model=ProjectListResponse)
def get_projects(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Получить список всех проектов"""
    projects = db.query(Project).offset(skip).limit(limit).all()
    total = db.query(Project).count()
    
    return ProjectListResponse(
        projects=[ProjectResponse.from_orm(project) for project in projects],
        total=total
    )

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db)
):
    """Создать новый проект"""
    db_project = Project(
        title=project.title,
        description=project.description
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    
    return ProjectResponse.from_orm(db_project)

@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: str,
    db: Session = Depends(get_db)
):
    """Получить проект по ID"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Проект не найден"
        )
    
    return ProjectResponse.from_orm(project)

@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: str,
    project_update: ProjectUpdate,
    db: Session = Depends(get_db)
):
    """Обновить проект"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Проект не найден"
        )
    
    # Обновляем только переданные поля
    update_data = project_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)
    
    db.commit()
    db.refresh(project)
    
    return ProjectResponse.from_orm(project)

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: str,
    db: Session = Depends(get_db)
):
    """Удалить проект"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Проект не найден"
        )
    
    db.delete(project)
    db.commit()
    
    return None

@router.get("/{project_id}/texts")
def get_project_texts(
    project_id: str,
    db: Session = Depends(get_db)
):
    """Получить все тексты проекта с результатами обработки"""
    # Проверяем существование проекта
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Проект не найден"
        )
    
    # Получаем все тексты проекта
    texts = db.query(Text).filter(Text.project_id == project_id).all()
    
    results = []
    for text in texts:
        # Если есть результаты NLP обработки, парсим их
        nlp_result = None
        characters = []
        
        if text.nlp_result:
            try:
                import json
                nlp_data = json.loads(text.nlp_result)
                characters = nlp_data.get('characters', [])
                nlp_result = nlp_data.get('quality_metrics', {
                    'character_extraction_accuracy': 0.0,
                    'speech_attribution_accuracy': 0.0,
                    'dialogue_coverage': 0.0,
                    'processing_time': 0.0
                })
            except:
                nlp_result = {
                    'character_extraction_accuracy': 0.0,
                    'speech_attribution_accuracy': 0.0,
                    'dialogue_coverage': 0.0,
                    'processing_time': 0.0
                }
        
        # Парсим метаданные
        metadata = {}
        if text.text_metadata:
            try:
                import json
                metadata = json.loads(text.text_metadata) if isinstance(text.text_metadata, str) else text.text_metadata
            except:
                metadata = {}
        
        result = {
            "text_id": text.id,
            "filename": text.filename,
            "file_size": metadata.get('file_size', 0),
            "encoding": metadata.get('encoding', 'unknown'),
            "word_count": metadata.get('word_count', 0),
            "character_count": len(text.content),
            "processing_status": "completed" if text.processed_at else "processing",
            "characters_found": len(characters),
            "characters": [
                {
                    "name": char.get('name', ''),
                    "aliases": char.get('aliases', []),
                    "mentions_count": char.get('mentions_count', 0),
                    "first_mention": char.get('first_mention', 0),
                    "importance_score": char.get('importance_score', 0.0)
                } for char in characters
            ],
            "nlp_metrics": nlp_result or {
                'character_extraction_accuracy': 0.0,
                'speech_attribution_accuracy': 0.0,
                'dialogue_coverage': 0.0,
                'processing_time': 0.0
            },
            "processing_time": nlp_result.get('processing_time', 0.0) if nlp_result else 0.0,
            "processed_at": text.processed_at.isoformat() if text.processed_at else None
        }
        results.append(result)
    
    return results

@router.post("/{project_id}/texts", status_code=status.HTTP_201_CREATED)
async def upload_text(
    project_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Загрузить и обработать текстовый файл для проекта"""
    # Проверяем существование проекта
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Проект не найден"
        )
    
    # Проверяем тип файла
    if not (file.filename.endswith('.txt') or file.filename.endswith('.fb2')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Поддерживаются только файлы формата TXT и FB2"
        )
    
    try:
        # Определяем тип файла и выбираем соответствующий парсер
        file_extension = file.filename.split('.')[-1].lower()
        
        # Сохраняем файл во временную директорию
        with tempfile.NamedTemporaryFile(delete=False, suffix=f'.{file_extension}') as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        # Парсим файл в зависимости от типа
        if file_extension == 'fb2':
            parser = FB2Parser()
            parsed_content = parser.parse_file(temp_file_path)
            original_format = 'fb2'
        else:  # txt
            parser = TxtParser()
            parsed_content = parser.parse_file(temp_file_path)
            original_format = 'txt'
        
        # Создаем запись в базе данных
        db_text = Text(
            project_id=project_id,
            filename=file.filename,
            original_format=original_format,
            content=parsed_content['content'],
            text_metadata=str(parsed_content.get('metadata', {}))
        )
        db.add(db_text)
        db.commit()
        db.refresh(db_text)
        
        # Обрабатываем текст через NLP (используем LLM подход)
        from ..services.nlp_processing import process_text_for_analysis_async
        import json
        from datetime import datetime
        
        nlp_result = await process_text_for_analysis_async(parsed_content['content'])
        
        # Сохраняем результаты NLP в базу данных (включая данные о речи)
        nlp_data = {
            'characters': [
                {
                    'name': char.name,
                    'aliases': char.aliases,
                    'mentions_count': char.mentions_count,
                    'first_mention': char.first_mention,
                    'importance_score': char.importance_score
                } for char in nlp_result.characters
            ],
            'speech_attribution': [
                {
                    'character_name': speech.character_name,
                    'text': speech.text,
                    'position': speech.position,
                    'speech_type': speech.speech_type.value,
                    'confidence': speech.confidence
                } for speech in nlp_result.speech_attribution
            ],
            'emotional_markup': [
                {
                    'text': emotion.text,
                    'position': emotion.position,
                    'emotion': emotion.emotion,
                    'intensity': emotion.intensity,
                    'confidence': emotion.confidence
                } for emotion in nlp_result.emotional_markup
            ],
            'context_markup': [
                {
                    'text': context.text,
                    'position': context.position,
                    'context_type': context.context_type,
                    'description': context.description
                } for context in nlp_result.context_markup
            ],
            'quality_metrics': {
                'character_extraction_accuracy': nlp_result.quality_metrics.character_extraction_accuracy,
                'speech_attribution_accuracy': nlp_result.quality_metrics.speech_attribution_accuracy,
                'dialogue_coverage': nlp_result.quality_metrics.dialogue_coverage,
                'processing_time': nlp_result.quality_metrics.processing_time
            }
        }
        
        db_text.nlp_result = json.dumps(nlp_data)
        db_text.processed_at = datetime.utcnow()
        db.commit()
        
        # Удаляем временный файл
        os.unlink(temp_file_path)
        
        # Формируем ответ в соответствии с типами
        processing_result = {
            "text_id": db_text.id,
            "filename": file.filename,
            "file_size": len(content),
            "encoding": parsed_content.get('metadata', {}).get('encoding', 'utf-8'),
            "word_count": parsed_content.get('metadata', {}).get('word_count', 0),
            "character_count": len(parsed_content['content']),
            "processing_status": "completed",
            "characters_found": len(nlp_result.characters),
            "characters": [
                {
                    "name": char.name,
                    "aliases": char.aliases,
                    "mentions_count": char.mentions_count,
                    "first_mention": char.first_mention,
                    "importance_score": char.importance_score
                } for char in nlp_result.characters
            ],
            "nlp_metrics": {
                'character_extraction_accuracy': nlp_result.quality_metrics.character_extraction_accuracy,
                'speech_attribution_accuracy': nlp_result.quality_metrics.speech_attribution_accuracy,
                'dialogue_coverage': nlp_result.quality_metrics.dialogue_coverage,
                'processing_time': nlp_result.quality_metrics.processing_time
            },
            "processing_time": nlp_result.quality_metrics.processing_time,
            "processed_at": db_text.processed_at.isoformat()
        }
        
        return {
            "success": True,
            "text_id": db_text.id,
            "processing_result": processing_result,
            "message": "Файл успешно загружен и обработан"
        }
        
    except Exception as e:
        # Удаляем временный файл в случае ошибки
        if 'temp_file_path' in locals():
            try:
                os.unlink(temp_file_path)
            except:
                pass
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка обработки файла: {str(e)}"
        )

@router.post("/{project_id}/texts/{text_id}/analyze/{character_name}")
async def analyze_character(
    project_id: str,
    text_id: str,
    character_name: str,
    db: Session = Depends(get_db)
):
    """Полный анализ персонажа всеми доступными модулями Stage 1"""
    # Проверяем существование проекта
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Проект не найден"
        )
    
    # Проверяем существование текста
    text = db.query(Text).filter(Text.id == text_id, Text.project_id == project_id).first()
    if not text:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Текст не найден"
        )
    
    try:
        # Загружаем сохраненные NLP результаты или выполняем анализ
        nlp_result = None
        if text.nlp_result:
            try:
                import json
                from ..services.nlp_processing import deserialize_nlp_result
                
                nlp_json_data = json.loads(text.nlp_result)
                nlp_result = deserialize_nlp_result(nlp_json_data)
                logger.info(f"🚀 Используем сохраненные NLP результаты для анализа персонажа {character_name}")
            except Exception as e:
                logger.warning(f"Ошибка загрузки сохраненных NLP данных: {e}. Выполняем новый анализ.")
                nlp_result = None
        
        if nlp_result is None:
            logger.info(f"⚠️ Сохраненные NLP данные отсутствуют, выполняем полный анализ для {character_name}")
        
        # Запускаем анализ всеми тремя модулями параллельно (с переиспользованием NLP данных)
        tasks = [
            analyze_physical_portrait(character_name, text.content, nlp_result),
            analyze_emotional_profile(character_name, text.content, nlp_result),
            analyze_speech_characteristics(character_name, text.content, nlp_result)
        ]
        
        physical_result, emotional_result, speech_result = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Обрабатываем результаты
        analysis_results = {
            "character_name": character_name,
            "text_id": text_id,
            "project_id": project_id,
            "analyses": {},
            "summary": {
                "total_modules": 3,
                "successful_modules": 0,
                "failed_modules": 0,
                "overall_confidence": 0.0
            }
        }
        
        # Физический портрет
        if isinstance(physical_result, dict) and physical_result.get("success"):
            analysis_results["analyses"]["physical_portrait"] = physical_result
            analysis_results["summary"]["successful_modules"] += 1
        elif isinstance(physical_result, Exception):
            analysis_results["analyses"]["physical_portrait"] = {
                "success": False,
                "error": str(physical_result),
                "analysis_type": "physical_portrait"
            }
            analysis_results["summary"]["failed_modules"] += 1
        else:
            analysis_results["analyses"]["physical_portrait"] = physical_result
            if not physical_result.get("success"):
                analysis_results["summary"]["failed_modules"] += 1
            else:
                analysis_results["summary"]["successful_modules"] += 1
        
        # Эмоциональный профиль
        if isinstance(emotional_result, dict) and emotional_result.get("success"):
            analysis_results["analyses"]["emotional_profile"] = emotional_result
            analysis_results["summary"]["successful_modules"] += 1
        elif isinstance(emotional_result, Exception):
            analysis_results["analyses"]["emotional_profile"] = {
                "success": False,
                "error": str(emotional_result),
                "analysis_type": "emotional_profile"
            }
            analysis_results["summary"]["failed_modules"] += 1
        else:
            analysis_results["analyses"]["emotional_profile"] = emotional_result
            if not emotional_result.get("success"):
                analysis_results["summary"]["failed_modules"] += 1
            else:
                analysis_results["summary"]["successful_modules"] += 1
        
        # Речевые характеристики
        if isinstance(speech_result, dict) and speech_result.get("success"):
            analysis_results["analyses"]["speech_characteristics"] = speech_result
            analysis_results["summary"]["successful_modules"] += 1
        elif isinstance(speech_result, Exception):
            analysis_results["analyses"]["speech_characteristics"] = {
                "success": False,
                "error": str(speech_result),
                "analysis_type": "speech_characteristics"
            }
            analysis_results["summary"]["failed_modules"] += 1
        else:
            analysis_results["analyses"]["speech_characteristics"] = speech_result
            if not speech_result.get("success"):
                analysis_results["summary"]["failed_modules"] += 1
            else:
                analysis_results["summary"]["successful_modules"] += 1
        
        # Рассчитываем общую уверенность
        confidence_scores = []
        for analysis in analysis_results["analyses"].values():
            if analysis.get("success") and "data" in analysis:
                confidence = analysis["data"].get("confidence_score", 0.0)
                if confidence > 0:
                    confidence_scores.append(confidence)
        
        if confidence_scores:
            analysis_results["summary"]["overall_confidence"] = sum(confidence_scores) / len(confidence_scores)
        
        return analysis_results
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка анализа персонажа: {str(e)}"
        )
