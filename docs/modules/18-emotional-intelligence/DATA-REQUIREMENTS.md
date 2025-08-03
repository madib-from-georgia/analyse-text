# Требования к данным: Модуль 18 - Эмоциональный интеллект

## Обзор требований к данным

Модуль эмоционального интеллекта требует комплексных данных о способности персонажа распознавать, понимать и управлять эмоциями - как собственными, так и других людей. Анализ основывается на поведенческих паттернах, межличностных взаимодействиях и эмоциональных реакциях персонажа.

## Типы входных данных

### 1. Эмоциональные паттерны и реакции 🔴
**Приоритет**: Критический (85%)
**Источник**: Модуль 2 (Эмоциональный профиль)
**Требования к качеству**: ≥80%

```json
{
  "emotional_patterns": {
    "basic_emotions": {
      "joy": {"frequency": "high", "intensity": "moderate", "triggers": ["success", "recognition"]},
      "anger": {"frequency": "low", "intensity": "controlled", "triggers": ["injustice", "betrayal"]},
      "fear": {"frequency": "moderate", "intensity": "manageable", "triggers": ["failure", "rejection"]},
      "sadness": {"frequency": "low", "intensity": "deep", "triggers": ["loss", "disappointment"]}
    },
    "emotional_regulation": {
      "self_control": "high",
      "impulse_management": "excellent",
      "stress_response": "adaptive",
      "recovery_speed": "fast"
    },
    "emotional_expression": {
      "authenticity": "high",
      "appropriateness": "excellent",
      "intensity_matching": "precise",
      "cultural_sensitivity": "aware"
    }
  }
}
```

### 2. Межличностные навыки и взаимодействия 🔴
**Приоритет**: Критический (80%)
**Источник**: Модуль 6 (Отношения с персонажами)
**Требования к качеству**: ≥75%

```json
{
  "interpersonal_skills": {
    "empathy_level": {
      "cognitive_empathy": "high",
      "emotional_empathy": "moderate",
      "compassionate_empathy": "excellent"
    },
    "social_awareness": {
      "nonverbal_reading": "skilled",
      "emotional_contagion_resistance": "strong",
      "group_dynamics_understanding": "intuitive"
    },
    "relationship_management": {
      "conflict_resolution": "constructive",
      "influence_style": "collaborative",
      "team_building": "natural",
      "communication_effectiveness": "high"
    }
  }
}
```

### 3. Самосознание и рефлексия 🔴
**Приоритет**: Критический (75%)
**Источник**: Модуль 4 (Внутренние конфликты)
**Требования к качеству**: ≥70%

```json
{
  "self_awareness": {
    "emotional_self_awareness": {
      "recognition_accuracy": "high",
      "emotional_vocabulary": "rich",
      "trigger_awareness": "conscious",
      "pattern_recognition": "developed"
    },
    "accurate_self_assessment": {
      "strengths_awareness": "realistic",
      "limitations_acceptance": "mature",
      "feedback_receptivity": "open",
      "growth_mindset": "strong"
    },
    "self_confidence": {
      "inner_security": "stable",
      "decision_making": "confident",
      "risk_taking": "calculated",
      "authenticity": "consistent"
    }
  }
}
```

### 4. Мотивация и целеустремленность 🟡
**Приоритет**: Важный (70%)
**Источник**: Модуль 5 (Мотивация и цели)
**Требования к качеству**: ≥65%

```json
{
  "motivation_patterns": {
    "achievement_drive": {
      "goal_orientation": "strong",
      "persistence": "high",
      "excellence_standards": "demanding",
      "initiative_taking": "proactive"
    },
    "optimism": {
      "positive_outlook": "realistic",
      "resilience": "strong",
      "hope_maintenance": "consistent",
      "setback_recovery": "quick"
    },
    "adaptability": {
      "change_acceptance": "flexible",
      "learning_agility": "high",
      "innovation_openness": "receptive",
      "uncertainty_tolerance": "comfortable"
    }
  }
}
```

### 5. Социальная интуиция и проницательность 🟡
**Приоритет**: Важный (65%)
**Источник**: Модуль 12 (Анализ подтекста)
**Требования к качеству**: ≥60%

```json
{
  "social_intuition": {
    "subtext_reading": {
      "hidden_emotions": "perceptive",
      "unspoken_needs": "sensitive",
      "power_dynamics": "aware",
      "group_undercurrents": "attuned"
    },
    "nonverbal_intelligence": {
      "body_language_reading": "skilled",
      "facial_expression_decoding": "accurate",
      "vocal_tone_interpretation": "nuanced",
      "personal_space_awareness": "respectful"
    }
  }
}
```

