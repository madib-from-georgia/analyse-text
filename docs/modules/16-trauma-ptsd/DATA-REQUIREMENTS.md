# Требования к входным данным для модуля "Травмы и посттравматические реакции"

## Обзор

Модуль травм и посттравматических реакций требует комплексного анализа жизненного опыта, биографических событий, защитных механизмов и их влияния на эмоциональное и поведенческое функционирование. Основой для выявления травматического воздействия служат значимые жизненные события, их эмоциональные последствия и адаптивные стратегии совладания.

## 🔴 Критически важные данные

### 1. Биографические травматические события
**Источник**: 🎭 Модуль 7 (биография и предыстория)
```json
{
  "traumatic_events": {
    "acute_traumas": [
      {
        "event_type": "death_of_loved_one|accident|violence|natural_disaster|medical_trauma",
        "age_at_occurrence": 25,
        "severity": "mild|moderate|severe|extreme",
        "duration": "single_event|brief_series|extended_period",
        "witnesses_present": true,
        "support_available": false,
        "immediate_response": "shock|denial|panic|dissociation|numbness"
      }
    ],
    "chronic_traumas": [
      {
        "trauma_type": "emotional_neglect|physical_abuse|sexual_abuse|bullying|poverty",
        "onset_age": 8,
        "duration_years": 5,
        "frequency": "daily|weekly|monthly|sporadic",
        "perpetrator_relationship": "parent|sibling|peer|stranger|authority_figure",
        "disclosure_history": "never_disclosed|delayed_disclosure|immediate_disclosure"
      }
    ],
    "developmental_traumas": {
      "attachment_disruptions": ["separation_from_caregiver", "inconsistent_caregiving", "role_reversal"],
      "critical_period_impacts": ["infancy", "early_childhood", "adolescence"],
      "developmental_arrests": ["emotional", "social", "cognitive"],
      "compensatory_adaptations": ["hypervigilance", "people_pleasing", "emotional_shutdown"]
    }
  }
}
```

**Описание**: Биографические травматические события являются основой для понимания источников посттравматических реакций.

**Критичность**: БЕЗ ЭТОГО МОДУЛЬ НЕ РАБОТАЕТ - травматические реакции всегда связаны с конкретными жизненными событиями.

### 2. Защитные механизмы и копинг-стратегии
**Источник**: 🎭 Модуль 15 (защитные механизмы)
```json
{
  "trauma_related_defenses": {
    "dissociative_defenses": {
      "depersonalization": 0.7,
      "derealization": 0.5,
      "emotional_numbing": 0.8,
      "memory_fragmentation": 0.6,
      "identity_confusion": 0.4
    },
    "avoidance_strategies": {
      "situational_avoidance": ["crowds", "medical_settings", "intimate_relationships"],
      "cognitive_avoidance": ["thought_suppression", "distraction", "intellectualization"],
      "emotional_avoidance": ["substance_use", "workaholism", "compulsive_behaviors"],
      "avoidance_effectiveness": 0.6
    },
    "hypervigilance_patterns": {
      "threat_scanning": "constant|frequent|situational",
      "startle_response": "exaggerated|normal|diminished",
      "sleep_disturbances": ["difficulty_falling_asleep", "frequent_awakening", "nightmares"],
      "concentration_problems": 0.8
    },
    "control_mechanisms": {
      "environmental_control": ["rigid_routines", "safety_behaviors", "escape_planning"],
      "interpersonal_control": ["emotional_distance", "dominance", "submission"],
      "self_control": ["perfectionism", "self_punishment", "emotional_restriction"],
      "control_compulsivity": 0.7
    }
  }
}
```

**Описание**: Защитные механизмы показывают, как персонаж справляется с травматическими воспоминаниями и их последствиями.

**Критичность**: 85% - защитные стратегии являются ключевыми индикаторами травматического воздействия.

