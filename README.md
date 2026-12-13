# Домашняя работа — FastAPI

## Короткий отчёт

- Созданы Pydantic-модели `User` и `Item` (а также `ItemOut` для предмета с ID). У пользователя есть список `items`.
- Имя пользователя и его предметы передаются из роута `/` в HTML-шаблон. Предметы выводятся через цикл `for` в Jinja2.
- Реализованы CRUD-операции для `items`: добавление, просмотр, изменение и удаление. Данные хранятся в SQLite через SQLAlchemy.
- Подключён CSS через `StaticFiles`.
- Добавлена форма загрузки PNG/JPG. Сервер проверяет формат и сохраняет изображения размером до 5 МБ в папку `uploads`.

## Структура проекта

```text
fastapi_homework/
├── main.py              # Модели, база данных и роуты
├── templates/
│   └── index.html       # HTML-шаблон
├── static/
│   └── style.css        # Стили
├── uploads/             # Загруженные изображения
├── requirements.txt     # Зависимости
├── .gitignore
└── README.md
```

Файл базы данных `items.db` создаётся автоматически при первом запуске.

## Запуск

В терминале в папке проекта (Python 3.10+):

```bash
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

## Как проверить

1. Открыть `http://127.0.0.1:8000/`. На странице отображаются имя пользователя и список предметов со стилями CSS.
2. Открыть `http://127.0.0.1:8000/docs` и проверить CRUD через Swagger UI:

| Метод | Путь | Действие |
| --- | --- | --- |
| GET | /items/ | Получить все предметы |
| GET | /items/{item_id} | Получить один предмет |
| POST | /items/ | Добавить предмет |
| PUT | /items/{item_id} | Изменить предмет |
| DELETE | /items/{item_id} | Удалить предмет |

Пример JSON для POST и PUT:

```json
{
    "name": "Книга",
    "description": "Учебник Python"
}
```

Для POST нажать Try it out, ввести JSON и нажать Execute. Для PUT и DELETE указать ID предмета. После изменений обновить главную страницу.

3. На главной странице выбрать PNG или JPG и нажать «Загрузить». Файл появится в папке `uploads`.

## Материалы

- [FastAPI Tutorial — GeeksforGeeks](https://www.geeksforgeeks.org/python/fastapi-tutorial/)
- [FastAPI CRUD Operations — GeeksforGeeks](https://www.geeksforgeeks.org/python/fastapi-crud-operations/)
