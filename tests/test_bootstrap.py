import logging

import pytest

import bootstrap


@pytest.mark.parametrize(
    ("value", "expected"),
    [("1", True), ("true", True), ("YES", True), ("0", False), ("", False), ("off", False)],
)
def test_env_flag(value: str, expected: bool, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEST_FLAG", value)

    assert bootstrap.env_flag("TEST_FLAG") is expected


def test_env_flag_without_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TEST_FLAG", raising=False)

    assert bootstrap.env_flag("TEST_FLAG") is False


def test_build_logger_with_files(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.setenv("LOG_TO_FILES", "1")
    monkeypatch.delenv("LOG_TO_CONSOLE", raising=False)
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)

    logger = bootstrap.build_logger()
    try:
        logger.info("info message")
        logger.error("error message")
        for handler in logger.handlers:
            handler.flush()

        main_log = (tmp_path / "logs" / "blog.log").read_text(encoding="utf-8")
        error_log = (tmp_path / "logs" / "blog.error.log").read_text(encoding="utf-8")

        assert "info message" in main_log
        assert "info message" not in error_log
        assert "error message" not in main_log
        assert "error message" in error_log
    finally:
        for handler in logger.handlers:
            handler.close()


def test_build_logger_without_flags(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LOG_TO_FILES", raising=False)
    monkeypatch.delenv("LOG_TO_CONSOLE", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)

    logger = bootstrap.build_logger()

    assert len(logger.handlers) == 1
    assert isinstance(logger.handlers[0], logging.NullHandler)
    assert logger.level == logging.DEBUG


@pytest.mark.parametrize(
    ("value", "expected"),
    [("info", logging.INFO), ("warning", logging.WARNING)],
)
def test_build_logger_log_level(
    value: str,
    expected: int,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("LOG_TO_FILES", raising=False)
    monkeypatch.delenv("LOG_TO_CONSOLE", raising=False)
    monkeypatch.setenv("LOG_LEVEL", value)

    logger = bootstrap.build_logger()

    assert logger.level == expected


def test_build_logger_rejects_invalid_log_level(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "loud")

    with pytest.raises(ValueError, match="LOG_LEVEL"):
        bootstrap.build_logger()


def test_build_logger_rotates_files(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    monkeypatch.setenv("LOG_TO_FILES", "1")
    monkeypatch.delenv("LOG_TO_CONSOLE", raising=False)
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)
    monkeypatch.setattr(bootstrap, "LOG_MAX_BYTES", 200)
    monkeypatch.setattr(bootstrap, "LOG_BACKUP_COUNT", 2)

    logger = bootstrap.build_logger()
    try:
        for number in range(20):
            logger.info(f"message {number} with enough text to rotate the log")
        for handler in logger.handlers:
            handler.flush()

        assert (tmp_path / "logs" / "blog.log.1").exists()
        assert (tmp_path / "logs" / "blog.log.2").exists()
    finally:
        for handler in logger.handlers:
            handler.close()


def test_build_logger_closes_previous_handlers(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    monkeypatch.setenv("LOG_TO_FILES", "1")
    monkeypatch.delenv("LOG_TO_CONSOLE", raising=False)
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)

    first_logger = bootstrap.build_logger()
    first_handlers = list(first_logger.handlers)

    bootstrap.build_logger()

    for handler in first_handlers:
        assert handler.stream is None
