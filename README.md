# itr-wt-02-2026
Информационно-технологические решения на базе web-технологий

## ДЗ 4 (hw-4) — описание сдачи

Проверки: `python check_delete.py`, `python check_get_all.py`, `python swap_demo.py`.

Тексты типичных ошибок (вывод `python errors_demo.py`):

```
1) забытый commit(): UserNotFoundException: User not found: petr
2) повторный username: IntegrityError: UNIQUE constraint failed: users.username
3) запуск python blog/uuid.py из подпапки: ModuleNotFoundError: No module named 'blog'
4) запрос к базе без таблицы: OperationalError: no such table: users
5) создание экземпляра интерфейса: TypeError: Can't instantiate abstract class UsersRepository without an implementation for abstract methods 'delete', 'get', 'get_all', 'get_by_username', 'save'
```