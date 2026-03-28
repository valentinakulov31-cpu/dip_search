import React, { useState } from 'react';
import './Filters.css';

function Filters({ filters, activeFilters, onFilterChange }) {
  const [expandedSections, setExpandedSections] = useState({
    category: true,
    brands: true,
    price: true,
    specifications: false
  });

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  const handleCategoryChange = (category) => {
    // Радиокнопка - только одна категория
    const newCategory = activeFilters.category === category ? '' : category;
    onFilterChange({ ...activeFilters, category: newCategory });
  };

  const handleBrandToggle = (brand) => {
    const newBrands = activeFilters.brands.includes(brand)
      ? activeFilters.brands.filter(b => b !== brand)
      : [...activeFilters.brands, brand];
    
    onFilterChange({ ...activeFilters, brands: newBrands });
  };

  const handleSpecToggle = (specKey, specValue) => {
    const currentValues = activeFilters.specifications[specKey] || [];
    const newValues = currentValues.includes(specValue)
      ? currentValues.filter(v => v !== specValue)
      : [...currentValues, specValue];
    
    const newSpecs = { ...activeFilters.specifications };
    if (newValues.length === 0) {
      delete newSpecs[specKey];
    } else {
      newSpecs[specKey] = newValues;
    }
    
    onFilterChange({ ...activeFilters, specifications: newSpecs });
  };

  const handlePriceChange = (min, max) => {
    onFilterChange({
      ...activeFilters,
      min_price: min || null,
      max_price: max || null,
    });
  };

  const handleReset = () => {
    onFilterChange({
      category: '',
      brands: [],
      min_price: null,
      max_price: null,
      specifications: {}
    });
  };

  const getActiveFiltersCount = () => {
    let count = 0;
    if (activeFilters.category) count++;
    count += activeFilters.brands.length;
    if (activeFilters.min_price || activeFilters.max_price) count++;
    count += Object.values(activeFilters.specifications).reduce((sum, arr) => sum + arr.length, 0);
    return count;
  };

  // Показываем характеристики только если выбрана категория
  const showSpecifications = activeFilters.category && filters.specifications && Object.keys(filters.specifications).length > 0;

  return (
    <div className="filters">
      <div className="filters-header">
        <h3>Фильтры {getActiveFiltersCount() > 0 && `(${getActiveFiltersCount()})`}</h3>
        <button className="reset-btn" onClick={handleReset}>
          Сбросить
        </button>
      </div>

      {/* Категория */}
      <div className="filter-section">
        <div className="filter-section-header" onClick={() => toggleSection('category')}>
          <h4>Категория</h4>
          <span className="toggle-icon">{expandedSections.category ? '−' : '+'}</span>
        </div>
        {expandedSections.category && (
          <div className="filter-options">
            {filters.categories?.map((category) => (
              <label key={category} className="checkbox-label">
                <input
                  type="radio"
                  name="category"
                  checked={activeFilters.category === category}
                  onChange={() => handleCategoryChange(category)}
                />
                <span>{category}</span>
              </label>
            ))}
          </div>
        )}
      </div>

      {/* Бренды */}
      <div className="filter-section">
        <div className="filter-section-header" onClick={() => toggleSection('brands')}>
          <h4>Бренды</h4>
          <span className="toggle-icon">{expandedSections.brands ? '−' : '+'}</span>
        </div>
        {expandedSections.brands && (
          <div className="filter-options">
            {filters.brands?.map((brand) => (
              <label key={brand} className="checkbox-label">
                <input
                  type="checkbox"
                  checked={activeFilters.brands.includes(brand)}
                  onChange={() => handleBrandToggle(brand)}
                />
                <span>{brand}</span>
              </label>
            ))}
          </div>
        )}
      </div>

      {/* Цена */}
      <div className="filter-section">
        <div className="filter-section-header" onClick={() => toggleSection('price')}>
          <h4>Цена</h4>
          <span className="toggle-icon">{expandedSections.price ? '−' : '+'}</span>
        </div>
        {expandedSections.price && (
          <div className="filter-options">
            <div className="price-inputs">
              <input
                type="number"
                placeholder="От"
                value={activeFilters.min_price || ''}
                onChange={(e) =>
                  handlePriceChange(
                    e.target.value ? Number(e.target.value) : null,
                    activeFilters.max_price
                  )
                }
                className="price-input"
              />
              <span>—</span>
              <input
                type="number"
                placeholder="До"
                value={activeFilters.max_price || ''}
                onChange={(e) =>
                  handlePriceChange(
                    activeFilters.min_price,
                    e.target.value ? Number(e.target.value) : null
                  )
                }
                className="price-input"
              />
            </div>
            {filters.price_range && (
              <div className="price-range-info">
                {filters.price_range.min.toLocaleString()} ₽ —{' '}
                {filters.price_range.max.toLocaleString()} ₽
              </div>
            )}
          </div>
        )}
      </div>

      {/* Характеристики - только если выбрана категория */}
      {showSpecifications && (
        <div className="filter-section">
          <div className="filter-section-header" onClick={() => toggleSection('specifications')}>
            <h4>Характеристики</h4>
            <span className="toggle-icon">{expandedSections.specifications ? '−' : '+'}</span>
          </div>
          {expandedSections.specifications && (
            <div className="specifications-list">
              {Object.entries(filters.specifications).map(([key, values]) => (
                <div key={key} className="spec-group">
                  <div className="spec-name">{key}</div>
                  <div className="filter-options">
                    {values.slice(0, 10).map((value) => (
                      <label key={value} className="checkbox-label">
                        <input
                          type="checkbox"
                          checked={(activeFilters.specifications[key] || []).includes(value)}
                          onChange={() => handleSpecToggle(key, value)}
                        />
                        <span>{value}</span>
                      </label>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default Filters;
