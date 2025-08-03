# Требования к входным данным для модуля "Психотип личности"

## Обзор

Модуль психотипа личности требует комплексного анализа поведенческих паттернов, эмоциональных реакций и когнитивных предпочтений персонажа. Основой для определения психотипа служат устойчивые способы восприятия, обработки информации и принятия решений, выявленные через анализ текста и поведения персонажа.

## 🔴 Критически важные данные

### 1. Эмоциональные паттерны и реактивность
**Источник**: 🎭 Модуль 2 (эмоциональный профиль)
```json
{
  "emotional_patterns": {
    "reactivity_level": "high|medium|low",
    "emotional_stability": 0.75,
    "expression_style": "expressive|controlled|mixed",
    "regulation_strategies": ["suppression", "reappraisal", "seeking_support"],
    "stress_responses": {
      "primary": "fight|flight|freeze|fawn",
      "secondary_patterns": ["withdrawal", "aggression", "seeking_help"],
      "recovery_time": "fast|medium|slow"
    },
    "emotional_range": {
      "intensity": 0.8,
      "variability": 0.6,
      "dominant_emotions": ["anxiety", "excitement", "contentment"]
    }
  }
}
```

**Описание**: Эмоциональные паттерны являются ключевым индикатором психотипа, особенно для определения нейротизма, экстраверсии и способов принятия решений.

**Критичность**: БЕЗ ЭТОГО МОДУЛЬ НЕ РАБОТАЕТ - эмоциональная реактивность является основным маркером типологических предпочтений.

### 2. Когнитивные и речевые особенности
**Источник**: 🎭 Модуль 3 (речевые характеристики)
```json
{
  "cognitive_speech_patterns": {
    "thinking_style": {
      "logic_vs_emotion": 0.7,
      "concrete_vs_abstract": 0.4,
      "detail_vs_big_picture": 0.3,
      "structured_vs_flexible": 0.8
    },
    "communication_preferences": {
      "directness": 0.6,
      "formality": 0.5,
      "emotional_expression": 0.8,
      "conflict_style": "confronting|avoiding|compromising"
    },
    "information_processing": {
      "speed": "fast|medium|slow",
      "depth": "surface|moderate|deep",
      "focus": "narrow|broad|shifting",
      "verification_need": "high|medium|low"
    }
  }
}
```

**Описание**: Речевые характеристики отражают когнитивные функции и стиль мышления, критически важные для MBTI-типирования.

**Критичность**: 80% точности типирования зависит от анализа когнитивных паттернов в речи.

### 3. Социальные предпочтения и стили взаимодействия
**Источник**: 🎭 Модуль 6 (отношения с персонажами)
```json
{
  "social_patterns": {
    "interaction_energy": {
      "group_vs_individual": 0.3,
      "energy_source": "people|solitude|mixed",
      "social_stamina": "high|medium|low",
      "preferred_group_size": "large|small|one_on_one"
    },
    "relationship_style": {
      "intimacy_comfort": 0.7,
      "trust_building": "fast|gradual|difficult",
      "conflict_approach": "direct|indirect|avoidant",
      "support_seeking": "frequent|moderate|rare"
    },
    "communication_patterns": {
      "listening_vs_talking": 0.4,
      "empathy_expression": 0.8,
      "boundary_setting": "clear|flexible|unclear",
      "feedback_style": "direct|gentle|indirect"
    }
  }
}
```

**Описание**: Социальные предпочтения определяют экстраверсию/интроверсию и доброжелательность в модели Big Five.

**Критичность**: 75% - без анализа социальных паттернов невозможно определить ориентацию личности.

### 4. Ценностные ориентации и мотиваторы
**Источник**: 🎭 Модуль 5 (мотивация и цели)
```json
{
  "value_system": {
    "core_values": ["achievement", "security", "autonomy", "relationships"],
    "decision_criteria": {
      "logic_weight": 0.6,
      "emotion_weight": 0.4,
      "others_impact": 0.7,
      "personal_benefit": 0.5
    },
    "motivation_drivers": {
      "internal_vs_external": 0.8,
      "achievement_vs_affiliation": 0.4,
      "stability_vs_change": 0.3,
      "control_vs_flexibility": 0.7
    },
    "goal_orientation": {
      "long_term_vs_short_term": 0.8,
      "process_vs_outcome": 0.5,
      "individual_vs_collective": 0.6,
      "risk_tolerance": "high|medium|low"
    }
  }
}
```

**Описание**: Ценности и мотиваторы раскрывают глубинные предпочтения типа личности и когнитивные функции.

**Критичность**: 70% - ценностная система определяет мышление vs чувство в принятии решений.

## 🟡 Желательные данные

