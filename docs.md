# 📚 Документация API - Мониторинг конкурентов

## Содержание

1. [Структура проекта](#структура-проекта)
2. [Описание API](#описание-api)
3. [Примеры запросов](#примеры-запросов)
4. [Мультимодальные функции](#мультимодальные-функции)
5. [Модели данных](#модели-данных)
6. [Коды ошибок](#коды-ошибок)
7. [Конфигурация](#конфигурация)

---

## Структура проекта

```
competitor-monitor/
│
├── backend/                     # Backend модуль
│   ├── __init__.py
│   ├── main.py                  # Главный файл FastAPI
│   ├── config.py                # Конфигурация приложения
│   │
│   ├── models/                  # Pydantic модели
│   │   ├── __init__.py
│   │   └── schemas.py           # Схемы запросов/ответов
│   │
│   └── services/                # Бизнес-логика
│       ├── __init__.py
│       ├── gemini_service.py    # Интеграция с Gemini
│       ├── openai_service.py    # Историческая реализация
│       ├── parser_service.py    # Парсинг веб-страниц
│       └── history_service.py   # Управление историей
│
├── frontend/                    # Frontend модуль
│   ├── index.html               # Главная HTML страница
│   ├── styles.css               # CSS стили
│   └── app.js                   # JavaScript приложение
│
├── desktop/                     # Клиент PyQt6 и сборка Windows
├── run.py                       # Штатный запуск FastAPI
├── requirements.txt             # Python зависимости
├── env.example.txt              # Пример переменных окружения
├── history.json                 # Файл истории запросов
├── README.md                    # Описание проекта
└── docs.md                      # Эта документация
```

---

## Описание API

### Базовый URL

```
http://127.0.0.1:8000
```

### Эндпоинты

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Главная страница (веб-интерфейс) |
| POST | `/analyze_text` | Анализ текста конкурента |
| POST | `/analyze_image` | Анализ изображения конкурента |
| POST | `/parse_demo` | Парсинг и анализ сайта по URL |
| GET | `/history` | Получение истории запросов |
| DELETE | `/history` | Очистка истории запросов |
| GET | `/health` | Проверка работоспособности |
| GET | `/docs` | Swagger UI документация |
| GET | `/redoc` | ReDoc документация |
| GET | `/openapi.json` | Машиночитаемая схема API |

---

## Примеры запросов

Примеры команд даны для Bash. В Windows те же запросы можно отправить из [Swagger](http://127.0.0.1:8000/docs). JSON ниже показывает структуру ответа, а содержание анализа зависит от входных данных.

### 1. Анализ текста (`POST /analyze_text`)

```bash
curl --json '{"text":"ИИ классифицирует заявки с сайта по теме и создаёт карточки в CRM. Пилот занимает две недели."}' \
  http://127.0.0.1:8000/analyze_text
```

```json
{
  "success": true,
  "analysis": {
    "strengths": [
      "Понятен путь заявки от сайта до CRM"
    ],
    "weaknesses": [
      "Цена пилота не указана"
    ],
    "unique_offers": [
      "Классификация заявок перед передачей в CRM"
    ],
    "recommendations": [
      "Добавить критерии приёмки пилота"
    ],
    "summary": "Предложен двухнедельный пилот обработки заявок.",
    "ai_automation": {
      "offer_clarity_score": {
        "score": 8,
        "reason": "Указаны процесс, входные данные, роль ИИ, CRM и срок пилота."
      },
      "use_cases": [
        {
          "process": "Обработка заявок",
          "input": "Сообщения с сайта",
          "ai_role": "Классифицирует обращения по теме",
          "integrations": [
            "CRM"
          ],
          "output": "Карточки заявок с темой"
        }
      ],
      "commercial_terms": [
        {
          "service": "Пилот",
          "price": null,
          "timeline": "2 недели",
          "pilot": "Классификация заявок и передача в CRM",
          "support": null,
          "source": "Описание предложения"
        }
      ],
      "case_evidence": [],
      "questions_to_verify": [
        "Как проверяется точность классификации?"
      ]
    }
  },
  "error": null
}
```

### 2. Анализ изображения (`POST /analyze_image`)

```bash
curl -F 'file=@banner.jpg;type=image/jpeg' http://127.0.0.1:8000/analyze_image
```

```json
{
  "success": true,
  "analysis": {
    "description": "Баннер с акцией для магазина",
    "marketing_insights": [
      "Цена выделена цветом"
    ],
    "visual_style_score": 7,
    "visual_style_analysis": "У цены и заголовка понятная визуальная иерархия.",
    "recommendations": [
      "Подписать условия акции рядом с ценой"
    ],
    "ai_automation": {
      "offer_clarity_score": {
        "score": null,
        "reason": "В баннере нет предложения AI-автоматизации."
      },
      "use_cases": [],
      "commercial_terms": [],
      "case_evidence": [],
      "questions_to_verify": []
    }
  },
  "error": null
}
```

### 3. Парсинг сайта (`POST /parse_demo`)

```bash
curl --json '{"url":"example.com"}' http://127.0.0.1:8000/parse_demo
```

```json
{
  "success": true,
  "data": {
    "url": "https://example.com/",
    "title": "Example Domain",
    "h1": "Example Domain",
    "first_paragraph": null,
    "analysis": {
      "strengths": [
        "Ясный заголовок страницы"
      ],
      "weaknesses": [],
      "unique_offers": [],
      "recommendations": [],
      "summary": "Страница содержит справочную информацию.",
      "ai_automation": {
        "offer_clarity_score": {
          "score": null,
          "reason": "В материале нет описания услуг по AI-автоматизации."
        },
        "use_cases": [],
        "commercial_terms": [],
        "case_evidence": [],
        "questions_to_verify": []
      }
    },
    "error": null
  },
  "error": null
}
```

### 4. Получение истории (`GET /history`)

```bash
curl http://127.0.0.1:8000/history
```

```json
{
  "items": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "timestamp": "2026-12-06T12:00:00",
      "request_type": "parse",
      "request_summary": "URL: https://example.com/",
      "response_summary": "Страница содержит справочную информацию.",
      "url": "https://example.com/",
      "ai_automation": {
        "offer_clarity_score": {
          "score": null,
          "reason": "В материале нет описания услуг по AI-автоматизации."
        },
        "use_cases": [],
        "commercial_terms": [],
        "case_evidence": [],
        "questions_to_verify": []
      }
    }
  ],
  "total": 1
}
```

У старых записей и результатов анализа текста или изображения поля `url` и `ai_automation` в истории могут быть `null`.

### 5. Очистка истории (`DELETE /history`)

```bash
curl -X DELETE http://127.0.0.1:8000/history
```

```json
{
  "success": true,
  "message": "История очищена"
}
```

### 6. Проверка здоровья (`GET /health`)

```bash
curl http://127.0.0.1:8000/health
```

```json
{
  "status": "healthy",
  "service": "Competitor Monitor",
  "version": "1.0.0"
}
```

Этот запрос проверяет доступность FastAPI. Для проверки доступа к Gemini отправьте запрос анализа.

---

## Мультимодальные функции

### Поддержка текста

Приложение анализирует любой текстовый контент конкурентов:
- Описания продуктов
- Тексты с лендингов
- Рекламные объявления
- Посты в социальных сетях
- Email рассылки

**Минимальная длина текста:** 10 символов

### Поддержка изображений

Поддерживаемые форматы:
- JPEG/JPG
- PNG
- GIF (анализируется первый кадр)
- WebP

**Что можно анализировать:**
- Рекламные баннеры
- Скриншоты сайтов
- Фотографии упаковки
- Креативы для социальных сетей
- Логотипы и фирменный стиль

Эндпоинт принимает файл в поле `file` запроса `multipart/form-data` и проверяет MIME-тип. Сервер приложения не задаёт отдельный лимит размера файла. При отправке изображения действуют ограничения Gemini на входные данные.

### Парсинг веб-страниц

Автоматически извлекаемые элементы:
- `<title>` — заголовок страницы
- `<h1>` — главный заголовок
- Первый значимый `<p>` — первый абзац (более 50 символов)
- До 32 000 символов видимого текста основной части страницы, включая заголовки, карточки и строки таблиц.
- Скриншот видимой области. Если сделать его не удалось, Gemini анализирует собранный текст.

Подборка URL для четырёх конкурентов находится в `settings.competitor_urls` в [backend/config.py](backend/config.py). Для проверки отправьте отдельный `POST /parse_demo` с полем `url` для каждой страницы. Сервис сохраняет URL после перехода, дату, резюме и полный `ai_automation` в истории успешных разборов.

---

## Модели данных

### TextAnalysisRequest
```typescript
{
  text: string  // Минимум 10 символов
}
```

### ParseDemoRequest
```typescript
{
  url: string  // URL сайта для парсинга
}
```

### CompetitorAnalysis
```typescript
{
  strengths: string[]      // Сильные стороны
  weaknesses: string[]     // Слабые стороны
  unique_offers: string[]  // Уникальные предложения
  recommendations: string[] // Рекомендации
  summary: string          // Общее резюме
  ai_automation: AIAutomationAnalysis
}
```

### ImageAnalysis
```typescript
{
  description: string           // Описание изображения
  marketing_insights: string[]  // Маркетинговые инсайты
  visual_style_score: number    // Оценка 0-10
  visual_style_analysis: string // Анализ стиля
  recommendations: string[]     // Рекомендации
  ai_automation: AIAutomationAnalysis
}
```

### Профиль AI-автоматизации

В ответах анализа текста и изображения профиль доступен в `analysis.ai_automation`, при анализе сайта — в `data.analysis.ai_automation`, в сохранённой записи разбора — в `items[].ai_automation`. [Модели Pydantic](backend/models/schemas.py) задают точные типы полей.

| Поле | Формат |
|---|---|
| `offer_clarity_score` | Объект с целым `score` от 0 до 10 или `null` и строкой `reason`. |
| `use_cases` | Массив сценариев с полями `process`, `input`, `ai_role`, `integrations`, `output`. |
| `commercial_terms` | Массив предложений с полями `service`, `price`, `timeline`, `pilot`, `support`, `source`. |
| `case_evidence` | Массив заявлений с полями `claim`, `type`, `source`, `measurement_method`. |
| `questions_to_verify` | Массив вопросов поставщику. |

В объекте `price` доступны `type` (`from`, `fixed`, `range`, `average`, `hourly`), `amount`, `amount_to` (верхняя граница для диапазона), `currency` и `billing_period` (`one_time`, `hour`, `month`, `year`). Типы материала в `case_evidence.type` — `case_description`, `demo`, `estimate` и `reported_measurement`.

При отсутствии сведений о цене, сроке или методе измерения возвращается `null`. Списки без данных возвращаются как `[]`.

### HistoryItem
```typescript
{
  id: string              // UUID записи
  timestamp: string       // Время запроса в формате ISO 8601
  request_type: string    // "text" | "image" | "parse"
  request_summary: string // Краткое описание запроса
  response_summary: string // Краткое описание ответа
  url: string | null       // Адрес страницы для новых записей парсинга
  ai_automation: AIAutomationAnalysis | null // Сохранённый профиль страницы
}
```

---

## Коды ошибок

| Код | Описание |
|-----|----------|
| 200 | Ответ приложения. Для маршрутов анализа проверьте `success`: при сбое парсинга или Gemini вернутся `false` и строка `error`. |
| 400 | Неподдерживаемый MIME-тип изображения. |
| 422 | Ошибка валидации запроса. Например, текст короче 10 символов или отсутствует обязательное поле. |
| 500 | Необработанная ошибка сервера. |

При ответах Gemini `500`, `502`, `503` и `504` сервис делает до двух повторов с паузами 2 и 4 секунды.

---

## Конфигурация

### Переменные окружения

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `GEMINI_FREE_API_KEY` | Ключ Gemini Developer API | - |
| `GEMINI_TEXT_MODEL` | Модель для текста и извлечённого содержимого страницы | — |
| `GEMINI_VISION_MODEL` | Модель для изображений и скриншотов | — |
| `API_HOST` | Адрес, на котором сервер слушает порт | `0.0.0.0` |
| `API_PORT` | Порт сервера | `8000` |
| `HISTORY_FILE` | Путь к JSON-файлу истории | `history.json` в корне проекта |
| `MAX_HISTORY_ITEMS` | Лимит записей при сохранении новой записи | `10` |
| `PARSER_TIMEOUT` | Лимит ожидания Selenium в секундах | `10` |

### Gemini Developer API

Ключ можно создать в [Google AI Studio](https://aistudio.google.com/apikey). Пример файла настроек находится в `env.example.txt`.

### Настройки истории

- При сохранении новой записи сервер оставляет последние `MAX_HISTORY_ITEMS` записей. `GET /history` читает текущий файл целиком.
- Файл `HISTORY_FILE` хранится в UTF-8. Относительный путь отсчитывается от корня проекта.

---

## Безопасность

Ключ Gemini хранится в корневом `.env`. Правила в [`.gitignore`](.gitignore) исключают этот файл, локальную историю, подборку `docs/` и результаты сборки из списка файлов для коммита. Для локального доступа с компьютера, на котором запущен сервер, используйте `http://127.0.0.1:8000`.
