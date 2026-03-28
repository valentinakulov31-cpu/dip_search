import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.database import engine, SessionLocal
from app.models.product import Base, Product
from app.core.search_engine import SearchEngine
from data.products_data import PRODUCTS

def init_database():
    print("Создание таблиц...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Очистка старых данных
    db.query(Product).delete()
    db.commit()
    
    print(f"Загрузка {len(PRODUCTS)} товаров...")
    products = []
    for p_data in PRODUCTS:
        product = Product(**p_data)
        db.add(product)
        products.append(product)
    
    db.commit()
    print("Товары загружены в БД")
    
    # Индексация для поиска
    print("Индексация товаров для полнотекстового поиска...")
    search_engine = SearchEngine()
    all_products = db.query(Product).all()
    search_engine.index_products(all_products)
    print("Индексация завершена")
    
    db.close()
    print(f"\n✅ База данных готова! Загружено {len(PRODUCTS)} товаров")

if __name__ == "__main__":
    init_database()
