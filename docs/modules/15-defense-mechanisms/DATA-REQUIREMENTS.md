# Требования к входным данным для модуля "Защитные механизмы психики"

## Обзор

Модуль защитных механизмов требует глубокого анализа стрессовых реакций, способов совладания с угрозами и паттернов избегания болезненных переживаний. Основой для выявления защит служат реакции персонажа в конфликтных ситуациях, способы искажения реальности и неосознаваемые стратегии психологической самозащиты.

## 🔴 Критически важные данные

### 1. Внутренние конфликты и стрессовые реакции
**Источник**: 🎭 Модуль 4 (внутренние конфликты)
```json
{
  "stress_conflict_patterns": {
    "primary_stressors": [
      {
        "stressor_type": "identity_threat|relationship_loss|failure|rejection",
        "intensity": 0.9,
        "frequency": "constant|frequent|occasional|rare",
        "triggers": ["criticism", "abandonment", "responsibility", "intimacy"]
      }
    ],
    "conflict_responses": {
      "avoidance_patterns": ["denial", "distraction", "withdrawal", "substance_use"],
      "confrontation_style": "aggressive|passive|assertive|passive_aggressive",
      "resolution_attempts": ["rationalization", "blame_others", "self_punishment", "seeking_help"],
      "stress_tolerance": 0.3
    },
    "defense_activation": {
      "early_warning_signs": ["irritability", "fatigue", "confusion", "numbness"],
      "escalation_pattern": "gradual|sudden|cyclical|unpredictable",
      "recovery_time": "minutes|hours|days|weeks",
      "effectiveness": 0.6
    }
  }
}
```

**Описание**: Внутренние конфликты являются главным источником активации защитных механизмов, показывая что именно угрожает персонажу.

**Критичность**: БЕЗ ЭТОГО МОДУЛЬ НЕ РАБОТАЕТ - защиты проявляются только в ответ на психологические угрозы.

### 2. Эмоциональные защитные реакции
**Источник**: 🎭 Модуль 2 (эмоциональный профиль)
```json
{
  "emotional_defenses": {
    "emotion_suppression": {
      "suppressed_emotions": ["anger", "sadness", "fear", "shame", "guilt"],
      "suppression_methods": ["intellectualization", "minimization", "numbing", "displacement"],
      "breakthrough_moments": ["unexpected_tears", "explosive_anger", "panic_attacks"],
      "suppression_effectiveness": 0.7
    },
    "emotional_substitution": {
      "original_emotion": "fear",
      "substitute_emotion": "anger",
      "substitution_triggers": ["vulnerability", "helplessness", "dependency"],
      "awareness_level": "unconscious|preconscious|conscious"
    },
    "emotional_regulation": {
      "regulation_strategies": ["distraction", "reappraisal", "suppression", "expression"],
      "regulation_success": 0.5,
      "dysregulation_signs": ["mood_swings", "emotional_numbness", "inappropriate_affect"],
      "recovery_patterns": ["slow_gradual", "quick_bounce", "prolonged_distress"]
    }
  }
}
```

**Описание**: Эмоциональные защиты показывают, как персонаж избегает болезненных чувств и регулирует аффективные состояния.

**Критичность**: 85% - эмоциональные защиты составляют основу защитной системы личности.

### 3. Межличностные защитные паттерны
**Источник**: 🎭 Модуль 6 (отношения с персонажами)
```json
{
  "interpersonal_defenses": {
    "relationship_protection": {
      "intimacy_avoidance": ["emotional_distance", "superficial_communication", "role_playing", "humor_deflection"],
      "control_mechanisms": ["manipulation", "dominance", "submission", "caretaking"],
      "boundary_patterns": "rigid|flexible|nonexistent|inconsistent",
      "trust_issues": 0.8
    },
    "social_defenses": {
      "projection_targets": ["authority_figures", "romantic_partners", "competitors", "subordinates"],
      "projected_qualities": ["anger", "weakness", "sexuality", "aggression"],
      "social_roles": ["victim", "rescuer", "persecutor", "clown"],
      "group_behavior": "conforming|rebellious|isolating|attention_seeking"
    },
    "conflict_defenses": {
      "conflict_avoidance": ["people_pleasing", "withdrawal", "topic_changing", "humor"],
      "conflict_escalation": ["blame", "criticism", "threats", "ultimatums"],
      "resolution_blocks": ["stubbornness", "victimization", "intellectualization"],
      "repair_attempts": "frequent|rare|never|inappropriate"
    }
  }
}
```