### 3. Эмоциональные последствия травмы
**Источник**: 🎭 Модуль 2 (эмоциональный профиль)
```json
{
  "trauma_emotional_impact": {
    "core_trauma_emotions": {
      "shame": 0.9,
      "guilt": 0.7,
      "helplessness": 0.8,
      "rage": 0.6,
      "terror": 0.5,
      "grief": 0.8
    },
    "emotional_dysregulation": {
      "intensity_problems": "overwhelming|numbing|fluctuating",
      "duration_issues": "prolonged|brief_intense|chronic_low_level",
      "trigger_sensitivity": 0.9,
      "recovery_difficulty": 0.8,
      "emotional_flooding": "frequent|occasional|rare"
    },
    "mood_disturbances": {
      "depression_symptoms": ["hopelessness", "worthlessness", "anhedonia", "fatigue"],
      "anxiety_symptoms": ["panic_attacks", "generalized_worry", "phobias", "social_anxiety"],
      "mood_swings": "rapid|gradual|stable",
      "suicidal_ideation": "none|passive|active|with_plan"
    },
    "emotional_triggers": [
      {
        "trigger_type": "sensory|situational|interpersonal|anniversary",
        "trigger_description": "loud_noises|medical_settings|authority_figures|date_of_trauma",
        "reaction_intensity": 0.8,
        "reaction_duration": "minutes|hours|days",
        "recovery_pattern": "quick|gradual|prolonged"
      }
    ]
  }
}
```

**Описание**: Эмоциональные последствия травмы показывают глубину и характер травматического воздействия.

**Критичность**: 80% - эмоциональная дисрегуляция является центральным признаком травматизации.

### 4. Внутренние конфликты, связанные с травмой
**Источник**: 🎭 Модуль 4 (внутренние конфликты)
```json
{
  "trauma_related_conflicts": {
    "identity_conflicts": {
      "victim_vs_survivor": 0.7,
      "damaged_vs_whole": 0.8,
      "powerless_vs_empowered": 0.6,
      "isolated_vs_connected": 0.9
    },
    "trust_conflicts": {
      "trust_vs_safety": 0.8,
      "intimacy_vs_protection": 0.7,
      "openness_vs_vulnerability": 0.9,
      "dependence_vs_independence": 0.6
    },
    "meaning_conflicts": {
      "fairness_vs_reality": 0.8,
      "control_vs_acceptance": 0.7,
      "hope_vs_despair": 0.6,
      "future_vs_past": 0.5
    },
    "responsibility_conflicts": {
      "self_blame_vs_perpetrator_blame": 0.9,
      "guilt_vs_innocence": 0.8,
      "shame_vs_self_compassion": 0.7,
      "punishment_vs_healing": 0.6
    }
  }
}
```

**Описание**: Внутренние конфликты отражают борьбу с последствиями травматического опыта.

**Критичность**: 75% - травматические конфликты определяют внутреннюю динамику персонажа.

## 🟡 Желательные данные

### 5. Физические проявления травмы
**Источник**: 🎭 Модуль 1 (физический портрет)
```json
{
  "somatic_trauma_manifestations": {
    "chronic_pain": {
      "pain_locations": ["head", "neck", "back", "stomach", "chest"],
      "pain_intensity": 0.7,
      "pain_triggers": ["stress", "memories", "anniversaries"],
      "pain_pattern": "constant|intermittent|cyclical"
    },
    "autonomic_symptoms": {
      "hyperarousal": ["rapid_heartbeat", "sweating", "trembling", "hyperventilation"],
      "hypoarousal": ["fatigue", "numbness", "disconnection", "low_energy"],
      "sleep_disturbances": ["insomnia", "nightmares", "early_awakening", "restless_sleep"],
      "appetite_changes": "increased|decreased|irregular|normal"
    },
    "body_memory": {
      "trauma_stored_locations": ["shoulders", "chest", "stomach", "throat"],
      "body_flashbacks": "frequent|occasional|rare",
      "somatic_triggers": ["touch", "position", "movement", "restriction"],
      "body_awareness": "hyperaware|disconnected|fluctuating"
    },
    "self_harm_indicators": {
      "cutting_scars": "visible|hidden|healed",
      "burn_marks": "accidental|intentional|unclear",
      "bruising_patterns": "self_inflicted|accident_prone|unclear_origin",
      "neglect_signs": ["poor_hygiene", "untreated_injuries", "malnutrition"]
    }
  }
}
```

