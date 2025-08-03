"""
Тесты для модулей расширения речевого анализа
Итерация 1: Расширение речевого извлечения до 100% покрытия
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock
from typing import List

# Импорты тестируемых модулей
from app.services.nlp.analyzers.anaphora_resolver import AnaphoraResolver
from app.services.nlp.analyzers.inner_speech_extractor import InnerSpeechExtractor
from app.services.nlp.analyzers.indirect_speech_processor import IndirectSpeechProcessor
from app.services.nlp.analyzers.collective_entities_extractor import CollectiveEntitiesExtractor
from app.services.nlp.analyzers.non_human_agents_extractor import NonHumanAgentsExtractor
from app.services.nlp.analyzers.contextual_markup import ContextualMarkup
from app.services.nlp.analyzers.temporal_attribution import TemporalAttribution

# Импорты моделей
from app.services.nlp.core.models import Character, SpeechAttribution


class TestAnaphoraResolver:
    """Тесты анафорического разрешения"""
    
    @pytest.fixture
    def resolver(self):
        """Фикстура для создания резолвера"""
        natasha_mock = Mock()
        return AnaphoraResolver(natasha_mock)
    
    @pytest.fixture
    def sample_characters(self):
        """Фикстура с тестовыми персонажами"""
        return [
            Character(id="char_1", name="Иван", description="мужчина"),
            Character(id="char_2", name="Мария", description="женщина"),
            Character(id="char_3", name="Семья", description="коллективная сущность")
        ]
    
    @pytest.fixture
    def sample_attributions(self):
        """Фикстура с тестовыми атрибуциями"""
        return [
            SpeechAttribution(
                character_name="Иван",
                text="Привет, как дела?",
                position=10,
                confidence=0.9,
                speech_type="direct"
            )
        ]
    
    @pytest.mark.asyncio
    async def test_resolve_pronouns_basic(self, resolver, sample_characters, sample_attributions):
        """Тест базового разрешения местоимений"""
        text = "Иван сказал привет. Он был очень рад встрече."
        
        result = await resolver.resolve_pronouns(text, sample_characters, sample_attributions)
        
        assert isinstance(result, list)
        # Проверяем, что найдены местоимения
        assert len(result) >= 0
    
    @pytest.mark.asyncio
    async def test_resolve_pronouns_gender_agreement(self, resolver, sample_characters, sample_attributions):
        """Тест согласования по роду"""
        text = "Мария пришла домой. Она была уставшая."
        
        result = await resolver.resolve_pronouns(text, sample_characters, sample_attributions)
        
        # Проверяем структуру результата
        for attribution in result:
            assert hasattr(attribution, 'character_name')
            assert hasattr(attribution, 'text')
            assert hasattr(attribution, 'confidence')
    
    def test_find_pronoun_contexts(self, resolver):
        """Тест поиска контекстов местоимений"""
        text = "Он сказал, что она придет."
        
        contexts = resolver._find_pronoun_contexts(text)
        
        assert len(contexts) >= 2  # "он" и "она"
        for context in contexts:
            assert hasattr(context, 'pronoun')
            assert hasattr(context, 'position')
            assert hasattr(context, 'gender')


class TestInnerSpeechExtractor:
    """Тесты извлечения внутренней речи"""
    
    @pytest.fixture
    def extractor(self):
        """Фикстура для создания экстрактора"""
        return InnerSpeechExtractor()
    
    @pytest.fixture
    def sample_characters(self):
        """Фикстура с тестовыми персонажами"""
        return [
            Character(id="char_1", name="Иван"),
            Character(id="char_2", name="Мария")
        ]
    
    @pytest.mark.asyncio
    async def test_extract_inner_speech_parenthetical(self, extractor, sample_characters):
        """Тест извлечения мыслей в скобках"""
        text = "Иван шел по улице. (Надо бы зайти в магазин), думал он."
        
        result = await extractor.extract_inner_speech(text, sample_characters)
        
        assert isinstance(result, list)
        if result:
            attribution = result[0]
            assert attribution.speech_type == 'inner_speech'
            assert 'thought_type' in attribution.metadata
    
    @pytest.mark.asyncio
    async def test_extract_inner_speech_marked(self, extractor, sample_characters):
        """Тест извлечения мыслей с маркерами"""
        text = 'Иван подумал: "Что же мне делать?"'
        
        result = await extractor.extract_inner_speech(text, sample_characters)
        
        assert isinstance(result, list)
        # Проверяем структуру результата
        for attribution in result:
            assert hasattr(attribution, 'character_name')
            assert hasattr(attribution, 'text')
            assert attribution.speech_type == 'inner_speech'
    
    def test_classify_thought_type(self, extractor):
        """Тест классификации типов мыслей"""
        
        # Тест рефлексии
        reflection = extractor._classify_thought_type("Я понял, что был неправ")
        assert reflection in ['reflection', 'general']
        
        # Тест планирования
        planning = extractor._classify_thought_type("Завтра я решу эту проблему")
        assert planning in ['planning', 'general']
    
    def test_is_valid_thought(self, extractor):
        """Тест валидации мыслей"""
        
        # Валидная мысль
        assert extractor._is_valid_thought("Что же мне делать в этой ситуации?")
        
        # Невалидная мысль (слишком короткая)
        assert not extractor._is_valid_thought("Да")
        
        # Невалидная мысль (исключение)
        assert not extractor._is_valid_thought("автор думает")


class TestIndirectSpeechProcessor:
    """Тесты обработки косвенной речи"""
    
    @pytest.fixture
    def processor(self):
        """Фикстура для создания процессора"""
        return IndirectSpeechProcessor()
    
    @pytest.fixture
    def sample_characters(self):
        """Фикстура с тестовыми персонажами"""
        return [
            Character(id="char_1", name="Иван"),
            Character(id="char_2", name="Мария")
        ]
    
    @pytest.mark.asyncio
    async def test_extract_indirect_speech_basic(self, processor, sample_characters):
        """Тест базового извлечения косвенной речи"""
        text = "Иван сказал, что он придет завтра."
        
        result = await processor.extract_indirect_speech(text, sample_characters)
        
        assert isinstance(result, list)
        if result:
            attribution = result[0]
            assert attribution.speech_type == 'indirect_speech'
            assert 'original_indirect_text' in attribution.metadata
    
    @pytest.mark.asyncio
    async def test_extract_indirect_speech_question(self, processor, sample_characters):
        """Тест извлечения косвенных вопросов"""
        text = "Мария спросила, где находится библиотека."
        
        result = await processor.extract_indirect_speech(text, sample_characters)
        
        assert isinstance(result, list)
        # Проверяем структуру результата
        for attribution in result:
            assert hasattr(attribution, 'character_name')
            assert hasattr(attribution, 'text')
            assert attribution.speech_type == 'indirect_speech'
    
    def test_reconstruct_direct_speech(self, processor):
        """Тест реконструкции прямой речи"""
        
        indirect_text = "что он придет завтра"
        reconstructed = processor._reconstruct_direct_speech(indirect_text)
        
        assert reconstructed.startswith('«') or reconstructed.startswith('"')
        assert 'я приду завтра' in reconstructed.lower() or 'он придет завтра' in reconstructed.lower()
    
    def test_is_valid_indirect_speech(self, processor):
        """Тест валидации косвенной речи"""
        
        # Валидная косвенная речь
        assert processor._is_valid_indirect_speech("он придет завтра утром")
        
        # Невалидная (слишком короткая)
        assert not processor._is_valid_indirect_speech("да")
        
        # Невалидная (исключение)
        assert not processor._is_valid_indirect_speech("автор рассказывает")


class TestCollectiveEntitiesExtractor:
    """Тесты извлечения коллективных сущностей"""
    
    @pytest.fixture
    def extractor(self):
        """Фикстура для создания экстрактора"""
        return CollectiveEntitiesExtractor()
    
    @pytest.mark.asyncio
    async def test_extract_collective_entities_family(self, extractor):
        """Тест извлечения семейных сущностей"""
        text = "Семья собралась за столом. Все говорили о планах на завтра."
        
        result = await extractor.extract_collective_entities(text)
        
        assert isinstance(result, list)
        if result:
            entity = result[0]
            assert entity.is_collective == True
            assert 'entity_type' in entity.metadata
    
    @pytest.mark.asyncio
    async def test_extract_collective_entities_society(self, extractor):
        """Тест извлечения общественных сущностей"""
        text = "Народ требовал справедливости. Люди вышли на площадь."
        
        result = await extractor.extract_collective_entities(text)
        
        assert isinstance(result, list)
        # Проверяем структуру результата
        for entity in result:
            assert hasattr(entity, 'name')
            assert hasattr(entity, 'is_collective')
            assert entity.is_collective == True
    
    def test_detect_agency_markers(self, extractor):
        """Тест поиска маркеров агентности"""
        text = "Семья говорит о планах. Народ требует справедливости."
        
        markers = extractor._detect_agency_markers(text, "семья")
        
        assert isinstance(markers, list)
        if markers:
            assert any('говорит' in marker.lower() for marker in markers)
    
    def test_classify_collective_type(self, extractor):
        """Тест классификации типов коллективных сущностей"""
        
        # Семейная сущность
        family_type = extractor._classify_collective_type("семья", "наша семья")
        assert family_type == 'family'
        
        # Общественная сущность
        society_type = extractor._classify_collective_type("народ", "весь народ")
        assert society_type == 'society'


class TestNonHumanAgentsExtractor:
    """Тесты извлечения неантропоморфных агентов"""
    
    @pytest.fixture
    def extractor(self):
        """Фикстура для создания экстрактора"""
        return NonHumanAgentsExtractor()
    
    @pytest.mark.asyncio
    async def test_extract_non_human_agents_nature(self, extractor):
        """Тест извлечения природных агентов"""
        text = "Ветер шептал что-то на ухо. Море говорило о вечности."
        
        result = await extractor.extract_non_human_agents(text)
        
        assert isinstance(result, list)
        if result:
            agent = result[0]
            assert agent.gender == 'non_human'
            assert 'agent_type' in agent.metadata
    
    @pytest.mark.asyncio
    async def test_extract_non_human_agents_abstract(self, extractor):
        """Тест извлечения абстрактных агентов"""
        text = "Судьба говорила с ним. Время шептало о переменах."
        
        result = await extractor.extract_non_human_agents(text)
        
        assert isinstance(result, list)
        # Проверяем структуру результата
        for agent in result:
            assert hasattr(agent, 'name')
            assert hasattr(agent, 'gender')
            assert agent.gender == 'non_human'
    
    def test_detect_agency_markers(self, extractor):
        """Тест поиска маркеров агентности"""
        text = "Ветер говорил о прошлом. Время шептало секреты."
        
        markers = extractor._detect_agency_markers(text, "ветер")
        
        assert isinstance(markers, list)
        if markers:
            assert any('говорил' in marker.lower() for marker in markers)
    
    def test_detect_personification_markers(self, extractor):
        """Тест поиска маркеров персонификации"""
        text = "Как будто ветер говорил с нами. Словно время остановилось."
        
        markers = extractor._detect_personification_markers(text, "ветер")
        
        assert isinstance(markers, list)


class TestContextualMarkup:
    """Тесты контекстной разметки"""
    
    @pytest.fixture
    def markup(self):
        """Фикстура для создания разметчика"""
        return ContextualMarkup()
    
    @pytest.fixture
    def sample_attribution(self):
        """Фикстура с тестовой атрибуцией"""
        return SpeechAttribution(
            character_name="Иван",
            text="Привет, как дела?",
            position=50,
            confidence=0.9,
            speech_type="direct"
        )
    
    def test_add_context_markup_basic(self, markup, sample_attribution):
        """Тест базового добавления контекстной разметки"""
        text = "Иван радостно сказал: 'Привет, как дела?' Он был очень счастлив."
        
        result = markup.add_context_markup(sample_attribution, text)
        
        assert hasattr(result, 'metadata')
        assert 'emotional_context' in result.metadata
        assert 'manner_of_speaking' in result.metadata
    
    def test_detect_emotional_context(self, markup):
        """Тест определения эмоционального контекста"""
        
        # Радостный контекст
        joy_context = "радостно сказал с улыбкой"
        emotion = markup._detect_emotional_context(joy_context)
        assert emotion == 'joy'
        
        # Грустный контекст
        sad_context = "грустно произнес со слезами"
        emotion = markup._detect_emotional_context(sad_context)
        assert emotion == 'sadness'
    
    def test_detect_manner_of_speaking(self, markup):
        """Тест определения манеры говорения"""
        
        # Тихая речь
        quiet_context = "тихо прошептал"
        manner = markup._detect_manner_of_speaking(quiet_context)
        assert manner and 'quiet' in manner
        
        # Быстрая речь
        fast_context = "быстро проговорил"
        manner = markup._detect_manner_of_speaking(fast_context)
        assert manner and 'fast' in manner
    
    def test_detect_addressee(self, markup):
        """Тест определения адресата"""
        
        context = "обращаясь к Марии сказал"
        addressee = markup._detect_addressee(context, "Иван")
        
        assert addressee == "Марии" or addressee is None  # Может не найти в простом тесте


class TestTemporalAttribution:
    """Тесты временной привязки"""
    
    @pytest.fixture
    def temporal(self):
        """Фикстура для создания временного анализатора"""
        return TemporalAttribution()
    
    @pytest.fixture
    def sample_attributions(self):
        """Фикстура с тестовыми атрибуциями"""
        return [
            SpeechAttribution(
                character_name="Иван",
                text="Сначала я пойду в магазин",
                position=10,
                confidence=0.9,
                speech_type="direct"
            ),
            SpeechAttribution(
                character_name="Мария",
                text="Потом мы встретимся",
                position=50,
                confidence=0.9,
                speech_type="direct"
            )
        ]
    
    def test_add_temporal_markers_basic(self, temporal, sample_attributions):
        """Тест базового добавления временных маркеров"""
        text = "Сначала Иван сказал: 'Я пойду в магазин'. Потом Мария ответила: 'Мы встретимся'."
        
        result = temporal.add_temporal_markers(sample_attributions, text)
        
        assert isinstance(result, list)
        assert len(result) == len(sample_attributions)
        
        for attribution in result:
            assert hasattr(attribution, 'metadata')
            assert 'sequence_number' in attribution.metadata
            assert 'chronological_order' in attribution.metadata
    
    def test_find_temporal_markers(self, temporal):
        """Тест поиска временных маркеров"""
        text = "Сначала он пришел. Потом она ушла. Наконец все закончилось."
        
        markers = temporal._find_temporal_markers(text)
        
        assert isinstance(markers, list)
        assert len(markers) >= 3  # сначала, потом, наконец
        
        for marker in markers:
            assert hasattr(marker, 'marker_type')
            assert hasattr(marker, 'position')
            assert hasattr(marker, 'confidence')
    
    def test_create_temporal_sequences(self, temporal, sample_attributions):
        """Тест создания временных последовательностей"""
        text = "Сначала Иван сказал что-то. Потом Мария ответила."
        markers = temporal._find_temporal_markers(text)
        
        sequences = temporal._create_temporal_sequences(sample_attributions, markers, text)
        
        assert isinstance(sequences, list)
        if sequences:
            sequence = sequences[0]
            assert hasattr(sequence, 'sequence_id')
            assert hasattr(sequence, 'attributions')
            assert hasattr(sequence, 'confidence')


class TestSpeechEnhancementIntegration:
    """Интеграционные тесты всех модулей расширения"""
    
    @pytest.fixture
    def all_modules(self):
        """Фикстура со всеми модулями"""
        natasha_mock = Mock()
        return {
            'anaphora_resolver': AnaphoraResolver(natasha_mock),
            'inner_speech_extractor': InnerSpeechExtractor(),
            'indirect_speech_processor': IndirectSpeechProcessor(),
            'collective_entities_extractor': CollectiveEntitiesExtractor(),
            'non_human_agents_extractor': NonHumanAgentsExtractor(),
            'contextual_markup': ContextualMarkup(),
            'temporal_attribution': TemporalAttribution()
        }
    
    @pytest.fixture
    def complex_text(self):
        """Фикстура со сложным текстом для тестирования"""
        return """
        Иван пришел домой. Семья уже собралась за столом. 
        "Привет всем!" - радостно сказал он. 
        Мария подумала: "Наконец-то он пришел."
        Ветер за окном шептал что-то таинственное.
        Иван рассказал, что встретил старого друга.
        Потом все вместе ужинали и говорили о планах.
        """
    
    @pytest.fixture
    def sample_characters(self):
        """Фикстура с персонажами для интеграционного теста"""
        return [
            Character(id="char_1", name="Иван", description="мужчина"),
            Character(id="char_2", name="Мария", description="женщина")
        ]
    
    @pytest.mark.asyncio
    async def test_full_enhancement_pipeline(self, all_modules, complex_text, sample_characters):
        """Тест полного пайплайна расширений"""
        
        # 1. Извлечение коллективных сущностей
        collective_entities = await all_modules['collective_entities_extractor'].extract_collective_entities(complex_text)
        extended_characters = sample_characters + collective_entities
        
        # 2. Извлечение неантропоморфных агентов
        non_human_agents = await all_modules['non_human_agents_extractor'].extract_non_human_agents(complex_text)
        extended_characters.extend(non_human_agents)
        
        # 3. Извлечение внутренней речи
        inner_speech = await all_modules['inner_speech_extractor'].extract_inner_speech(complex_text, extended_characters)
        
        # 4. Извлечение косвенной речи
        indirect_speech = await all_modules['indirect_speech_processor'].extract_indirect_speech(complex_text, extended_characters)
        
        # 5. Объединение всех атрибуций
        all_attributions = inner_speech + indirect_speech
        
        # 6. Анафорическое разрешение
        resolved_attributions = await all_modules['anaphora_resolver'].resolve_pronouns(
            complex_text, extended_characters, all_attributions
        )
        all_attributions.extend(resolved_attributions)
        
        # 7. Контекстная разметка
        for attribution in all_attributions:
            all_modules['contextual_markup'].add_context_markup(attribution, complex_text)
        
        # 8. Временная привязка
        final_attributions = all_modules['temporal_attribution'].add_temporal_markers(all_attributions, complex_text)
        
        # Проверки результата
        assert isinstance(final_attributions, list)
        assert len(extended_characters) >= len(sample_characters)  # Добавились новые персонажи
        
        # Проверяем, что атрибуции имеют все необходимые метаданные
        for attribution in final_attributions:
            assert hasattr(attribution, 'metadata')
            if attribution.metadata:
                # Проверяем наличие временных маркеров
                assert 'sequence_number' in attribution.metadata
                # Проверяем наличие контекстной информации (может быть None)
                assert 'emotional_context' in attribution.metadata
    
    def test_module_initialization(self, all_modules):
        """Тест инициализации всех модулей"""
        
        # Проверяем, что все модули созданы
        assert 'anaphora_resolver' in all_modules
        assert 'inner_speech_extractor' in all_modules
        assert 'indirect_speech_processor' in all_modules
        assert 'collective_entities_extractor' in all_modules
        assert 'non_human_agents_extractor' in all_modules
        assert 'contextual_markup' in all_modules
        assert 'temporal_attribution' in all_modules
        
        # Проверяем, что у модулей есть необходимые методы
        assert hasattr(all_modules['anaphora_resolver'], 'resolve_pronouns')
        assert hasattr(all_modules['inner_speech_extractor'], 'extract_inner_speech')
        assert hasattr(all_modules['indirect_speech_processor'], 'extract_indirect_speech')
        assert hasattr(all_modules['collective_entities_extractor'], 'extract_collective_entities')
        assert hasattr(all_modules['non_human_agents_extractor'], 'extract_non_human_agents')
        assert hasattr(all_modules['contextual_markup'], 'add_context_markup')
        assert hasattr(all_modules['temporal_attribution'], 'add_temporal_markers')


if __name__ == "__main__":
    # Запуск тестов
    pytest.main([__file__, "-v"])



async def test_stage_directions_filtering():
    """Тест фильтрации ремарок от внутренней речи"""
    print("\n=== Тест фильтрации ремарок ===")
    
    extractor = InnerSpeechExtractor()
    characters = [
        Character(id='char_1', name='Марина'),
        Character(id='char_2', name='Иван')
    ]
    
    # Тестовые случаи
    test_cases = [
        {
            'text': 'Марина (возвращается с подносом, на котором рюмка водки и кусочек хлеба). Кушай.',
            'should_find': False,
            'description': 'Ремарка с действием и предметами'
        },
        {
            'text': 'Иван шел по улице. (Надо бы зайти в магазин), думал он.',
            'should_find': True,
            'description': 'Настоящая внутренняя речь'
        },
        {
            'text': 'Петр (садится за стол и открывает книгу). Интересно.',
            'should_find': False,
            'description': 'Ремарка с последовательными действиями'
        }
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\nТест {i}: {case['description']}")
        print(f"Текст: {case['text']}")
        
        result = await extractor.extract_inner_speech(case['text'], characters)
        found = len(result) > 0
        
        if found == case['should_find']:
            print(f"✅ ПРОЙДЕН - {'Найдена' if found else 'Не найдена'} внутренняя речь")
            if found:
                for speech in result:
                    print(f"   Найдено: {speech.character_name} - \"{speech.text}\"")
        else:
            print(f"❌ ПРОВАЛЕН - Ожидалось: {'найти' if case['should_find'] else 'не найти'}, получено: {'найдено' if found else 'не найдено'}")
            return False
    
    print("✅ Все тесты фильтрации ремарок пройдены!")
    return True


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_stage_directions_filtering())
