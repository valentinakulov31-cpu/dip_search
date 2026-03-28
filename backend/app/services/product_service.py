from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.models.product import Product
from typing import List, Optional, Dict


class ProductService:
    @staticmethod
    def get_all(db: Session) -> List[Product]:
        return db.query(Product).all()
    
    @staticmethod
    def get_by_id(db: Session, product_id: int) -> Optional[Product]:
        return db.query(Product).filter(Product.id == product_id).first()
    
    @staticmethod
    def get_by_ids(db: Session, product_ids: List[int]) -> List[Product]:
        return db.query(Product).filter(Product.id.in_(product_ids)).all()
    
    @staticmethod
    def filter_products(
        db: Session,
        category: Optional[str] = None,
        brand: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        specifications: Optional[Dict] = None
    ) -> List[Product]:
        """Фильтрация товаров по параметрам"""
        query = db.query(Product)
        
        if category:
            query = query.filter(Product.category == category)
        
        if brand:
            query = query.filter(Product.brand == brand)
        
        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        
        if max_price is not None:
            query = query.filter(Product.price <= max_price)
        
        # Фильтрация по характеристикам (JSON)
        if specifications:
            for key, value in specifications.items():
                query = query.filter(
                    Product.specifications[key].astext == str(value)
                )
        
        return query.all()
    
    @staticmethod
    def get_categories(db: Session) -> List[str]:
        """Получить список всех категорий"""
        result = db.query(Product.category).distinct().all()
        return sorted([r[0] for r in result])
    
    @staticmethod
    def get_brands(db: Session, category: Optional[str] = None) -> List[str]:
        """Получить список всех брендов (опционально по категории)"""
        query = db.query(Product.brand).distinct()
        if category:
            query = query.filter(Product.category == category)
        result = query.all()
        return sorted([r[0] for r in result])
    
    @staticmethod
    def get_price_range(db: Session) -> Dict[str, float]:
        """Получить диапазон цен"""
        from sqlalchemy import func
        result = db.query(
            func.min(Product.price),
            func.max(Product.price)
        ).first()
        return {"min": result[0] or 0, "max": result[1] or 0}
    
    @staticmethod
    def get_all_specifications(db: Session, category: Optional[str] = None) -> Dict[str, List[str]]:
        """Получить все уникальные характеристики"""
        query = db.query(Product)
        if category:
            query = query.filter(Product.category == category)
        
        products = query.all()
        specs_dict = {}
        
        for product in products:
            if product.specifications:
                for key, value in product.specifications.items():
                    if key not in specs_dict:
                        specs_dict[key] = set()
                    specs_dict[key].add(str(value))
        
        # Конвертируем в список и сортируем
        return {k: sorted(list(v)) for k, v in specs_dict.items()}
