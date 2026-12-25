# itr-wt-02-2026
Информационно-технологические решения на базе web-технологий

## ДЗ 3 (hw-3) — описание сдачи

Задача 1: `blog/comment.py`, запуск в контейнере: `python main.py`.

```
Иван Иванов пишет: некоторый текст
Автор комментария Иван Иванов (на сайте с 2026-12-22): комментарий к посту
```

Задача 2. `docker compose build --no-cache`, без ERROR:

```
[stage-0 1/7] FROM docker.io/library/python:3.13-slim
[stage-0 2/7] COPY --from=ghcr.io/astral-sh/uv:0.13.1 /uv /uvx /bin/
[stage-0 3/7] COPY pyproject.toml uv.lock .python-version ./
[stage-0 4/7] RUN uv sync --frozen --no-install-project
[stage-0 5/7] WORKDIR /app
[stage-0 6/7] RUN uv sync --frozen
[stage-0 7/7] COPY . .
```

Второй `docker compose build` после правки только `main.py` — фрагмент. Шаги `4/6` и `5/6` из задания — это `4/7` и `5/7`, так как BuildKit считает и шаг с базовым образом:

```
#11 [stage-0 4/7] RUN uv sync --frozen --no-install-project
#11 CACHED
#12 [stage-0 5/7] WORKDIR /app
#12 CACHED
```

Задача 3, в консоли контейнера:

```
uvx ruff check .            # All checks passed!
uvx ruff format --check .   # уже отформатировано
```

`.venv/` в коммит не попадает, `uv.lock` и `pyproject.toml` закоммичены, зависимости не добавлялись.