**Описание**: Физические проявления показывают, как травма воздействует на тело и соматические процессы.

**Критичность**: 65% - соматические симптомы являются важными индикаторами травматизации.

### 6. Речевые индикаторы травмы
**Источник**: 🎭 Модуль 3 (речевые характеристики)
```json
{
  "trauma_speech_patterns": {
    "narrative_disruptions": {
      "memory_gaps": "frequent|occasional|specific_events",
      "fragmented_stories": 0.8,
      "timeline_confusion": 0.6,
      "dissociative_speech": "present|absent|situational"
    },
    "emotional_speech_markers": {
      "flat_affect": 0.7,
      "emotional_flooding": 0.5,
      "inappropriate_laughter": 0.3,
      "voice_changes": ["whisper", "monotone", "childlike", "aggressive"]
    },
    "avoidance_speech": {
      "topic_deflection": "subtle|obvious|aggressive",
      "minimization_language": ["it_wasnt_that_bad", "others_had_it_worse", "im_fine"],
      "dissociative_language": ["it_happened_to_someone_else", "like_watching_movie"],
      "silence_patterns": "selective|general|trauma_specific"
    },
    "hypervigilance_speech": {
      "threat_assessment": "constant|frequent|situational",
      "safety_checking": "verbal|nonverbal|both",
      "escape_planning": "overt|covert|absent",
      "boundary_testing": "aggressive|passive|absent"
    }
  }
}
```

**Описание**: Речевые паттерны отражают когнитивные и эмоциональные последствия травмы.

**Критичность**: 60% - речевые индикаторы помогают выявить скрытые аспекты травматизации.

### 7. Отношения и привязанность после травмы
**Источник**: 🎭 Модуль 6 (отношения с персонажами)
```json
{
  "trauma_relationship_impact": {
    "attachment_disruptions": {
      "trust_issues": 0.9,
      "intimacy_fears": 0.8,
      "abandonment_anxiety": 0.7,
      "engulfment_fears": 0.6
    },
    "interpersonal_patterns": {
      "revictimization": "frequent|occasional|avoided",
      "caretaking_compulsion": 0.7,
      "isolation_tendency": 0.8,
      "boundary_problems": "too_rigid|too_loose|inconsistent"
    },
    "relationship_triggers": {
      "authority_figures": 0.8,
      "intimate_partners": 0.7,
      "same_gender_as_perpetrator": 0.9,
      "similar_characteristics": 0.6
    },
    "healing_relationships": {
      "therapeutic_alliance": "strong|weak|ambivalent",
      "supportive_friendships": "present|absent|limited",
      "family_support": "available|unavailable|complicated",
      "community_connection": "integrated|isolated|selective"
    }
  }
}
```

**Описание**: Влияние травмы на способность формировать и поддерживать отношения.

**Критичность**: 55% - межличностные последствия травмы важны для понимания социального функционирования.

### 8. Психотип и травматическая уязвимость
**Источник**: 🎭 Модуль 14 (психотип личности)
```json
{
  "personality_trauma_interaction": {
    "pre_trauma_personality": {
      "resilience_factors": ["optimism", "social_support", "coping_skills", "meaning_making"],
      "vulnerability_factors": ["neuroticism", "perfectionism", "people_pleasing", "isolation"],
      "protective_traits": ["assertiveness", "self_efficacy", "emotional_regulation"],
      "risk_traits": ["impulsivity", "emotional_instability", "external_locus_control"]
    },
    "trauma_personality_changes": {
      "increased_neuroticism": 0.8,
      "decreased_openness": 0.6,
      "altered_conscientiousness": 0.4,
      "changed_extraversion": 0.7,
      "modified_agreeableness": 0.5
    },
    "coping_style_match": {
      "personality_coping_fit": "good|poor|mixed",
      "adaptive_strategies": ["problem_solving", "social_support", "meaning_making"],
      "maladaptive_strategies": ["avoidance", "rumination", "self_blame"],
      "coping_flexibility": 0.4
    }
  }
}
```

**Описание**: Взаимодействие между типом личности и травматическим опытом.