### 5. Внутренние конфликты и способы их решения
**Источник**: 🎭 Модуль 4 (внутренние конфликты)
```json
{
  "conflict_patterns": {
    "conflict_types": ["values_vs_desires", "duty_vs_freedom", "logic_vs_emotion"],
    "resolution_strategies": ["analysis", "intuition", "seeking_advice", "avoidance"],
    "stress_manifestations": {
      "cognitive": ["overthinking", "confusion", "indecision"],
      "emotional": ["anxiety", "frustration", "guilt"],
      "behavioral": ["withdrawal", "aggression", "seeking_control"]
    },
    "coping_mechanisms": {
      "primary": "problem_solving|emotion_focused|avoidance",
      "effectiveness": 0.6,
      "adaptability": "high|medium|low"
    }
  }
}
```

**Описание**: Способы решения внутренних конфликтов показывают доминирующие когнитивные функции и уровень психологической зрелости.

**Критичность**: 65% - обогащает понимание когнитивного стиля и эмоциональной стабильности.

### 6. Физические проявления психотипа
**Источник**: 🎭 Модуль 1 (физический портрет)
```json
{
  "psychosomatic_indicators": {
    "energy_level": "high|medium|low",
    "movement_style": "quick|measured|slow",
    "posture_patterns": {
      "openness": 0.7,
      "tension_areas": ["shoulders", "jaw", "hands"],
      "gesture_frequency": "high|medium|low",
      "personal_space": "close|moderate|distant"
    },
    "stress_manifestations": {
      "physical_symptoms": ["headaches", "tension", "fatigue"],
      "behavioral_changes": ["restlessness", "withdrawal", "hyperactivity"],
      "recovery_indicators": ["relaxation", "social_seeking", "activity_change"]
    }
  }
}
```

**Описание**: Физические проявления могут подтверждать или уточнять психотипические особенности.

**Критичность**: 50% - дополнительная валидация типологических выводов.

### 7. Биографические формирующие факторы
**Источник**: 🎭 Модуль 7 (биография и предыстория)
```json
{
  "formative_factors": {
    "childhood_patterns": {
      "family_dynamics": "supportive|conflicted|distant",
      "early_preferences": ["solitude", "groups", "activities", "reading"],
      "formative_experiences": ["trauma", "success", "failure", "discovery"],
      "role_models": ["parents", "teachers", "peers", "fictional_characters"]
    },
    "developmental_influences": {
      "education_style": "structured|flexible|self_directed",
      "social_environment": "diverse|homogeneous|isolated",
      "cultural_factors": ["collectivist", "individualist", "traditional", "progressive"],
      "life_transitions": ["moves", "losses", "achievements", "relationships"]
    }
  }
}
```

**Описание**: Биографические факторы помогают понять формирование типологических предпочтений.

**Критичность**: 45% - объясняет развитие и укрепление психотипических черт.

### 8. Социальный статус и его влияние на проявления типа
**Источник**: 🎭 Модуль 8 (социальный статус)
```json
{
  "status_type_interaction": {
    "role_adaptation": {
      "natural_fit": 0.8,
      "required_adjustments": ["formality", "authority", "collaboration"],
      "stress_from_role": "high|medium|low",
      "authentic_expression": 0.6
    },
    "social_expectations": {
      "conformity_pressure": 0.4,
      "leadership_expectations": "high|medium|low",
      "professional_mask": ["competence", "agreeableness", "authority"],
      "personal_vs_professional": 0.7
    }
  }
}
```

**Описание**: Социальный статус может маскировать или усиливать определенные типологические черты.

**Критичность**: 40% - помогает отделить истинные предпочтения от социальных ожиданий.

## 🔵 Дополнительные компоненты

### 9. Ключевые сцены для типологического анализа
**Источник**: 🎭 Модуль 9 (ключевые сцены)
```json
{
  "typological_scenes": {
    "decision_making_moments": [
      {
        "scene_id": "crisis_choice",
        "decision_process": "analytical|intuitive|emotional|social",
        "time_taken": "immediate|considered|prolonged",
        "factors_considered": ["logic", "values", "others", "consequences"],
        "confidence_level": 0.7
      }
    ],
    "stress_responses": [
      {
        "stressor_type": "time_pressure|conflict|uncertainty|responsibility",
        "response_pattern": "fight|flight|freeze|seek_help",
        "recovery_method": "solitude|social|activity|analysis",
        "learning_outcome": "adaptation|resistance|growth|regression"
      }
    ]
  }
}
```

**Описание**: Ключевые сцены предоставляют конкретные примеры проявления типологических предпочтений.

**Критичность**: 35% - конкретные поведенческие примеры для валидации типа.