**Описание**: Межличностные защиты показывают, как персонаж защищается в отношениях с другими людьми.

**Критичность**: 80% - большинство защит проявляются в социальном контексте.

### 4. Когнитивные защиты и искажения
**Источник**: 🎭 Модуль 14 (психотип личности) + 🎭 Модуль 19 (когнитивные искажения)
```json
{
  "cognitive_defenses": {
    "reality_distortion": {
      "denial_patterns": ["selective_attention", "memory_gaps", "fact_minimization"],
      "rationalization_themes": ["good_intentions", "circumstances", "others_fault", "necessity"],
      "intellectualization": ["emotional_detachment", "abstract_thinking", "analysis_paralysis"],
      "distortion_consistency": 0.8
    },
    "attribution_defenses": {
      "external_attribution": ["bad_luck", "others_actions", "circumstances", "system_fault"],
      "internal_attribution": ["self_blame", "personal_inadequacy", "character_flaws"],
      "attribution_bias": "self_serving|self_defeating|realistic|inconsistent",
      "responsibility_avoidance": 0.7
    },
    "cognitive_flexibility": {
      "rigidity_areas": ["beliefs", "methods", "relationships", "self_concept"],
      "flexibility_areas": ["tactics", "opinions", "preferences", "goals"],
      "adaptation_speed": "fast|moderate|slow|resistant",
      "learning_from_feedback": 0.4
    }
  }
}
```

**Описание**: Когнитивные защиты показывают, как персонаж искажает восприятие реальности для защиты от угроз.

**Критичность**: 75% - мыслительные защиты определяют способы интерпретации угрожающей информации.

## 🟡 Желательные данные

### 5. Физические проявления защит
**Источник**: 🎭 Модуль 1 (физический портрет)
```json
{
  "somatic_defenses": {
    "body_armor": {
      "tension_patterns": ["shoulder_tension", "jaw_clenching", "chest_tightness", "stomach_knots"],
      "posture_defenses": ["closed_posture", "rigid_stance", "protective_gestures"],
      "breathing_patterns": ["shallow", "held", "rapid", "irregular"],
      "movement_restrictions": ["limited_gestures", "controlled_movements", "frozen_positions"]
    },
    "psychosomatic_symptoms": {
      "stress_symptoms": ["headaches", "fatigue", "digestive_issues", "sleep_problems"],
      "conversion_symptoms": ["numbness", "paralysis", "blindness", "muteness"],
      "symptom_timing": ["stress_onset", "conflict_related", "anniversary_reactions"],
      "secondary_gains": ["attention", "avoidance", "control", "care"]
    }
  }
}
```

**Описание**: Физические проявления защит показывают, как тело участвует в психологической защите.

**Критичность**: 60% - соматические защиты дополняют психологические механизмы.

### 6. Речевые защитные паттерны
**Источник**: 🎭 Модуль 3 (речевые характеристики)
```json
{
  "verbal_defenses": {
    "speech_modifications": {
      "topic_avoidance": ["subject_changes", "vague_responses", "silence", "deflection"],
      "emotional_distancing": ["third_person", "passive_voice", "intellectualization", "humor"],
      "verbal_aggression": ["sarcasm", "criticism", "blame", "threats"],
      "speech_disruptions": ["stuttering", "word_finding", "tangential_speech", "muteness"]
    },
    "communication_defenses": {
      "information_control": ["selective_disclosure", "lies", "omissions", "misdirection"],
      "relationship_management": ["flattery", "manipulation", "intimidation", "withdrawal"],
      "self_protection": ["self_deprecation", "grandiosity", "victimization", "martyrdom"],
      "reality_negotiation": ["gaslighting", "reframing", "minimizing", "exaggerating"]
    }
  }
}
```

**Описание**: Речевые защиты показывают, как персонаж использует язык для психологической самозащиты.

**Критичность**: 55% - вербальные защиты являются важным каналом защитного поведения.

### 7. Биографические корни защит
**Источник**: 🎭 Модуль 7 (биография и предыстория)
```json
{
  "defense_origins": {
    "childhood_trauma": {
      "trauma_types": ["abuse", "neglect", "loss", "medical", "war"],
      "age_of_onset": "early_childhood|middle_childhood|adolescence",
      "trauma_severity": "mild|moderate|severe|complex",
      "protective_responses": ["dissociation", "compliance", "aggression", "withdrawal"]
    },
    "family_patterns": {
      "family_defenses": ["denial", "secrets", "scapegoating", "enmeshment"],
      "learned_defenses": ["modeling", "reinforcement", "survival_necessity"],
      "family_roles": ["hero", "scapegoat", "lost_child", "mascot"],
      "intergenerational_transmission": 0.8
    },
    "developmental_adaptations": {
      "adaptive_value": "high|medium|low|maladaptive",
      "context_specificity": "family|school|peers|society",
      "flexibility": "rigid|moderate|flexible",
      "evolution_over_time": "strengthened|weakened|transformed|stable"
    }
  }
}
```

