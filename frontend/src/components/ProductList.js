import React from 'react';
import './ProductList.css';

function ProductList({ products, onProductClick }) {
  if (products.length === 0) {
    return (
      <div className="no-results">
        <p>😔 Товары не найдены</p>
        <p>Попробуйте изменить параметры поиска</p>
      </div>
    );
  }

  return (
    <div className="product-list">
      {products.map((product) => (
        <div
          key={product.id}
          className="product-card"
          onClick={() => onProductClick(product)}
        >
          <div className="product-image">
            <img src={product.image_url} alt={product.name} />
          </div>
          <div className="product-info">
            <div className="product-category">{product.category}</div>
            <h3 className="product-name">{product.name}</h3>
            <p className="product-description">
              {product.description.substring(0, 100)}...
            </p>
            <div className="product-footer">
              <div className="product-brand">{product.brand}</div>
              <div className="product-price">
                {product.price.toLocaleString()} ₽
              </div>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

export default ProductList;
