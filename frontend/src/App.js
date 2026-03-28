import React, { useState, useEffect } from 'react';
import './App.css';
import SearchBar from './components/SearchBar';
import Filters from './components/Filters';
import ProductList from './components/ProductList';
import ProductDetail from './components/ProductDetail';
import { searchProducts, getFilters, getAllProducts } from './services/api';

function App() {
  const [products, setProducts] = useState([]);
  const [filters, setFilters] = useState({});
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [loading, setLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [activeFilters, setActiveFilters] = useState({
    category: '',
    brands: [],
    min_price: null,
    max_price: null,
    specifications: {}
  });

  useEffect(() => {
    loadFilters();
    loadAllProducts();
  }, []);

  const loadFilters = async (category = null) => {
    try {
      const data = await getFilters(category);
      setFilters(data);
    } catch (error) {
      console.error('Ошибка загрузки фильтров:', error);
    }
  };

  const loadAllProducts = async () => {
    try {
      setLoading(true);
      const data = await getAllProducts();
      setProducts(data);
    } catch (error) {
      console.error('Ошибка загрузки товаров:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async (query) => {
    setSearchQuery(query);
    try {
      setLoading(true);
      const data = await searchProducts(query, activeFilters);
      setProducts(data);
    } catch (error) {
      console.error('Ошибка поиска:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = async (newFilters) => {
    const oldCategory = activeFilters.category;
    const newCategory = newFilters.category;
    
    // Если категория изменилась - сбрасываем бренды и характеристики
    if (oldCategory !== newCategory) {
      newFilters = {
        ...newFilters,
        brands: [],
        specifications: {}
      };
      // Перезагружаем фильтры для новой категории
      await loadFilters(newCategory || null);
    }
    
    setActiveFilters(newFilters);
    
    try {
      setLoading(true);
      const data = await searchProducts(searchQuery, newFilters);
      setProducts(data);
    } catch (error) {
      console.error('Ошибка фильтрации:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleProductClick = (product) => {
    setSelectedProduct(product);
  };

  const handleCloseDetail = () => {
    setSelectedProduct(null);
  };

  return (
    <div className="App">
      <div className="container">
        <SearchBar onSearch={handleSearch} />

        <div className="content">
          <aside className="sidebar">
            <Filters
              filters={filters}
              activeFilters={activeFilters}
              onFilterChange={handleFilterChange}
            />
          </aside>

          <main className="main-content">
            {loading ? (
              <div className="loading">Загрузка...</div>
            ) : (
              <>
                <div className="results-info">
                  Найдено товаров: <strong>{products.length}</strong>
                </div>
                <ProductList
                  products={products}
                  onProductClick={handleProductClick}
                />
              </>
            )}
          </main>
        </div>
      </div>

      {selectedProduct && (
        <ProductDetail
          product={selectedProduct}
          onClose={handleCloseDetail}
        />
      )}
    </div>
  );
}

export default App;
