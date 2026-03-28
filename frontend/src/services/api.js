import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const searchProducts = async (query, filters = {}) => {
  const response = await api.post('/search', {
    query,
    ...filters,
  });
  return response.data;
};

export const getProduct = async (id) => {
  const response = await api.get(`/products/${id}`);
  return response.data;
};

export const getSimilarProducts = async (id) => {
  const response = await api.get(`/products/${id}/similar`);
  return response.data;
};

export const getFilters = async (category = null) => {
  const params = category ? { category } : {};
  const response = await api.get('/filters', { params });
  return response.data;
};

export const getAllProducts = async () => {
  const response = await api.get('/products');
  return response.data;
};

export default api;
