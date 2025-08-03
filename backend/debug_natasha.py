#!/usr/bin/env python3
"""
Отладочный скрипт для проверки работы natasha
"""

from natasha import (
    Segmenter,
    MorphVocab,
    NewsEmbedding,
    NewsMorphTagger,
    NewsSyntaxParser,
    NewsNERTagger,
    PER,
    Doc
)

def debug_natasha():
    """Отладка natasha анализа"""
    
    print("🔬 Отладка natasha...")
    
    # Инициализация компонентов
    segmenter = Segmenter()
    morph_vocab = MorphVocab()
    emb = NewsEmbedding()
    morph_tagger = NewsMorphTagger(emb)
    syntax_parser = NewsSyntaxParser(emb)
    ner_tagger = NewsNERTagger(emb)
    
    # Тестовый текст
    text = "Иван злится и кричит на Марию. Мария плачет и убегает от него."
    print(f"📖 Текст: {text}")
    
    # Создаем документ
    doc = Doc(text)
    print(f"✅ Документ создан")
    
    # Сегментация
    doc.segment(segmenter)
    print(f"✅ Сегментация выполнена, предложений: {len(doc.sents)}")
    
    for i, sent in enumerate(doc.sents):
        print(f"   Предложение {i+1}: '{sent.text}'")
        print(f"   Токенов: {len(sent.tokens)}")
        for j, token in enumerate(sent.tokens):
            print(f"      Токен {j+1}: '{token.text}' (start: {token.start}, stop: {token.stop})")
    
    # Морфологический анализ
    doc.tag_morph(morph_tagger)
    print(f"✅ Морфологический анализ выполнен")
    
    # Анализируем токены
    all_tokens = []
    verbs = []
    
    for sent in doc.sents:
        for token in sent.tokens:
            all_tokens.append({
                'text': token.text,
                'pos': token.pos,
                'lemma': token.lemma,
                'feats': str(token.feats) if token.feats else None
            })
            
            if token.pos == 'VERB':
                verbs.append({
                    'text': token.text,
                    'lemma': token.lemma,
                    'feats': str(token.feats) if token.feats else None
                })
    
    print(f"\n📊 Найдено токенов: {len(all_tokens)}")
    print(f"📊 Найдено глаголов: {len(verbs)}")
    
    print(f"\n🔤 Все токены:")
    for token in all_tokens:
        print(f"   '{token['text']}' -> POS: {token['pos']}, Lemma: {token['lemma']}")
    
    if verbs:
        print(f"\n🎯 Найденные глаголы:")
        for verb in verbs:
            print(f"   '{verb['text']}' -> Lemma: '{verb['lemma']}', Feats: {verb['feats']}")
    else:
        print(f"\n❌ Глаголы не найдены!")
    
    # Синтаксический анализ
    doc.parse_syntax(syntax_parser)
    print(f"✅ Синтаксический анализ выполнен")
    
    # NER анализ
    doc.tag_ner(ner_tagger)
    print(f"✅ NER анализ выполнен")
    
    print(f"\n👤 Найденные именованные сущности:")
    for span in doc.spans:
        print(f"   '{span.text}' -> Тип: {span.type}, Start: {span.start}, Stop: {span.stop}")
    
    return True

if __name__ == "__main__":
    debug_natasha()