**Описание**: Биографические данные объясняют происхождение и развитие защитных механизмов.

**Критичность**: 50% - понимание корней защит помогает в их интерпретации.

### 8. Социальный статус и защитные стратегии
**Источник**: 🎭 Модуль 8 (социальный статус)
```json
{
  "status_defenses": {
    "status_protection": {
      "status_threats": ["demotion", "public_failure", "social_rejection", "competence_questioning"],
      "protective_strategies": ["impression_management", "blame_deflection", "credit_claiming", "alliance_building"],
      "status_anxiety": 0.7,
      "compensation_behaviors": ["overwork", "perfectionism", "aggression", "withdrawal"]
    },
    "role_defenses": {
      "professional_persona": ["competence_mask", "authority_display", "emotional_control"],
      "social_masks": ["people_pleaser", "tough_guy", "victim", "hero"],
      "role_conflicts": ["authentic_self_vs_role", "multiple_role_demands"],
      "mask_maintenance_cost": 0.8
    }
  }
}
```

**Описание**: Социальный статус создает специфические угрозы и соответствующие защитные стратегии.

**Критичность**: 45% - статусные защиты важны для понимания социального поведения.

## 🔵 Дополнительные компоненты

### 9. Ключевые сцены активации защит
**Источник**: 🎭 Модуль 9 (ключевые сцены)
```json
{
  "defense_activation_scenes": {
    "trigger_scenes": [
      {
        "scene_type": "confrontation|loss|failure|intimacy|criticism",
        "defense_response": "denial|projection|withdrawal|aggression|intellectualization",
        "activation_speed": "immediate|gradual|delayed",
        "intensity": 0.9,
        "effectiveness": 0.6,
        "consequences": ["relationship_damage", "problem_avoidance", "temporary_relief"]
      }
    ],
    "defense_evolution": [
      {
        "early_defense": "denial",
        "later_defense": "rationalization",
        "transition_trigger": "evidence_accumulation",
        "adaptation_success": 0.4
      }
    ]
  }
}
```

**Описание**: Ключевые сцены показывают конкретные моменты активации и эволюции защитных механизмов.

**Критичность**: 40% - конкретные примеры защитного поведения в действии.

### 10. Мотивационные защиты
**Источник**: 🎭 Модуль 5 (мотивация и цели)
```json
{
  "motivational_defenses": {
    "goal_protection": {
      "threatened_goals": ["achievement", "relationships", "security", "autonomy"],
      "protective_strategies": ["goal_modification", "effort_reduction", "blame_externalization"],
      "motivation_maintenance": ["self_handicapping", "excuse_making", "goal_substitution"],
      "failure_processing": "denial|minimization|externalization|learning"
    },
    "self_concept_defenses": {
      "identity_threats": ["competence", "likability", "morality", "uniqueness"],
      "protective_responses": ["self_enhancement", "downward_comparison", "selective_attention"],
      "self_esteem_regulation": ["grandiosity", "self_deprecation", "external_validation_seeking"],
      "identity_flexibility": 0.3
    }
  }
}
```

**Описание**: Мотивационные защиты показывают, как персонаж защищает свои цели и самооценку.

**Критичность**: 35% - защита мотивационной сферы важна для понимания поведения.

### 11. Актерские задачи и защитные механизмы
**Источник**: 🎭 Модуль 10 (актерские задачи)
```json
{
  "acting_defense_correlation": {
    "defense_obstacles": [
      {
        "acting_task": "express_vulnerability",
        "defense_interference": "emotional_numbing",
        "breakthrough_method": "gradual_exposure",
        "success_indicators": ["tears", "voice_tremor", "body_softening"]
      }
    ],
    "defense_as_tool": [
      {
        "scene_requirement": "hide_guilt",
        "useful_defense": "rationalization",
        "implementation": "logical_justification",
        "authenticity_markers": ["slight_hesitation", "over_explanation", "defensive_tone"]
      }
    ]
  }
}
```