**Критичность**: 50% - личностные факторы влияют на восприятие и переработку травмы.

## 🔵 Дополнительные компоненты

### 9. Социальный статус и травматическое воздействие
**Источник**: 🎭 Модуль 8 (социальный статус)
```json
{
  "status_trauma_interaction": {
    "status_related_traumas": {
      "discrimination": ["racial", "gender", "class", "religious"],
      "oppression": ["systemic", "institutional", "interpersonal"],
      "status_loss": ["demotion", "bankruptcy", "social_rejection"],
      "privilege_guilt": ["survivor_guilt", "class_guilt", "racial_guilt"]
    },
    "trauma_status_impact": {
      "status_decline": 0.7,
      "social_isolation": 0.8,
      "economic_consequences": 0.6,
      "reputation_damage": 0.5
    },
    "recovery_resources": {
      "financial_resources": "abundant|adequate|limited|absent",
      "social_capital": "high|medium|low|depleted",
      "institutional_support": "available|limited|hostile",
      "cultural_acceptance": "supportive|neutral|stigmatizing"
    }
  }
}
```

**Описание**: Влияние социального статуса на травматический опыт и восстановление.

**Критичность**: 45% - социальные факторы значительно влияют на травматизацию и исцеление.

### 10. Мотивация и цели после травмы
**Источник**: 🎭 Модуль 5 (мотивация и цели)
```json
{
  "post_trauma_motivation": {
    "survival_goals": {
      "safety_seeking": 0.9,
      "threat_avoidance": 0.8,
      "control_restoration": 0.7,
      "predictability_need": 0.8
    },
    "meaning_making": {
      "purpose_search": 0.6,
      "spiritual_quest": 0.4,
      "helping_others": 0.7,
      "justice_seeking": 0.5
    },
    "growth_motivation": {
      "post_traumatic_growth": 0.3,
      "resilience_building": 0.5,
      "skill_development": 0.4,
      "relationship_improvement": 0.3
    },
    "avoidance_goals": {
      "pain_avoidance": 0.9,
      "memory_suppression": 0.8,
      "trigger_elimination": 0.7,
      "responsibility_avoidance": 0.6
    }
  }
}
```

**Описание**: Как травма влияет на мотивационную сферу и жизненные цели.

**Критичность**: 40% - понимание посттравматической мотивации важно для прогнозирования поведения.

### 11. Ключевые сцены травматических реакций
**Источник**: 🎭 Модуль 9 (ключевые сцены)
```json
{
  "trauma_reaction_scenes": {
    "trigger_scenes": [
      {
        "scene_type": "anniversary|reminder|similar_situation|stress_accumulation",
        "trigger_elements": ["sensory", "emotional", "situational", "interpersonal"],
        "reaction_type": "flashback|panic|dissociation|rage|shutdown",
        "reaction_intensity": 0.9,
        "reaction_duration": "minutes|hours|days",
        "recovery_support": "present|absent|inadequate"
      }
    ],
    "breakthrough_moments": [
      {
        "breakthrough_type": "memory_recovery|emotional_release|insight|connection",
        "catalyst": "therapy|relationship|crisis|time",
        "resistance_level": 0.7,
        "integration_success": 0.4,
        "relapse_risk": 0.6
      }
    ]
  }
}
```

**Описание**: Конкретные сцены, демонстрирующие травматические реакции и процесс исцеления.

**Критичность**: 35% - сценические примеры травматических реакций для актерской работы.

