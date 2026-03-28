import os
import re
from whoosh.index import create_in, open_dir, exists_in
from whoosh.fields import Schema, TEXT, ID, NUMERIC
from whoosh.qparser import MultifieldParser, OrGroup, QueryParser
from whoosh.analysis import StemmingAnalyzer, RegexTokenizer, LowercaseFilter, Filter
from whoosh import scoring
from whoosh.query import Or, Term, FuzzyTerm
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import json


class NormalizeFilter(Filter):
    """Фильтр для нормализации чисел и единиц измерения"""
    def __call__(self, tokens):
        for token in tokens:
            text = token.text
            # Убираем пробелы между числом и единицей: "8 gb" -> "8gb"
            text = re.sub(r'(\d+)\s*(gb|гб|mb|мб|tb|тб|ghz|ггц|mhz|мгц|w|вт|mah|мач)', r'\1\2', text, flags=re.IGNORECASE)
            # Заменяем русские единицы на английские
            text = text.replace('гб', 'gb').replace('мб', 'mb').replace('тб', 'tb')
            text = text.replace('ггц', 'ghz').replace('мгц', 'mhz')
            text = text.replace('вт', 'w').replace('мач', 'mah')
            token.text = text
            yield token


class SearchEngine:
    def __init__(self, index_dir="indexdir"):
        self.index_dir = index_dir
        
        # Анализатор с нормализацией (только один токенизатор!)
        analyzer = RegexTokenizer() | LowercaseFilter() | NormalizeFilter()
        
        self.schema = Schema(
            id=ID(stored=True),
            name=TEXT(stored=True, analyzer=analyzer, field_boost=3.0),
            description=TEXT(stored=True, analyzer=analyzer, field_boost=1.5),
            category=TEXT(stored=True, analyzer=analyzer, field_boost=2.0),
            brand=TEXT(stored=True, analyzer=analyzer, field_boost=2.0),
            specifications=TEXT(stored=True, analyzer=analyzer, field_boost=2.5),
            price=NUMERIC(stored=True)
        )
        
        if not os.path.exists(index_dir):
            os.mkdir(index_dir)
        
        if not exists_in(index_dir):
            self.ix = create_in(index_dir, self.schema)
        else:
            self.ix = open_dir(index_dir)
    
    def _normalize_query(self, query_text):
        """Нормализация поискового запроса"""
        query_text = query_text.lower()
        
        # Убираем пробелы между числом и единицей
        query_text = re.sub(r'(\d+)\s*(gb|гб|mb|мб|tb|тб|ghz|ггц|mhz|мгц|w|вт|mah|мач)', r'\1\2', query_text, flags=re.IGNORECASE)
        
        # Заменяем русские единицы на английские
        query_text = query_text.replace('гб', 'gb').replace('мб', 'mb').replace('тб', 'tb')
        query_text = query_text.replace('ггц', 'ghz').replace('мгц', 'mhz')
        query_text = query_text.replace('вт', 'w').replace('мач', 'mah')
        
        # Синонимы
        synonyms = {
            'ноут': 'ноутбук',
            'ноута': 'ноутбук',
            'телефон': 'смартфон',
            'тел': 'смартфон',
            'моник': 'монитор',
            'клава': 'клавиатура',
            'мышка': 'мышь',
            'наушники': 'наушники headphones',
            'роутер': 'роутер router маршрутизатор',
            'ssd': 'ssd накопитель',
            'игровой': 'игровой gaming',
            'беспроводной': 'беспроводной wireless',
        }
        
        for key, value in synonyms.items():
            if key in query_text:
                query_text = query_text.replace(key, value)
        
        return query_text
    
    def _specs_to_text(self, specifications):
        """Конвертируем характеристики в текст для индексации"""
        if not specifications:
            return ""
        
        parts = []
        for k, v in specifications.items():
            # Добавляем и ключ и значение
            parts.append(f"{k} {v}")
            # Для чисел добавляем варианты написания
            v_str = str(v).lower()
            if 'gb' in v_str or 'гб' in v_str:
                # Нормализуем: "16GB" -> "16gb 16 gb"
                normalized = re.sub(r'(\d+)\s*(gb|гб)', r'\1gb', v_str, flags=re.IGNORECASE)
                parts.append(normalized)
                parts.append(re.sub(r'(\d+)gb', r'\1 gb', normalized))
        
        return " ".join(parts)
    
    def index_product(self, product):
        """Индексация одного товара"""
        writer = self.ix.writer()
        writer.add_document(
            id=str(product.id),
            name=product.name,
            description=product.description,
            category=product.category,
            brand=product.brand,
            specifications=self._specs_to_text(product.specifications),
            price=float(product.price)
        )
        writer.commit()
    
    def index_products(self, products):
        """Массовая индексация товаров"""
        writer = self.ix.writer()
        for product in products:
            writer.add_document(
                id=str(product.id),
                name=product.name,
                description=product.description,
                category=product.category,
                brand=product.brand,
                specifications=self._specs_to_text(product.specifications),
                price=float(product.price)
            )
        writer.commit()
    
    def search(self, query_text, limit=50):
        """Полнотекстовый поиск с нормализацией, синонимами и fuzzy search"""
        # Нормализуем запрос
        normalized_query = self._normalize_query(query_text)
        
        with self.ix.searcher(weighting=scoring.BM25F()) as searcher:
            # Ищем по всем полям
            parser = MultifieldParser(
                ["name", "description", "category", "brand", "specifications"],
                schema=self.ix.schema,
                group=OrGroup
            )
            
            try:
                # Основной поиск
                query = parser.parse(normalized_query)
                results = searcher.search(query, limit=limit)
                found_ids = [int(hit['id']) for hit in results]
                
                # Если нашли мало результатов, пробуем fuzzy search
                if len(found_ids) < 5:
                    # Добавляем ~ для fuzzy search (допускает 1-2 ошибки)
                    tokens = normalized_query.split()
                    fuzzy_tokens = [f"{token}~2" if len(token) > 3 else token for token in tokens]
                    fuzzy_query_text = " ".join(fuzzy_tokens)
                    
                    try:
                        fuzzy_query = parser.parse(fuzzy_query_text)
                        fuzzy_results = searcher.search(fuzzy_query, limit=limit)
                        
                        # Добавляем новые результаты
                        for hit in fuzzy_results:
                            hit_id = int(hit['id'])
                            if hit_id not in found_ids:
                                found_ids.append(hit_id)
                    except:
                        pass
                
                return found_ids[:limit]
                
            except Exception as e:
                print(f"Search error: {e}")
                # Если парсинг не удался, пробуем простой поиск по токенам с fuzzy
                try:
                    from whoosh.query import FuzzyTerm
                    tokens = normalized_query.split()
                    queries = []
                    
                    for token in tokens:
                        if len(token) > 3:
                            # Fuzzy search для слов длиннее 3 символов
                            for field in ["name", "description", "category", "brand", "specifications"]:
                                queries.append(FuzzyTerm(field, token, maxdist=2))
                        else:
                            # Точный поиск для коротких слов
                            for field in ["name", "description", "category", "brand", "specifications"]:
                                queries.append(Term(field, token))
                    
                    if queries:
                        combined_query = Or(queries)
                        results = searcher.search(combined_query, limit=limit)
                        return [int(hit['id']) for hit in results]
                except:
                    pass
                
                return []
    
    def find_similar(self, product, all_products, limit=5):
        """Улучшенный поиск аналогов с учетом категории, характеристик и текста"""
        if not all_products or len(all_products) < 2:
            return []
        
        # Фильтруем товары той же категории
        same_category = [p for p in all_products if p.category == product.category and p.id != product.id]
        
        if not same_category:
            # Если нет товаров в той же категории, берем все кроме текущего
            same_category = [p for p in all_products if p.id != product.id]
        
        if not same_category:
            return []
        
        # Создаем расширенные текстовые представления
        def product_to_text(p):
            specs_text = " ".join([f"{k} {v}" for k, v in (p.specifications or {}).items()])
            return f"{p.name} {p.description} {p.brand} {specs_text}"
        
        texts = [product_to_text(p) for p in same_category]
        current_text = product_to_text(product)
        
        # TF-IDF векторизация
        vectorizer = TfidfVectorizer(max_features=200, ngram_range=(1, 2))
        try:
            tfidf_matrix = vectorizer.fit_transform(texts + [current_text])
        except:
            # Если векторизация не удалась, возвращаем первые N товаров
            return [p.id for p in same_category[:limit]]
        
        # Вычисляем косинусное сходство
        current_vector = tfidf_matrix[-1]
        similarities = cosine_similarity(current_vector, tfidf_matrix[:-1])[0]
        
        # Бонус за совпадение характеристик
        for idx, similar_product in enumerate(same_category):
            if product.specifications and similar_product.specifications:
                matching_specs = 0
                total_specs = len(product.specifications)
                
                for key, value in product.specifications.items():
                    if key in similar_product.specifications:
                        if str(similar_product.specifications[key]) == str(value):
                            matching_specs += 1
                
                # Добавляем бонус за совпадающие характеристики
                if total_specs > 0:
                    spec_bonus = (matching_specs / total_specs) * 0.3
                    similarities[idx] += spec_bonus
            
            # Бонус за близкую цену (в пределах 30%)
            price_diff = abs(product.price - similar_product.price) / product.price
            if price_diff < 0.3:
                price_bonus = (0.3 - price_diff) * 0.2
                similarities[idx] += price_bonus
        
        # Получаем индексы самых похожих
        similar_indices = np.argsort(similarities)[::-1]
        
        # Берем топ N
        result_ids = [same_category[idx].id for idx in similar_indices[:limit]]
        
        return result_ids