### 10. Актерские задачи и их связь с психотипом
**Источник**: 🎭 Модуль 10 (актерские задачи)
```json
{
  "type_acting_correlation": {
    "natural_tasks": ["tasks that align with dominant functions"],
    "challenging_tasks": ["tasks requiring inferior functions"],
    "growth_opportunities": ["scenes for character development"],
    "authenticity_markers": {
      "easy_scenes": ["comfortable_interactions", "natural_decisions"],
      "difficult_scenes": ["forced_behaviors", "unnatural_responses"],
      "breakthrough_moments": ["function_development", "type_integration"]
    }
  }
}
```

**Описание**: Связь между психотипом и актерскими задачами помогает актеру понять естественные и сложные аспекты роли.

**Критичность**: 30% - практическое применение типологического анализа.

### 11. Культурно-исторический контекст типологических проявлений
**Источник**: 📚 Внешняя база знаний
```json
{
  "cultural_context": {
    "historical_period": "ancient|medieval|renaissance|modern|contemporary",
    "cultural_values": ["individualism", "collectivism", "hierarchy", "egalitarianism"],
    "social_norms": {
      "expression_freedom": 0.6,
      "role_flexibility": 0.4,
      "emotional_display": "encouraged|controlled|forbidden",
      "gender_expectations": ["traditional", "transitional", "progressive"]
    },
    "type_manifestations": {
      "encouraged_traits": ["leadership", "compliance", "creativity", "stability"],
      "suppressed_traits": ["rebellion", "emotion", "independence", "change"],
      "adaptation_strategies": ["masking", "channeling", "sublimation", "rebellion"]
    }
  }
}
```

**Описание**: Культурно-исторический контекст влияет на то, как проявляются типологические черты.

**Критичность**: 25% - помогает понять исторически достоверные проявления типа.

### 12. Психологические теории и типологические системы
**Источник**: 📚 База психологических знаний
```json
{
  "theoretical_framework": {
    "mbti_system": {
      "cognitive_functions": ["Ni", "Ne", "Si", "Se", "Ti", "Te", "Fi", "Fe"],
      "function_stack": ["dominant", "auxiliary", "tertiary", "inferior"],
      "type_dynamics": ["development", "stress", "growth", "integration"]
    },
    "big_five_model": {
      "factors": ["openness", "conscientiousness", "extraversion", "agreeableness", "neuroticism"],
      "facets": ["creativity", "organization", "sociability", "trust", "anxiety"],
      "interactions": ["factor_correlations", "situational_variations", "cultural_differences"]
    },
    "jungian_theory": {
      "attitudes": ["introversion", "extraversion"],
      "functions": ["thinking", "feeling", "sensation", "intuition"],
      "development": ["individuation", "shadow_work", "anima_animus", "self_realization"]
    }
  }
}
```

**Описание**: Теоретические основы различных типологических систем для научно обоснованного анализа.

**Критичность**: 20% - научная валидность и согласованность типологического анализа.

## 📊 Приоритетность данных

### Критически важные (модуль НЕ работает без них):
1. **Эмоциональные паттерны (Модуль 2)** - 85% критичности - основа для определения нейротизма и экстраверсии
2. **Когнитивные речевые паттерны (Модуль 3)** - 80% критичности - ключ к пониманию когнитивных функций
3. **Социальные предпочтения (Модуль 6)** - 75% критичности - определяет интроверсию/экстраверсию
4. **Ценностные ориентации (Модуль 5)** - 70% критичности - основа для мышление/чувство

### Сильно влияют на качество:
5. **Внутренние конфликты (Модуль 4)** - 65% важности - показывает доминирующие функции
6. **Физические проявления (Модуль 1)** - 50% важности - дополнительная валидация
7. **Биографические факторы (Модуль 7)** - 45% важности - объясняет формирование типа
8. **Социальный статус (Модуль 8)** - 40% важности - влияние контекста на проявления

### Обогащают анализ:
9. **Ключевые сцены (Модуль 9)** - 35% важности - конкретные примеры типологических проявлений
10. **Актерские задачи (Модуль 10)** - 30% важности - практическое применение анализа
11. **Культурно-исторический контекст** - 25% важности - исторически достоверные проявления
12. **Психологические теории** - 20% важности - научная обоснованность анализа

## 🔗 Граф зависимостей данных