### 12. Теории травмы и ПТСР
**Источник**: 📚 База психологических знаний
```json
{
  "trauma_theoretical_framework": {
    "ptsd_criteria": {
      "dsm5_criteria": ["exposure", "intrusion", "avoidance", "cognition_mood", "arousal"],
      "icd11_criteria": ["re_experiencing", "avoidance", "threat_perception"],
      "complex_ptsd": ["emotional_dysregulation", "negative_self_concept", "interpersonal_problems"],
      "developmental_trauma": ["attachment_disruption", "self_regulation", "consciousness"]
    },
    "trauma_theories": {
      "information_processing": ["dual_representation", "emotional_memory", "cognitive_processing"],
      "attachment_theory": ["internal_working_models", "attachment_styles", "caregiving_systems"],
      "neurobiology": ["amygdala_hyperactivation", "hippocampus_impairment", "prefrontal_dysfunction"],
      "social_cognitive": ["shattered_assumptions", "meaning_making", "cognitive_schemas"]
    },
    "recovery_models": {
      "phase_oriented": ["stabilization", "trauma_processing", "integration"],
      "resilience_factors": ["social_support", "meaning_making", "coping_skills", "post_traumatic_growth"],
      "therapeutic_approaches": ["trauma_focused_cbt", "emdr", "somatic_therapies", "narrative_therapy"]
    }
  }
}
```

**Описание**: Научные основы понимания травмы и посттравматических реакций.

**Критичность**: 30% - теоретическая база для научно обоснованного анализа травмы.

## 📊 Приоритетность данных

### Критически важные (модуль НЕ работает без них):
1. **Биографические травматические события (Модуль 7)** - 90% критичности - основа для выявления источников травмы
2. **Защитные механизмы (Модуль 15)** - 85% критичности - показывают способы совладания с травмой
3. **Эмоциональные последствия (Модуль 2)** - 80% критичности - отражают глубину травматического воздействия
4. **Внутренние конфликты (Модуль 4)** - 75% критичности - демонстрируют борьбу с последствиями травмы

### Сильно влияют на качество:
5. **Физические проявления (Модуль 1)** - 65% важности - соматические аспекты травматизации
6. **Речевые индикаторы (Модуль 3)** - 60% важности - вербальные признаки травмы
7. **Отношения и привязанность (Модуль 6)** - 55% важности - межличностные последствия
8. **Психотип и уязвимость (Модуль 14)** - 50% важности - личностные факторы травматизации

### Обогащают анализ:
9. **Социальный статус (Модуль 8)** - 45% важности - социальные аспекты травматизации
10. **Мотивация после травмы (Модуль 5)** - 40% важности - влияние на жизненные цели
11. **Ключевые сцены (Модуль 9)** - 35% важности - конкретные примеры травматических реакций
12. **Теории травмы** - 30% важности - научная обоснованность анализа

## 🔗 Граф зависимостей данных

```mermaid
graph TD
    %% Центральный модуль
    TR[🎭 Модуль 16<br/>Травмы и ПТСР]
    
    %% Критически важные модули
    subgraph "🔴 Критически важные"
        M7[🎭 Модуль 7<br/>Биография и предыстория]
        M15[🎭 Модуль 15<br/>Защитные механизмы]
        M2[🎭 Модуль 2<br/>Эмоциональный профиль]
        M4[🎭 Модуль 4<br/>Внутренние конфликты]
    end
    
    %% Важные модули
    subgraph "🟡 Сильно влияют на качество"
        M1[🎭 Модуль 1<br/>Физический портрет]
        M3[🎭 Модуль 3<br/>Речевые характеристики]
        M6[🎭 Модуль 6<br/>Отношения персонажей]
        M14[🎭 Модуль 14<br/>Психотип личности]
    end
    
    %% Обогащающие модули
    subgraph "🟢 Обогащают анализ"
        M8[🎭 Модуль 8<br/>Социальный статус]
        M5[🎭 Модуль 5<br/>Мотивация и цели]
        M9[🎭 Модуль 9<br/>Ключевые сцены]
    end
    
    %% Внешние источники
    subgraph "📚 Внешние источники"
        TraumaTheory[📚 Теории травмы<br/>и ПТСР]
        ClinicalDB[📚 Клинические<br/>данные]
        RecoveryDB[📚 Модели<br/>восстановления]
    end
    
    %% Критические связи (красные)
    M7 --> |Травматические события<br/>90% критичности| TR
    M15 --> |Защитные стратегии<br/>85% критичности| TR
    M2 --> |Эмоциональные последствия<br/>80% критичности| TR
    M4 --> |Травматические конфликты<br/>75% критичности| TR
    
    %% Важные связи (желтые)
    M1 --> |Соматические проявления<br/>65% важности| TR
    M3 --> |Речевые индикаторы<br/>60% важности| TR
    M6 --> |Нарушения привязанности<br/>55% важности| TR
    M14 --> |Личностная уязвимость<br/>50% важности| TR
    
    %% Обогащающие связи (зеленые)
    M8 --> |Социальные факторы<br/>45% важности| TR
    M5 --> |Посттравматическая мотивация<br/>40% важности| TR
    M9 --> |Сцены травматических реакций<br/>35% важности| TR
    
    %% Внешние связи (серые)
    TraumaTheory --> |Научные основы<br/>30% важности| TR
    ClinicalDB --> |Клинические критерии<br/>25% важности| TR
    RecoveryDB --> |Модели исцеления<br/>25% важности| TR
    
    %% Стилизация
    classDef critical fill:#ffebee,stroke:#d32f2f,stroke-width:3px
    classDef important fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef helpful fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    classDef external fill:#f5f5f5,stroke:#757575,stroke-width:1px
    classDef target fill:#e3f2fd,stroke:#1976d2,stroke-width:4px
    
    class M7,M15,M2,M4 critical
    class M1,M3,M6,M14 important
    class M8,M5,M9 helpful
    class TraumaTheory,ClinicalDB,RecoveryDB external
    class TR target
```