**Описание**: Связь между защитными механизмами и актерскими задачами для практического применения.

**Критичность**: 30% - практическое использование знаний о защитах в актерской работе.

### 12. Психологические теории защитных механизмов
**Источник**: 📚 База психологических знаний
```json
{
  "theoretical_framework": {
    "psychoanalytic_defenses": {
      "freudian_defenses": ["repression", "projection", "displacement", "sublimation"],
      "anna_freud_classification": ["primitive", "neurotic", "mature"],
      "object_relations_defenses": ["splitting", "projective_identification", "idealization"],
      "ego_psychology": ["defense_hierarchy", "adaptive_function", "pathological_use"]
    },
    "cognitive_defenses": {
      "cognitive_dissonance": ["attitude_change", "belief_modification", "selective_exposure"],
      "attribution_theory": ["self_serving_bias", "fundamental_attribution_error"],
      "schema_protection": ["assimilation", "accommodation", "schema_maintenance"],
      "information_processing": ["selective_attention", "biased_interpretation", "memory_distortion"]
    },
    "modern_approaches": {
      "attachment_defenses": ["deactivation", "hyperactivation", "disorganization"],
      "trauma_defenses": ["dissociation", "numbing", "hypervigilance", "avoidance"],
      "emotion_regulation": ["suppression", "reappraisal", "distraction", "acceptance"],
      "coping_strategies": ["problem_focused", "emotion_focused", "avoidance_focused"]
    }
  }
}
```

**Описание**: Теоретические основы различных подходов к пониманию защитных механизмов.

**Критичность**: 25% - научная обоснованность анализа защитных механизмов.

## 📊 Приоритетность данных

### Критически важные (модуль НЕ работает без них):
1. **Внутренние конфликты (Модуль 4)** - 90% критичности - источники стресса и активации защит
2. **Эмоциональные защиты (Модуль 2)** - 85% критичности - основные эмоциональные защитные реакции
3. **Межличностные защиты (Модуль 6)** - 80% критичности - защиты в отношениях с другими
4. **Когнитивные защиты (Модули 14, 19)** - 75% критичности - мыслительные защитные механизмы

### Сильно влияют на качество:
5. **Физические проявления (Модуль 1)** - 60% важности - соматические аспекты защит
6. **Речевые защиты (Модуль 3)** - 55% важности - вербальные защитные паттерны
7. **Биографические корни (Модуль 7)** - 50% важности - происхождение защитных механизмов
8. **Статусные защиты (Модуль 8)** - 45% важности - социальные защитные стратегии

### Обогащают анализ:
9. **Ключевые сцены (Модуль 9)** - 40% важности - конкретные примеры активации защит
10. **Мотивационные защиты (Модуль 5)** - 35% важности - защита целей и самооценки
11. **Актерские задачи (Модуль 10)** - 30% важности - практическое применение знаний о защитах
12. **Психологические теории** - 25% важности - научная обоснованность анализа

## 🔗 Граф зависимостей данных

