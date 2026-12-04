# API для Yatube

REST API учебной социальной сети. Анонимные пользователи могут читать
публикации, комментарии и группы. Для создания записей и работы с подписками
нужен JWT. Изменять и удалять публикации и комментарии могут их авторы.

Основа проекта — [официальный шаблон Яндекс Практикума](https://github.com/yandex-praktikum/api-final-yatube-ad).
В шаблон входят OpenAPI-спецификация, тесты и коллекция Postman.

## Запуск в Windows

Выполните из корня проекта в PowerShell. Нужен Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe yatube_api/manage.py migrate
.\.venv\Scripts\python.exe yatube_api/manage.py createsuperuser
.\.venv\Scripts\python.exe yatube_api/manage.py runserver
```

Команда `createsuperuser` запросит ваши логин, почту и пароль. В
[админке](http://127.0.0.1:8000/admin/) можно создать группы и дополнительных
пользователей. В Linux и macOS используйте `python3.12 -m venv .venv`,
а затем `.venv/bin/python`.

При локальном запуске Django генерирует ключ процесса автоматически.
Чтобы JWT и сессии сохраняли силу после перезапуска, задайте свой
секретный ключ через переменную окружения `DJANGO_SECRET_KEY`.

## API

[Спецификация ReDoc](http://127.0.0.1:8000/redoc/) доступна после запуска сервера.

| Ресурс | Путь |
| --- | --- |
| Публикации | `/api/v1/posts/` |
| Комментарии | `/api/v1/posts/{post_id}/comments/` |
| Группы | `/api/v1/groups/` |
| Подписки | `/api/v1/follow/` |
| Получение JWT | `/api/v1/jwt/create/` |
| Обновление JWT | `/api/v1/jwt/refresh/` |
| Проверка JWT | `/api/v1/jwt/verify/` |

Для получения токенов отправьте `POST /api/v1/jwt/create/` с полями
`username` и `password`. Для защищённых запросов передавайте access-токен
в заголовке `Authorization: Bearer <access>`. Список публикаций поддерживает
`limit` и `offset`, а список подписок — поиск по `search`.

## Тесты

```powershell
.\.venv\Scripts\python.exe -m pytest
```