```mermaid
graph TD
    %% Центральный модуль
    PT[🎭 Модуль 14<br/>Психотип личности]
    
    %% Критически важные модули
    subgraph "🔴 Критически важные"
        M2[🎭 Модуль 2<br/>Эмоциональный профиль]
        M3[🎭 Модуль 3<br/>Речевые характеристики]
        M6[🎭 Модуль 6<br/>Отношения персонажей]
        M5[🎭 Модуль 5<br/>Мотивация и цели]
    end
    
    %% Важные модули
    subgraph "🟡 Сильно влияют на качество"
        M4[🎭 Модуль 4<br/>Внутренние конфликты]
        M1[🎭 Модуль 1<br/>Физический портрет]
        M7[🎭 Модуль 7<br/>Биография]
        M8[🎭 Модуль 8<br/>Социальный статус]
    end
    
    %% Обогащающие модули
    subgraph "🟢 Обогащают анализ"
        M9[🎭 Модуль 9<br/>Ключевые сцены]
        M10[🎭 Модуль 10<br/>Актерские задачи]
    end
    
    %% Внешние источники
    subgraph "📚 Внешние источники"
        CulturalDB[📚 Культурно-исторический<br/>контекст]
        PsychDB[📚 Психологические<br/>теории]
        TypeDB[📚 Типологические<br/>системы]
    end
    
    %% Критические связи (красные)
    M2 --> |Эмоциональные паттерны<br/>85% критичности| PT
    M3 --> |Когнитивные функции<br/>80% критичности| PT
    M6 --> |Социальные предпочтения<br/>75% критичности| PT
    M5 --> |Ценностные ориентации<br/>70% критичности| PT
    
    %% Важные связи (желтые)
    M4 --> |Способы решения конфликтов<br/>65% важности| PT
    M1 --> |Физические проявления<br/>50% важности| PT
    M7 --> |Формирующие факторы<br/>45% важности| PT
    M8 --> |Влияние статуса<br/>40% важности| PT
    
    %% Обогащающие связи (зеленые)
    M9 --> |Типологические примеры<br/>35% важности| PT
    M10 --> |Практическое применение<br/>30% важности| PT
    
    %% Внешние связи (серые)
    CulturalDB --> |Исторический контекст<br/>25% важности| PT
    PsychDB --> |Научные основы<br/>20% важности| PT
    TypeDB --> |Типологические системы<br/>20% важности| PT
    
    %% Стилизация
    classDef critical fill:#ffebee,stroke:#d32f2f,stroke-width:3px
    classDef important fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef helpful fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    classDef external fill:#f5f5f5,stroke:#757575,stroke-width:1px
    classDef target fill:#e3f2fd,stroke:#1976d2,stroke-width:4px
    
    class M2,M3,M6,M5 critical
    class M4,M1,M7,M8 important
    class M9,M10 helpful
    class CulturalDB,PsychDB,TypeDB external
    class PT target
```

### Приоритет зависимостей

#### 🔴 Критически важные (без них модуль не работает):
1. **🎭 Модуль 2 (Эмоциональный профиль)** - эмоциональные паттерны и реактивность (85%)
2. **🎭 Модуль 3 (Речевые характеристики)** - когнитивные функции и стиль мышления (80%)
3. **🎭 Модуль 6 (Отношения персонажей)** - социальные предпочтения и стили взаимодействия (75%)
4. **🎭 Модуль 5 (Мотивация и цели)** - ценностные ориентации и мотиваторы (70%)

#### 🟡 Сильно влияют на качество:
5. **🎭 Модуль 4 (Внутренние конфликты)** - способы решения конфликтов и копинг-стратегии (65%)
6. **🎭 Модуль 1 (Физический портрет)** - психосоматические проявления типа (50%)
7. **🎭 Модуль 7 (Биография)** - формирующие биографические факторы (45%)
8. **🎭 Модуль 8 (Социальный статус)** - влияние статуса на проявления типа (40%)

#### 🟢 Обогащают анализ:
9. **🎭 Модуль 9 (Ключевые сцены)** - конкретные примеры типологических проявлений (35%)
10. **🎭 Модуль 10 (Актерские задачи)** - практическое применение типологического анализа (30%)

#### 📚 Внешние обогащающие источники:
11. **Культурно-исторический контекст** - влияние эпохи на проявления типа (25%)
12. **Психологические теории** - научные основы типологических систем (20%)
13. **Типологические системы** - MBTI, Big Five, соционика, теория Юнга (20%)

### Последовательность обработки

```
1. Сбор критических поведенческих данных (Модули 2, 3, 6, 5)
     ↓
2. Анализ эмоциональных и когнитивных паттернов
     ↓
3. Определение базовых типологических предпочтений
     ↓
4. Интеграция дополнительных данных (Модули 4, 1, 7, 8)
     ↓
5. Уточнение и валидация типологических выводов
     ↓
6. Обогащение контекстуальными данными (Модули 9, 10)
     ↓
7. Финальная типологическая классификация и рекомендации
```

**Вывод**: Модуль психотипа личности критически зависит от качественного анализа поведенческих паттернов (модули 2, 3, 6, 5) и значительно обогащается дополнительными психологическими и контекстуальными данными. Без базовых поведенческих данных точное определение психотипа невозможно, но дополнительные источники повышают точность и практическую ценность анализа для актера.
