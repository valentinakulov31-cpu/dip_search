# Поисковый движок для электронного каталога

Дипломный проект: полнотекстовый поиск, фильтрация по характеристикам и поиск аналогов.

## Стек технологий

**Backend:**
- Python 3.10+
- FastAPI
- SQLite
- Elasticsearch
- Whoosh (fallback для полнотекстового поиска)

**Frontend:**
- React
- Axios
- CSS

## Быстрый старт

### 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
python init_db.py  # Создание БД и загрузка тестовых данных
python main.py
```

Backend запустится на http://localhost:8000

### 2. Frontend

```bash
cd frontend
npm install
npm start
```

Frontend запустится на http://localhost:3000

## Структура проекта

```
├── backend/
│   ├── app/
│   │   ├── core/          # Поисковый движок
│   │   ├── api/           # API endpoints
│   │   ├── models/        # Модели данных
│   │   └── services/      # Сервисы (DB, Search)
│   ├── data/              # Тестовые данные
│   ├── init_db.py         # Инициализация БД
│   └── main.py            # Точка входа
├── frontend/
│   ├── src/
│   │   ├── components/    # React компоненты
│   │   ├── services/      # API клиент
│   │   └── App.js
│   └── package.json
└── docker-compose.yml
```

## Возможности

- ✅ Полнотекстовый поиск с морфологией (BM25F алгоритм)
  - Поиск по названию (высокий приоритет)
  - Поиск по категории и бренду (высокий приоритет)
  - Поиск по описанию (средний приоритет)
  - Поиск по характеристикам (процессор, RAM, storage и т.д.)
- ✅ Фильтрация по характеристикам (чекбоксы)
- ✅ Поиск аналогов с умным алгоритмом:
  - Товары из той же категории
  - Текстовое сходство (TF-IDF + cosine similarity)
  - Совпадение характеристик (бонус к релевантности)
  - Близость по цене (±30% бонус)
- ✅ Автодополнение
- ✅ Ранжирование результатов
- ✅ 50 товаров с уникальными характеристиками
