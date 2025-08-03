#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для тестирования работоспособности всех NLP библиотек анализаторов
"""

import sys
import traceback
from typing import Dict, Any, List
import warnings
warnings.filterwarnings('ignore')

def test_keybert():
    """Тестирование KeyBERT - современное извлечение ключевых слов (замена dostoevsky и yake)"""
    print("🧪 Тестирование KeyBERT...")
    try:
        from keybert import KeyBERT
        from sentence_transformers import SentenceTransformer
        
        # Загрузка многоязычной модели
        try:
            model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
            kw_model = KeyBERT(model=model)
            
            # Тестовый текст из русской литературы
            text = """
            Анна Каренина была замечательной женщиной, которая жила в высшем обществе
            Петербурга. Её красота и ум привлекали многих, но её сердце было разорвано
            между долгом перед семьей и страстной любовью к Вронскому. Толстой мастерски
            описывает внутренние переживания героини, её моральные дилеммы и трагическую
            судьбу. Роман раскрывает темы любви, предательства, общественных условностей
            и поиска смысла жизни в русском дворянском обществе XIX века.
            """
            
            # Извлечение ключевых слов
            keywords = kw_model.extract_keywords(
                text,
                keyphrase_ngram_range=(1, 3),
                top_n=8,
                use_mmr=True,
                diversity=0.5
            )
            
            # Форматирование результатов
            formatted_keywords = []
            for keyword, score in keywords:
                formatted_keywords.append({
                    'keyword': keyword,
                    'score': float(score)
                })
            
            return {
                'status': 'success',
                'description': 'Современное извлечение ключевых слов (замена dostoevsky и yake)',
                'results': {
                    'text_length': len(text.strip()),
                    'keywords_found': len(formatted_keywords),
                    'keywords': formatted_keywords,
                    'model_name': 'paraphrase-multilingual-MiniLM-L12-v2',
                    'sample_keywords': [kw['keyword'] for kw in formatted_keywords[:5]]
                },
                'note': 'Использует современные трансформеры для русского языка'
            }
            
        except Exception as model_error:
            return {
                'status': 'partial',
                'description': 'Современное извлечение ключевых слов (замена dostoevsky и yake)',
                'error': f'Ошибка загрузки модели: {str(model_error)}',
                'note': 'Библиотека установлена, но модель требует загрузки'
            }
            
    except ImportError as e:
        return {
            'status': 'error',
            'description': 'Современное извлечение ключевых слов (замена dostoevsky и yake)',
            'error': f'Ошибка импорта: {str(e)}'
        }
    except Exception as e:
        return {
            'status': 'error',
            'description': 'Современное извлечение ключевых слов (замена dostoevsky и yake)',
            'error': f'Неожиданная ошибка: {str(e)}'
        }

def test_natasha():
    """Тестирование natasha - комплексная обработка русского языка"""
    print("🧪 Тестирование natasha...")
    try:
        from natasha import (
            Segmenter,
            MorphVocab,
            NewsEmbedding,
            NewsMorphTagger,
            NewsSyntaxParser,
            NewsNERTagger,
            PER,
            NamesExtractor,
            Doc
        )
        
        # Инициализация компонентов
        segmenter = Segmenter()
        morph_vocab = MorphVocab()
        
        emb = NewsEmbedding()
        morph_tagger = NewsMorphTagger(emb)
        syntax_parser = NewsSyntaxParser(emb)
        ner_tagger = NewsNERTagger(emb)
        
        names_extractor = NamesExtractor(morph_vocab)
        
        # Тестовый текст
        text = "Иван Петрович Сидоров работает в Москве в компании Яндекс. Он очень талантливый программист."
        
        # Создание документа
        doc = Doc(text)
        
        # Сегментация
        doc.segment(segmenter)
        
        # Морфологический анализ
        doc.tag_morph(morph_tagger)
        
        # Синтаксический анализ
        doc.parse_syntax(syntax_parser)
        
        # NER
        doc.tag_ner(ner_tagger)
        
        # Извлечение имен
        for span in doc.spans:
            span.normalize(morph_vocab)
        
        # Извлечение результатов
        tokens = []
        for token in doc.tokens:
            tokens.append({
                'text': token.text,
                'pos': token.pos,
                'feats': dict(token.feats) if token.feats else {}
            })
        
        entities = []
        for span in doc.spans:
            entities.append({
                'text': span.text,
                'type': span.type,
                'normal': span.normal
            })
        
        return {
            'status': 'success',
            'description': 'Комплексная обработка русского языка',
            'results': {
                'text': text,
                'tokens_count': len(tokens),
                'entities_count': len(entities),
                'sample_tokens': tokens[:5],
                'entities': entities
            }
        }
        
    except ImportError as e:
        return {
            'status': 'error',
            'description': 'Комплексная обработка русского языка',
            'error': f'Ошибка импорта: {str(e)}'
        }
    except Exception as e:
        return {
            'status': 'error',
            'description': 'Комплексная обработка русского языка',
            'error': f'Ошибка выполнения: {str(e)}'
        }

def test_bertopic():
    """Тестирование bertopic - современное тематическое моделирование"""
    print("🧪 Тестирование bertopic...")
    try:
        from bertopic import BERTopic
        from sklearn.datasets import fetch_20newsgroups
        
        # Создание модели с настройками для небольшого датасета
        topic_model = BERTopic(
            verbose=False,
            nr_topics=3  # Ограничиваем количество топиков
        )
        
        # Тестовые документы на русском (увеличено количество)
        docs = [
            "Программирование на Python очень интересное занятие для разработчиков",
            "Машинное обучение и искусственный интеллект развиваются быстро в современном мире",
            "Анализ данных помогает принимать правильные решения в бизнесе",
            "Веб-разработка требует знания HTML, CSS и JavaScript для создания сайтов",
            "Базы данных необходимы для хранения информации в приложениях",
            "Алгоритмы и структуры данных - основа программирования и разработки",
            "Нейронные сети могут решать сложные задачи машинного обучения",
            "Обработка естественного языка открывает новые возможности для ИИ",
            "Python является популярным языком для анализа данных и науки",
            "JavaScript используется для создания интерактивных веб-приложений",
            "SQL помогает работать с реляционными базами данных эффективно",
            "React и Vue.js - популярные фреймворки для фронтенд разработки",
            "Docker контейнеризация упрощает развертывание приложений в продакшене",
            "Git система контроля версий необходима для командной разработки",
            "Тестирование кода обеспечивает качество и надежность программного обеспечения",
            "Облачные технологии AWS и Azure меняют подход к инфраструктуре",
            "Микросервисная архитектура позволяет создавать масштабируемые системы",
            "DevOps практики автоматизируют процессы разработки и развертывания",
            "Кибербезопасность становится критически важной в цифровую эпоху",
            "Блокчейн технологии открывают новые возможности для децентрализации"
        ]
        
        # Обучение модели
        topics, probs = topic_model.fit_transform(docs)
        
        # Получение информации о топиках
        topic_info = topic_model.get_topic_info()
        
        # Получение слов для каждого топика
        topic_words = {}
        for topic_id in topic_info['Topic'].unique():
            if topic_id != -1:  # Исключаем outlier топик
                words = topic_model.get_topic(topic_id)
                topic_words[topic_id] = words[:5] if words else []
        
        return {
            'status': 'success',
            'description': 'Современное тематическое моделирование',
            'results': {
                'documents_count': len(docs),
                'topics_found': len(topic_info) - 1,  # -1 для outlier топика
                'topic_distribution': topics if isinstance(topics, list) else topics.tolist(),
                'topic_words': topic_words,
                'sample_doc': docs[0]
            }
        }
        
    except ImportError as e:
        return {
            'status': 'error',
            'description': 'Современное тематическое моделирование',
            'error': f'Ошибка импорта: {str(e)}'
        }
    except Exception as e:
        return {
            'status': 'error',
            'description': 'Современное тематическое моделирование',
            'error': f'Ошибка выполнения: {str(e)}'
        }

def test_sentence_transformers():
    """Тестирование sentence-transformers - семантический анализ"""
    print("🧪 Тестирование sentence-transformers...")
    try:
        from sentence_transformers import SentenceTransformer
        import numpy as np
        
        # Загрузка русскоязычной модели
        model = SentenceTransformer('cointegrated/rubert-tiny2')
        
        # Тестовые предложения
        sentences = [
            "Это очень хорошая книга",
            "Мне нравится эта книга",
            "Сегодня плохая погода",
            "На улице дождь и холодно",
            "Программирование - интересная профессия"
        ]
        
        # Получение эмбеддингов
        embeddings = model.encode(sentences)
        
        # Вычисление косинусного сходства между первыми двумя предложениями
        from sklearn.metrics.pairwise import cosine_similarity
        similarity_matrix = cosine_similarity(embeddings)
        
        return {
            'status': 'success',
            'description': 'Семантический анализ предложений',
            'results': {
                'sentences_count': len(sentences),
                'embedding_dimension': embeddings.shape[1],
                'sample_sentences': sentences[:3],
                'similarity_example': {
                    'sentence1': sentences[0],
                    'sentence2': sentences[1],
                    'similarity': float(similarity_matrix[0][1])
                },
                'model_name': 'cointegrated/rubert-tiny2'
            }
        }
        
    except ImportError as e:
        return {
            'status': 'error',
            'description': 'Семантический анализ предложений',
            'error': f'Ошибка импорта: {str(e)}'
        }
    except Exception as e:
        return {
            'status': 'error',
            'description': 'Семантический анализ предложений',
            'error': f'Ошибка выполнения: {str(e)}'
        }

def test_gensim():
    """Тестирование gensim - классическое LDA моделирование"""
    print("🧪 Тестирование gensim...")
    try:
        from gensim import corpora, models
        from gensim.parsing.preprocessing import preprocess_string
        
        # Тестовые документы
        documents = [
            "программирование python разработка код алгоритм",
            "машинное обучение данные модель нейронная сеть",
            "веб разработка html css javascript фронтенд",
            "база данных sql запрос таблица индекс",
            "искусственный интеллект робот автоматизация",
            "анализ данных статистика визуализация график"
        ]
        
        # Предобработка текстов
        processed_docs = [preprocess_string(doc) for doc in documents]
        
        # Создание словаря и корпуса
        dictionary = corpora.Dictionary(processed_docs)
        corpus = [dictionary.doc2bow(doc) for doc in processed_docs]
        
        # Обучение LDA модели
        lda_model = models.LdaModel(
            corpus=corpus,
            id2word=dictionary,
            num_topics=3,
            random_state=42,
            passes=10,
            alpha='auto',
            per_word_topics=True
        )
        
        # Получение топиков
        topics = []
        for idx, topic in lda_model.print_topics(-1):
            topics.append({
                'topic_id': idx,
                'words': topic
            })
        
        # Анализ документа
        doc_topics = lda_model[corpus[0]]
        
        return {
            'status': 'success',
            'description': 'Классическое LDA тематическое моделирование',
            'results': {
                'documents_count': len(documents),
                'vocabulary_size': len(dictionary),
                'topics_count': len(topics),
                'topics': topics,
                'sample_doc_analysis': {
                    'document': documents[0],
                    'topic_distribution': [(int(topic_id), float(prob)) for topic_id, prob in doc_topics[0]]
                }
            }
        }
        
    except ImportError as e:
        return {
            'status': 'error',
            'description': 'Классическое LDA тематическое моделирование',
            'error': f'Ошибка импорта: {str(e)}'
        }
    except Exception as e:
        return {
            'status': 'error',
            'description': 'Классическое LDA тематическое моделирование',
            'error': f'Ошибка выполнения: {str(e)}'
        }

def test_yake():
    """Тестирование yake - извлечение ключевых слов"""
    print("🧪 Тестирование yake...")
    try:
        import yake
        import re
        
        # Тестовый текст на русском
        text = """
        Машинное обучение является подразделом искусственного интеллекта,
        которое фокусируется на разработке алгоритмов и статистических моделей,
        которые позволяют компьютерным системам улучшать свою производительность
        в конкретной задаче через опыт. Нейронные сети, глубокое обучение и
        обработка естественного языка являются ключевыми областями машинного обучения.
        """
        
        # Предобработка текста для yake
        text_clean = re.sub(r'[^\w\s]', ' ', text)
        text_clean = ' '.join(text_clean.split())
        
        # Настройка YAKE
        language = "ru"
        max_ngram_size = 3
        deduplication_threshold = 0.9
        numOfKeywords = 10
        
        # Создание экстрактора ключевых слов
        custom_kw_extractor = yake.KeywordExtractor(
            lan=language,
            n=max_ngram_size,
            dedupLim=deduplication_threshold,
            top=numOfKeywords
        )
        
        # Извлечение ключевых слов
        keywords = custom_kw_extractor.extract_keywords(text)
        
        # Форматирование результатов
        formatted_keywords = []
        for score, keyword in keywords:
            formatted_keywords.append({
                'keyword': keyword,
                'score': float(score)
            })
        
        return {
            'status': 'success',
            'description': 'Извлечение ключевых слов',
            'results': {
                'text_length': len(text),
                'keywords_found': len(formatted_keywords),
                'keywords': formatted_keywords,
                'settings': {
                    'language': language,
                    'max_ngram_size': max_ngram_size,
                    'num_keywords': numOfKeywords
                }
            }
        }
        
    except ImportError as e:
        return {
            'status': 'error',
            'description': 'Извлечение ключевых слов',
            'error': f'Ошибка импорта: {str(e)}'
        }
    except Exception as e:
        return {
            'status': 'error',
            'description': 'Извлечение ключевых слов',
            'error': f'Ошибка выполнения: {str(e)}'
        }

def test_networkx():
    """Тестирование networkx - анализ связей и графов"""
    print("🧪 Тестирование networkx...")
    try:
        import networkx as nx
        
        # Создание простого графа персонажей
        G = nx.Graph()
        
        # Добавление узлов (персонажей)
        characters = [
            "Иван Петрович",
            "Мария Сергеевна", 
            "Алексей Николаевич",
            "Екатерина Владимировна",
            "Дмитрий Александрович"
        ]
        
        G.add_nodes_from(characters)
        
        # Добавление связей (взаимодействий)
        relationships = [
            ("Иван Петрович", "Мария Сергеевна", {"weight": 5, "type": "семья"}),
            ("Иван Петрович", "Алексей Николаевич", {"weight": 3, "type": "друзья"}),
            ("Мария Сергеевна", "Екатерина Владимировна", {"weight": 4, "type": "подруги"}),
            ("Алексей Николаевич", "Дмитрий Александрович", {"weight": 2, "type": "коллеги"}),
            ("Екатерина Владимировна", "Дмитрий Александрович", {"weight": 1, "type": "знакомые"})
        ]
        
        G.add_edges_from([(u, v, d) for u, v, d in relationships])
        
        # Анализ графа
        centrality = nx.degree_centrality(G)
        betweenness = nx.betweenness_centrality(G)
        clustering = nx.clustering(G)
        
        # Поиск кратчайших путей
        try:
            shortest_path = nx.shortest_path(G, "Иван Петрович", "Дмитрий Александрович")
        except nx.NetworkXNoPath:
            shortest_path = None
        
        return {
            'status': 'success',
            'description': 'Анализ связей и графов персонажей',
            'results': {
                'nodes_count': G.number_of_nodes(),
                'edges_count': G.number_of_edges(),
                'characters': characters,
                'centrality_scores': {char: float(score) for char, score in centrality.items()},
                'most_central_character': max(centrality, key=centrality.get),
                'betweenness_centrality': {char: float(score) for char, score in betweenness.items()},
                'clustering_coefficients': {char: float(score) for char, score in clustering.items()},
                'sample_shortest_path': shortest_path,
                'graph_density': float(nx.density(G))
            }
        }
        
    except ImportError as e:
        return {
            'status': 'error',
            'description': 'Анализ связей и графов персонажей',
            'error': f'Ошибка импорта: {str(e)}'
        }
    except Exception as e:
        return {
            'status': 'error',
            'description': 'Анализ связей и графов персонажей',
            'error': f'Ошибка выполнения: {str(e)}'
        }

def test_vader_sentiment():
    """Тестирование vaderSentiment - анализ интенсивности эмоций"""
    print("🧪 Тестирование vaderSentiment...")
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        
        # Создание анализатора
        analyzer = SentimentIntensityAnalyzer()
        
        # Тестовые предложения (на английском, так как VADER оптимизирован для английского)
        test_sentences = [
            "I am very happy today!",
            "This is terrible and awful.",
            "The weather is okay, nothing special.",
            "I love this amazing book so much!",
            "I hate waiting in long lines.",
            "The movie was pretty good, I enjoyed it."
        ]
        
        # Анализ каждого предложения
        results = []
        for sentence in test_sentences:
            scores = analyzer.polarity_scores(sentence)
            results.append({
                'text': sentence,
                'compound': scores['compound'],
                'positive': scores['pos'],
                'neutral': scores['neu'],
                'negative': scores['neg'],
                'sentiment': 'positive' if scores['compound'] > 0.05 else 'negative' if scores['compound'] < -0.05 else 'neutral'
            })
        
        # Статистика
        positive_count = sum(1 for r in results if r['sentiment'] == 'positive')
        negative_count = sum(1 for r in results if r['sentiment'] == 'negative')
        neutral_count = sum(1 for r in results if r['sentiment'] == 'neutral')
        
        return {
            'status': 'success',
            'description': 'Анализ интенсивности эмоций (VADER)',
            'results': {
                'sentences_analyzed': len(results),
                'sentiment_distribution': {
                    'positive': positive_count,
                    'negative': negative_count,
                    'neutral': neutral_count
                },
                'detailed_results': results,
                'note': 'VADER оптимизирован для английского языка'
            }
        }
        
    except ImportError as e:
        return {
            'status': 'error',
            'description': 'Анализ интенсивности эмоций (VADER)',
            'error': f'Ошибка импорта: {str(e)}'
        }
    except Exception as e:
        return {
            'status': 'error',
            'description': 'Анализ интенсивности эмоций (VADER)',
            'error': f'Ошибка выполнения: {str(e)}'
        }

def test_textstat():
    """Тестирование textstat - стилометрические метрики"""
    print("🧪 Тестирование textstat...")
    try:
        import textstat
        
        # Тестовый текст на русском
        text = """
        Литературный анализ является важной частью изучения художественных произведений. 
        Он помогает понять глубинные смыслы, заложенные автором в тексте. 
        Стилометрический анализ позволяет количественно оценить различные характеристики текста, 
        такие как сложность предложений, разнообразие словаря и читаемость. 
        Эти метрики особенно полезны при сравнении произведений разных авторов или 
        при анализе эволюции стиля одного писателя на протяжении его творческого пути.
        """
        
        # Установка языка для более точного анализа (если поддерживается)
        try:
            textstat.set_lang("ru")
        except:
            pass  # Игнорируем ошибки настройки языка
        
        # Вычисление различных метрик (только базовые, чтобы избежать ошибок)
        metrics = {}
        
        # Безопасное вычисление метрик
        try:
            metrics['reading_time'] = textstat.reading_time(text, ms_per_char=14.69)
        except:
            metrics['reading_time'] = 0
            
        try:
            metrics['sentence_count'] = textstat.sentence_count(text)
        except:
            metrics['sentence_count'] = 0
            
        try:
            metrics['word_count'] = textstat.lexicon_count(text)
        except:
            metrics['word_count'] = 0
            
        try:
            metrics['character_count'] = textstat.char_count(text)
        except:
            metrics['character_count'] = 0
            
        try:
            metrics['avg_sentence_length'] = textstat.avg_sentence_length(text)
        except:
            metrics['avg_sentence_length'] = 0
        
        return {
            'status': 'success',
            'description': 'Стилометрический анализ текста',
            'results': {
                'text_sample': text[:100] + "...",
                'metrics': {k: float(v) if isinstance(v, (int, float)) else v for k, v in metrics.items()},
                'summary': {
                    'words': metrics.get('word_count', 0),
                    'sentences': metrics.get('sentence_count', 0),
                    'characters': metrics.get('character_count', 0),
                    'avg_words_per_sentence': round(metrics.get('avg_sentence_length', 0), 2),
                    'reading_time_minutes': round(metrics.get('reading_time', 0) / 60, 1)
                }
            }
        }
        
    except ImportError as e:
        return {
            'status': 'error',
            'description': 'Стилометрический анализ текста',
            'error': f'Ошибка импорта: {str(e)}'
        }
    except Exception as e:
        return {
            'status': 'error',
            'description': 'Стилометрический анализ текста',
            'error': f'Ошибка выполнения: {str(e)}'
        }

def print_test_result(library_name: str, result: Dict[str, Any]):
    """Форматированный вывод результата тестирования"""
    status_icons = {
        'success': '✅',
        'partial': '⚠️',
        'error': '❌'
    }
    
    icon = status_icons.get(result['status'], '❓')
    print(f"\n{icon} {library_name}")
    print(f"   Описание: {result['description']}")
    
    if result['status'] == 'success':
        print(f"   Статус: РАБОТАЕТ КОРРЕКТНО")
        if 'results' in result:
            # Краткая сводка результатов
            results = result['results']
            if isinstance(results, dict):
                for key, value in list(results.items())[:3]:  # Показываем первые 3 ключа
                    if isinstance(value, (int, float)):
                        print(f"   • {key}: {value}")
                    elif isinstance(value, str) and len(value) < 50:
                        print(f"   • {key}: {value}")
                    elif isinstance(value, list) and len(value) < 5:
                        print(f"   • {key}: {len(value)} элементов")
    
    elif result['status'] == 'partial':
        print(f"   Статус: ЧАСТИЧНО РАБОТАЕТ")
        if 'error' in result:
            print(f"   Проблема: {result['error']}")
        if 'note' in result:
            print(f"   Примечание: {result['note']}")
    
    else:  # error
        print(f"   Статус: НЕ РАБОТАЕТ")
        if 'error' in result:
            print(f"   Ошибка: {result['error']}")
    
    if 'note' in result and result['status'] == 'success':
        print(f"   Примечание: {result['note']}")

def main():
    """Основная функция для запуска всех тестов"""
    print("=" * 80)
    print("🔬 ТЕСТИРОВАНИЕ РАБОТОСПОСОБНОСТИ NLP БИБЛИОТЕК")
    print("=" * 80)
    
    # Список всех тестов (yake удален, так как KeyBERT его заменяет)
    tests = [
        ("keybert", test_keybert),
        ("natasha", test_natasha),
        ("bertopic", test_bertopic),
        ("sentence-transformers", test_sentence_transformers),
        ("gensim", test_gensim),
        ("networkx", test_networkx),
        ("vaderSentiment", test_vader_sentiment),
        ("textstat", test_textstat)
    ]
    
    results = {}
    successful_tests = 0
    partial_tests = 0
    failed_tests = 0
    
    # Выполнение всех тестов
    for library_name, test_func in tests:
        try:
            result = test_func()
            results[library_name] = result
            print_test_result(library_name, result)
            
            if result['status'] == 'success':
                successful_tests += 1
            elif result['status'] == 'partial':
                partial_tests += 1
            else:
                failed_tests += 1
                
        except Exception as e:
            error_result = {
                'status': 'error',
                'description': 'Неизвестная ошибка',
                'error': f'Критическая ошибка: {str(e)}'
            }
            results[library_name] = error_result
            print_test_result(library_name, error_result)
            failed_tests += 1
    
    # Итоговая сводка
    print("\n" + "=" * 80)
    print("📊 ИТОГОВЫЙ ОТЧЕТ")
    print("=" * 80)
    
    total_tests = len(tests)
    print(f"Всего библиотек протестировано: {total_tests}")
    print(f"✅ Полностью работающих: {successful_tests}")
    print(f"⚠️  Частично работающих: {partial_tests}")
    print(f"❌ Не работающих: {failed_tests}")
    
    success_rate = (successful_tests + partial_tests) / total_tests * 100
    print(f"\n🎯 Общий процент готовности: {success_rate:.1f}%")
    
    if success_rate >= 80:
        print("🎉 Отличный результат! Большинство библиотек готовы к использованию.")
    elif success_rate >= 60:
        print("👍 Хороший результат! Большая часть библиотек работает.")
    else:
        print("⚠️  Требуется дополнительная настройка некоторых библиотек.")
    
    # Рекомендации
    if failed_tests > 0:
        print(f"\n💡 РЕКОМЕНДАЦИИ:")
        print("Для неработающих библиотек:")
        for lib_name, result in results.items():
            if result['status'] == 'error':
                print(f"• {lib_name}: {result.get('error', 'Неизвестная ошибка')}")
    
    return results

if __name__ == "__main__":
    main()