### Приоритет зависимостей

#### 🔴 Критически важные (без них модуль не работает):
1. **🎭 Модуль 7 (Биография и предыстория)** - травматические события в жизненной истории (90%)
2. **🎭 Модуль 15 (Защитные механизмы)** - способы совладания с травматическим опытом (85%)
3. **🎭 Модуль 2 (Эмоциональный профиль)** - эмоциональные последствия травматизации (80%)
4. **🎭 Модуль 4 (Внутренние конфликты)** - внутренняя борьба с последствиями травмы (75%)

#### 🟡 Сильно влияют на качество:
5. **🎭 Модуль 1 (Физический портрет)** - соматические проявления травматического стресса (65%)
6. **🎭 Модуль 3 (Речевые характеристики)** - вербальные индикаторы травматизации (60%)
7. **🎭 Модуль 6 (Отношения персонажей)** - нарушения привязанности и межличностные проблемы (55%)
8. **🎭 Модуль 14 (Психотип личности)** - личностные факторы уязвимости и устойчивости (50%)

#### 🟢 Обогащают анализ:
9. **🎭 Модуль 8 (Социальный статус)** - социальные факторы травматизации и восстановления (45%)
10. **🎭 Модуль 5 (Мотивация и цели)** - влияние травмы на жизненные цели и смыслы (40%)
11. **🎭 Модуль 9 (Ключевые сцены)** - конкретные сцены травматических реакций (35%)

#### 📚 Внешние обогащающие источники:
12. **Теории травмы и ПТСР** - научные основы понимания травматических процессов (30%)
13. **Клинические данные** - диагностические критерии и симптоматика (25%)
14. **Модели восстановления** - подходы к исцелению и посттравматическому росту (25%)

### Последовательность обработки

```
1. Анализ биографических травматических событий (Модуль 7)
     ↓
2. Выявление защитных механизмов и копинг-стратегий (Модуль 15)
     ↓
3. Оценка эмоциональных последствий травматизации (Модуль 2)
     ↓
4. Анализ внутренних конфликтов, связанных с травмой (Модуль 4)
     ↓
5. Интеграция физических и речевых проявлений (Модули 1, 3)
     ↓
6. Оценка влияния на отношения и личность (Модули 6, 14)
     ↓
7. Обогащение социальными и мотивационными факторами (Модули 8, 5, 9)
     ↓
8. Финальная оценка травматического воздействия и рекомендации по исцелению
```

**Вывод**: Модуль травм и посттравматических реакций критически зависит от качественного анализа биографических событий и защитных механизмов (модули 7, 15, 2, 4) и значительно обогащается дополнительными психологическими и социальными данными. Без базовых данных о травматических событиях и их эмоциональных последствиях точная оценка травматического воздействия невозможна, но дополнительные источники повышают точность диагностики и практическую ценность анализа для безопасной актерской работы с травматическим материалом.