```mermaid
graph TD
    %% Центральный модуль
    DM[🎭 Модуль 15<br/>Защитные механизмы]
    
    %% Критически важные модули
    subgraph "🔴 Критически важные"
        M4[🎭 Модуль 4<br/>Внутренние конфликты]
        M2[🎭 Модуль 2<br/>Эмоциональный профиль]
        M6[🎭 Модуль 6<br/>Отношения персонажей]
        M14[🎭 Модуль 14<br/>Психотип личности]
        M19[🎭 Модуль 19<br/>Когнитивные искажения]
    end
    
    %% Важные модули
    subgraph "🟡 Сильно влияют на качество"
        M1[🎭 Модуль 1<br/>Физический портрет]
        M3[🎭 Модуль 3<br/>Речевые характеристики]
        M7[🎭 Модуль 7<br/>Биография]
        M8[🎭 Модуль 8<br/>Социальный статус]
    end
    
    %% Обогащающие модули
    subgraph "🟢 Обогащают анализ"
        M9[🎭 Модуль 9<br/>Ключевые сцены]
        M5[🎭 Модуль 5<br/>Мотивация и цели]
        M10[🎭 Модуль 10<br/>Актерские задачи]
    end
    
    %% Внешние источники
    subgraph "📚 Внешние источники"
        PsychoTheory[📚 Психологические<br/>теории защит]
        TraumaDB[📚 База данных<br/>травм и ПТСР]
        CopingDB[📚 Стратегии<br/>совладания]
    end
    
    %% Критические связи (красные)
    M4 --> |Стрессовые реакции<br/>90% критичности| DM
    M2 --> |Эмоциональные защиты<br/>85% критичности| DM
    M6 --> |Межличностные защиты<br/>80% критичности| DM
    M14 --> |Типичные защиты психотипа<br/>75% критичности| DM
    M19 --> |Когнитивные защиты<br/>75% критичности| DM
    
    %% Важные связи (желтые)
    M1 --> |Соматические защиты<br/>60% важности| DM
    M3 --> |Речевые защиты<br/>55% важности| DM
    M7 --> |Биографические корни<br/>50% важности| DM
    M8 --> |Статусные защиты<br/>45% важности| DM
    
    %% Обогащающие связи (зеленые)
    M9 --> |Сцены активации защит<br/>40% важности| DM
    M5 --> |Мотивационные защиты<br/>35% важности| DM
    M10 --> |Практическое применение<br/>30% важности| DM
    
    %% Внешние связи (серые)
    PsychoTheory --> |Теоретические основы<br/>25% важности| DM
    TraumaDB --> |Травматические защиты<br/>20% важности| DM
    CopingDB --> |Стратегии совладания<br/>20% важности| DM
    
    %% Стилизация
    classDef critical fill:#ffebee,stroke:#d32f2f,stroke-width:3px
    classDef important fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef helpful fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    classDef external fill:#f5f5f5,stroke:#757575,stroke-width:1px
    classDef target fill:#e3f2fd,stroke:#1976d2,stroke-width:4px
    
    class M4,M2,M6,M14,M19 critical
    class M1,M3,M7,M8 important
    class M9,M5,M10 helpful
    class PsychoTheory,TraumaDB,CopingDB external
    class DM target
```

### Приоритет зависимостей

#### 🔴 Критически важные (без них модуль не работает):
1. **🎭 Модуль 4 (Внутренние конфликты)** - стрессовые реакции и источники активации защит (90%)
2. **🎭 Модуль 2 (Эмоциональный профиль)** - эмоциональные защитные реакции и регуляция (85%)
3. **🎭 Модуль 6 (Отношения персонажей)** - межличностные защитные паттерны (80%)
4. **🎭 Модуль 14 (Психотип личности)** - типичные защиты для данного психотипа (75%)
5. **🎭 Модуль 19 (Когнитивные искажения)** - мыслительные защитные механизмы (75%)

#### 🟡 Сильно влияют на качество:
6. **🎭 Модуль 1 (Физический портрет)** - соматические проявления защитных механизмов (60%)
7. **🎭 Модуль 3 (Речевые характеристики)** - вербальные защитные паттерны (55%)
8. **🎭 Модуль 7 (Биография)** - биографические корни защитных механизмов (50%)
9. **🎭 Модуль 8 (Социальный статус)** - статусные защитные стратегии (45%)

#### 🟢 Обогащают анализ:
10. **🎭 Модуль 9 (Ключевые сцены)** - конкретные сцены активации защитных механизмов (40%)
11. **🎭 Модуль 5 (Мотивация и цели)** - мотивационные защиты и защита самооценки (35%)
12. **🎭 Модуль 10 (Актерские задачи)** - практическое применение знаний о защитах (30%)

#### 📚 Внешние обогащающие источники:
13. **Психологические теории защит** - научные основы понимания защитных механизмов (25%)
14. **База данных травм и ПТСР** - специфические травматические защиты (20%)
15. **Стратегии совладания** - современные подходы к копинг-механизмам (20%)

### Последовательность обработки

```
1. Сбор данных о стрессовых реакциях и конфликтах (Модуль 4)
     ↓
2. Анализ эмоциональных и межличностных защит (Модули 2, 6)
     ↓
3. Определение когнитивных защитных паттернов (Модули 14, 19)
     ↓
4. Интеграция физических и речевых проявлений (Модули 1, 3)
     ↓
5. Анализ биографических корней и социальных факторов (Модули 7, 8)
     ↓
6. Обогащение конкретными примерами и практическими задачами (Модули 9, 5, 10)
     ↓
7. Финальная классификация защитных механизмов и рекомендации
```

**Вывод**: Модуль защитных механизмов критически зависит от качественного анализа стрессовых реакций и конфликтных ситуаций (модули 4, 2, 6) и значительно обогащается когнитивными, физическими и биографическими данными. Без базовых данных о том, как персонаж реагирует на угрозы, выявление защитных механизмов невозможно, но дополнительные источники повышают точность классификации и практическую ценность анализа для актера.
