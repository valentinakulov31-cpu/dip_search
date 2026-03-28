from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from app.services.database import get_db
from app.services.product_service import ProductService
from app.core.search_engine import SearchEngine
from pydantic import BaseModel

router = APIRouter()
search_engine = SearchEngine()


class SearchRequest(BaseModel):
    query: str
    category: Optional[str] = None
    brands: Optional[List[str]] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    specifications: Optional[Dict[str, List[str]]] = None


class ProductResponse(BaseModel):
    id: int
    name: str
    description: str
    category: str
    brand: str
    price: float
    image_url: Optional[str]
    specifications: dict

    class Config:
        from_attributes = True


@router.get("/products", response_model=List[ProductResponse])
def get_products(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Получить все товары"""
    products = ProductService.get_all(db)
    return products[skip:skip + limit]


@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Получить товар по ID"""
    product = ProductService.get_by_id(db, product_id)
    if not product:
        return {"error": "Product not found"}
    return product


@router.post("/search", response_model=List[ProductResponse])
def search_products(request: SearchRequest, db: Session = Depends(get_db)):
    """Поиск товаров с фильтрацией"""
    # Полнотекстовый поиск
    if request.query:
        product_ids = search_engine.search(request.query, limit=50)
        products = ProductService.get_by_ids(db, product_ids)
    else:
        products = ProductService.get_all(db)
    
    # Применяем фильтры
    filtered = []
    for product in products:
        # Фильтр по категории
        if request.category and product.category != request.category:
            continue
        
        # Фильтр по брендам
        if request.brands and product.brand not in request.brands:
            continue
        
        # Фильтр по цене
        if request.min_price and product.price < request.min_price:
            continue
        if request.max_price and product.price > request.max_price:
            continue
        
        # Фильтр по характеристикам
        if request.specifications:
            match = True
            for spec_key, spec_values in request.specifications.items():
                if spec_values:  # Если есть выбранные значения
                    product_value = product.specifications.get(spec_key)
                    if str(product_value) not in spec_values:
                        match = False
                        break
            if not match:
                continue
        
        filtered.append(product)
    
    return filtered


@router.get("/products/{product_id}/similar", response_model=List[ProductResponse])
def get_similar_products(product_id: int, db: Session = Depends(get_db)):
    """Получить похожие товары (аналоги)"""
    product = ProductService.get_by_id(db, product_id)
    if not product:
        return []
    
    all_products = ProductService.get_all(db)
    similar_ids = search_engine.find_similar(product, all_products, limit=5)
    similar_products = ProductService.get_by_ids(db, similar_ids)
    
    return similar_products


@router.get("/filters")
def get_filters(category: Optional[str] = None, db: Session = Depends(get_db)):
    """Получить доступные фильтры"""
    return {
        "categories": ProductService.get_categories(db),
        "brands": ProductService.get_brands(db, category),
        "price_range": ProductService.get_price_range(db),
        "specifications": ProductService.get_all_specifications(db, category)
    }