### 6. Стрессоустойчивость и совладание 🟡
**Приоритет**: Важный (60%)
**Источник**: Модуль 15 (Защитные механизмы)
**Требования к качеству**: ≥55%

```json
{
  "stress_management": {
    "coping_strategies": {
      "problem_focused": "effective",
      "emotion_focused": "healthy",
      "meaning_making": "constructive",
      "social_support_seeking": "appropriate"
    },
    "pressure_performance": {
      "under_stress_functioning": "maintained",
      "decision_quality": "consistent",
      "emotional_stability": "preserved",
      "leadership_under_pressure": "steady"
    }
  }
}
```

### 7. Социальные навыки и влияние 🟡
**Приоритет**: Важный (55%)
**Источник**: Модуль 8 (Социальный статус)
**Требования к качеству**: ≥50%

```json
{
  "social_skills": {
    "influence_tactics": {
      "persuasion_style": "ethical",
      "negotiation_approach": "win_win",
      "leadership_presence": "authentic",
      "charisma_level": "natural"
    },
    "communication_mastery": {
      "active_listening": "excellent",
      "message_clarity": "precise",
      "emotional_tone_matching": "skilled",
      "feedback_delivery": "constructive"
    }
  }
}
```

### 8. Эмоциональная близость и привязанность 🟢
**Приоритет**: Полезный (50%)
**Источник**: Модуль 20 (Стили привязанности)
**Требования к качеству**: ≥45%

```json
{
  "emotional_intimacy": {
    "attachment_security": {
      "trust_capacity": "high",
      "vulnerability_comfort": "appropriate",
      "emotional_availability": "consistent",
      "relationship_stability": "strong"
    },
    "intimacy_skills": {
      "emotional_sharing": "balanced",
      "boundary_respect": "healthy",
      "support_provision": "reliable",
      "conflict_navigation": "mature"
    }
  }
}
```

### 9. Личностные особенности EQ 🟢
**Приоритет**: Полезный (45%)
**Источник**: Модуль 14 (Тип личности)
**Требования к качеству**: ≥40%

```json
{
  "personality_eq_factors": {
    "introversion_extraversion": {
      "social_energy_management": "balanced",
      "interaction_preferences": "flexible",
      "emotional_processing_style": "adaptive"
    },
    "thinking_feeling": {
      "decision_making_balance": "integrated",
      "value_consideration": "comprehensive",
      "logic_emotion_synthesis": "skilled"
    }
  }
}
```

### 10. Формирующий опыт EQ 🟢
**Приоритет**: Полезный (40%)
**Источник**: Модуль 7 (Биография)
**Требования к качеству**: ≥35%

```json
{
  "eq_development_history": {
    "childhood_emotional_environment": {
      "family_emotional_climate": "supportive",
      "emotional_modeling": "healthy",
      "emotional_validation": "consistent",
      "trauma_impact": "minimal"
    },
    "learning_experiences": {
      "emotional_education": "formal_informal",
      "mentorship_quality": "positive",
      "failure_learning": "constructive",
      "success_integration": "balanced"
    }
  }
}
```

### 11. Культурный контекст EQ 🔵
**Приоритет**: Дополнительный (35%)
**Источник**: Внешние культурные базы
**Требования к качеству**: ≥30%

```json
{
  "cultural_eq_context": {
    "cultural_emotional_norms": {
      "expression_appropriateness": "culturally_aware",
      "emotional_values": "respectful",
      "communication_styles": "adaptive",
      "conflict_approaches": "culturally_sensitive"
    },
    "cross_cultural_competence": {
      "cultural_empathy": "developed",
      "stereotype_awareness": "conscious",
      "adaptation_skills": "flexible",
      "inclusive_leadership": "natural"
    }
  }
}
```

### 12. Теоретические модели EQ 📚
**Приоритет**: Справочный (25%)
**Источник**: Научная литература по эмоциональному интеллекту
**Требования к качеству**: ≥20%

```json
{
  "eq_theoretical_frameworks": {
    "goleman_model": {
      "self_awareness": "score",
      "self_regulation": "score",
      "motivation": "score",
      "empathy": "score",
      "social_skills": "score"
    },
    "mayer_salovey_model": {
      "perceiving_emotions": "score",
      "using_emotions": "score",
      "understanding_emotions": "score",
      "managing_emotions": "score"
    }
  }
}
```

## Диаграмма зависимостей данных

