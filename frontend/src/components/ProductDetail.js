import React, { useState, useEffect } from 'react';
import './ProductDetail.css';
import { getSimilarProducts } from '../services/api';

function ProductDetail({ product, onClose }) {
  const [similarProducts, setSimilarProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadSimilarProducts = async () => {
      try {
        setLoading(true);
        const data = await getSimilarProducts(product.id);
        setSimilarProducts(data);
      } catch (error) {
        console.error('Ошибка загрузки аналогов:', error);
      } finally {
        setLoading(false);
      }
    };
    
    loadSimilarProducts();
  }, [product.id]);

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <button className="close-btn" onClick={onClose}>
          ✕
        </button>

        <div className="product-detail">
          <div className="detail-image">
            <img src={product.image_url} alt={product.name} />
          </div>

          <div className="detail-info">
            <div className="detail-category">{product.category}</div>
            <h2 className="detail-name">{product.name}</h2>
            <div className="detail-brand">Бренд: {product.brand}</div>
            <div className="detail-price">
              {product.price.toLocaleString()} ₽
            </div>
            <p className="detail-description">{product.description}</p>

            <div className="specifications">
              <h3>Характеристики</h3>
              <div className="specs-grid">
                {Object.entries(product.specifications).map(([key, value]) => (
                  <div key={key} className="spec-item">
                    <span className="spec-key">{key}:</span>
                    <span className="spec-value">{value}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {similarProducts.length > 0 && (
          <div className="similar-products">
            <h3>🔄 Похожие товары (аналоги)</h3>
            <div className="similar-grid">
              {similarProducts.map((similar) => (
                <div key={similar.id} className="similar-card">
                  <img src={similar.image_url} alt={similar.name} />
                  <div className="similar-info">
                    <div className="similar-name">{similar.name}</div>
                    <div className="similar-price">
                      {similar.price.toLocaleString()} ₽
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {loading && (
          <div className="similar-loading">Загрузка аналогов...</div>
        )}
      </div>
    </div>
  );
}

export default ProductDetail;
