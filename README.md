# itr-wt-02-2026
Информационно-технологические решения на базе web-технологий

## ДЗ 5 (hw-5) — описание сдачи

Задача 1 (`tests/repositories/users/test_in_memory_users_repository.py`). Каждый тест был сломан намеренной правкой `in_memory.py`:

| тест | правка | текст ошибки |
| --- | --- | --- |
| `test_it_saves_and_finds_user_by_uuid` | `save()` ничего не сохраняет | `UserNotFoundException: User not found: 018ff20a-...` |
| `test_it_find_user_by_username` | условие `user.username == username` никогда не выполняется | `UserNotFoundException: User not found: petr` |
| `test_it_throws_an_exception_when_user_not_found_by_username` | вместо исключения возвращается `None` | `Failed: DID NOT RAISE UserNotFoundException` |
| `test_it_throws_an_exception_when_user_not_found_by_uuid` | изменён текст сообщения | `AssertionError: Regex pattern did not match. Expected: 'User not found: 11111111-1111-4111-8111-111111111111' Actual: 'User not found by uuid: 11111111-1111-4111-8111-111111111111'` |

Покрытие: `pytest --cov=blog.repositories.users.in_memory` — 100 %.

Задача 2, красный запуск до реализации (тесты написаны до появления `default` в `Arguments.get`):

```
E   TypeError: Arguments.get() takes 2 positional arguments but 3 were given
2 failed, 10 passed
```

Задача 3, покрытие `blog/commands` — 100 %. Строка `UUID.random()` в `blog/commands/create_user_command.py`: покрытие показывает только что она выполнена, результат не проверяется — тест сверяет `username` и имя, а двойник всегда бросает `UserNotFoundException` в `get`, поэтому подмена uuid на константу осталась бы незамеченной.