```mermaid
graph TD
    M18[Модуль 18: Эмоциональный интеллект] --> M2[Модуль 2: Эмоциональный профиль]
    M18 --> M6[Модуль 6: Отношения с персонажами]
    M18 --> M4[Модуль 4: Внутренние конфликты]
    M18 --> M5[Модуль 5: Мотивация и цели]
    M18 --> M12[Модуль 12: Анализ подтекста]
    M18 --> M15[Модуль 15: Защитные механизмы]
    M18 --> M8[Модуль 8: Социальный статус]
    M18 --> M20[Модуль 20: Стили привязанности]
    M18 --> M14[Модуль 14: Тип личности]
    M18 --> M7[Модуль 7: Биография]
    M18 --> EXT1[Культурные базы данных]
    M18 --> EXT2[Теории эмоционального интеллекта]

    %% Цветовое кодирование по приоритету
    classDef critical fill:#ffcccc,stroke:#ff0000,stroke-width:3px
    classDef important fill:#fff2cc,stroke:#ffaa00,stroke-width:2px
    classDef helpful fill:#ccffcc,stroke:#00aa00,stroke-width:1px
    classDef external fill:#e6e6e6,stroke:#666666,stroke-width:1px

    class M2,M6,M4 critical
    class M5,M12,M15,M8 important
    class M20,M14,M7 helpful
    class EXT1,EXT2 external
```

## Приоритизация данных

### Критические данные (🔴)
1. **Эмоциональные паттерны** (85%) - Основа для оценки эмоциональной компетентности
2. **Межличностные навыки** (80%) - Ключевой компонент социального EQ
3. **Самосознание** (75%) - Фундамент эмоционального интеллекта

### Важные данные (🟡)
4. **Мотивация** (70%) - Внутренняя движущая сила и оптимизм
5. **Социальная интуиция** (65%) - Способность читать социальные сигналы
6. **Стрессоустойчивость** (60%) - Эмоциональная регуляция под давлением
7. **Социальные навыки** (55%) - Влияние и лидерские качества

### Полезные данные (🟢)
8. **Эмоциональная близость** (50%) - Способность к глубоким отношениям
9. **Личностные особенности** (45%) - Индивидуальный стиль EQ
10. **Формирующий опыт** (40%) - История развития эмоциональных навыков

### Дополнительные данные (🔵📚)
11. **Культурный контекст** (35%) - Культурная адаптация EQ
12. **Теоретические модели** (25%) - Научные рамки оценки

## Стратегии работы с неполными данными

### При отсутствии критических данных (🔴)
- **Fallback на поведенческие индикаторы**: Анализ действий персонажа в эмоционально сложных ситуациях
- **Использование речевых паттернов**: Эмоциональная лексика и способы выражения чувств
- **Анализ конфликтных ситуаций**: Способы разрешения межличностных проблем

### При отсутствии важных данных (🟡)
- **Культурные и возрастные нормы**: Типичные паттерны EQ для социальной группы
- **Профессиональные требования**: EQ-компетенции, необходимые для роли персонажа
- **Литературные архетипы**: Классические модели эмоционально интеллектных персонажей

### При отсутствии полезных данных (🟢)
- **Общие психологические принципы**: Универсальные закономерности развития EQ
- **Социальный контекст**: Влияние среды на эмоциональное поведение
- **Жанровые конвенции**: Типичные проявления EQ в данном литературном жанре

## Валидация качества данных

### Критерии достоверности
- **Поведенческая согласованность**: Соответствие эмоциональных реакций ситуациям
- **Развитие персонажа**: Эволюция EQ на протяжении произведения
- **Межличностная валидность**: Реакции других персонажей на эмоциональное поведение
- **Контекстуальная адекватность**: Соответствие культурным и социальным нормам

### Индикаторы качества
- **Детализация эмоциональных описаний**: Богатство эмоциональной палитры
- **Сложность межличностных взаимодействий**: Многослойность отношений
- **Реалистичность эмоциональных реакций**: Психологическая правдоподобность
- **Консистентность характера**: Стабильность эмоциональных паттернов

## Особые требования к обработке

### Эмоциональная чувствительность
- Деликатное обращение с травматическим опытом
- Уважение к культурным различиям в эмоциональном выражении
- Избежание стереотипизации эмоциональных реакций

### Контекстуальная адаптация
- Учет исторического периода произведения
- Адаптация к жанровым особенностям
- Интеграция с общей психологической картиной персонажа

### Практическая применимость
- Фокус на актерски полезных инсайтах
- Конкретные техники развития EQ для роли
- Интеграция с другими аспектами характера персонажа
