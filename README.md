# itr-wt-02-2026
Информационно-технологические решения на базе web-технологий

## ДЗ 6 (hw-6) — описание сдачи

### Задача 1

Действие `DeleteUser` (`blog/http/actions/users/delete_user.py`): находит пользователя по `username` и удаляет по `uuid` — метод `delete` в репозиториях взят из hw-4. Маршрут `DELETE /users/delete` добавлен в `routes`, тесты в `tests/http/actions/users/test_delete_user.py`.

```
$ curl -X DELETE "http://localhost:8000/users/delete?username=ivan"
{"success": true, "data": {}}
$ curl -X DELETE "http://localhost:8000/users/delete?username=ivan"
{"success": false, "reason": "User not found: ivan"}
$ curl -X DELETE "http://localhost:8000/users/delete"
{"success": false, "reason": "No such query param in the request: username"}
$ curl "http://localhost:8000/users/show?username=ivan"
{"success": false, "reason": "User not found: ivan"}
```

### Задача 2

`tests/http/test_application.py` — `application(environ, start_response)` вызывается напрямую, `start_response` запоминает статус и заголовки. Импорт `http_server` даёт побочный эффект: на уровне модуля открывается `blog.sqlite` и создаются действия с этим репозиторием, поэтому тест, который трогает маршруты, читает и меняет реальную базу. Изоляция — вынести маршруты в фабрику `build_routes(users_repository)` и передавать репозиторий в `application`, тогда импорт не создаёт соединение и в тест подставляется `InMemoryUsersRepository`.

### Задача 3

Заголовки добавлены через `extra_headers` в `ErrorResponse` и метод `headers()` у `Response`: заголовок нужен только ошибочному ответу, а `send()` уже собирает список заголовков — параметр заголовков в самой сигнатуре `send()` был бы лишним для успешных ответов.

```
$ curl -i -X POST "http://localhost:8000/users/show?username=ivan"
HTTP/1.0 405 Method Not Allowed
Allow: GET
{"success": false, "reason": "Method not allowed: POST"}
```

Пути, которого нет ни у одного метода, по-прежнему 404, `Allow` при этом не отправляется.

### Дополнительно

`json_body_field(field, expected_type=str)`: нестроковое значение даёт `400 Field should be str: username` вместо 200 и 500. В 500 вместо текста исключения — общий `Internal server error`, ошибка печатается в терминал. Клиент не видит деталей внутреннего устройства (текст исключения, пути), что безопаснее для публичного API; при отладке теряется связь «запрос → ошибка» в ответе — клиент получает только 500, детали остаются в логах сервера.