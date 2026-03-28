"""Скрипт для переиндексации поискового индекса"""
import sys
import os
import shutil
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.database import SessionLocal
from app.models.product import Product
from app.core.search_engine import SearchEngine

def reindex():
    print("Удаление старого индекса...")
    if os.path.exists("indexdir"):
        shutil.rmtree("indexdir")
    
    print("Создание нового индекса...")
    search_engine = SearchEngine()
    
    db = SessionLocal()
    print("Загрузка товаров из БД...")
    all_products = db.query(Product).all()
    
    print(f"Индексация {len(all_products)} товаров...")
    search_engine.index_products(all_products)
    
    db.close()
    print("✅ Переиндексация завершена!")
    print("\nТеперь поиск работает по:")
    print("- Названию товара (высокий приоритет)")
    print("- Категории (высокий приоритет)")
    print("- Бренду (высокий приоритет)")
    print("- Описанию (средний приоритет)")
    print("- Характеристикам (все поля)")

if __name__ == "__main__":
    reindex()
