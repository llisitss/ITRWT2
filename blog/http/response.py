import json
from abc import ABC, abstractmethod
from http import HTTPStatus
from typing import Any
from wsgiref.types import StartResponse


class Response(ABC):
    SUCCESS: bool = True
    status: int = 200

    def body(self) -> bytes:
        data = {"success": self.SUCCESS} | self.payload()
        return json.dumps(data, ensure_ascii=False).encode("utf-8")

    def headers(self) -> dict[str, str]:
        return {}

    def send(self, start_response: StartResponse) -> list[bytes]:
        body = self.body()
        headers = [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
        ]
        headers.extend(self.headers().items())
        start_response(
            f"{self.status} {HTTPStatus(self.status).phrase}",
            headers,
        )
        return [body]

    @abstractmethod
    def payload(self) -> dict[str, Any]: ...


class SuccessfulResponse(Response):
    SUCCESS = True

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def payload(self) -> dict[str, Any]:
        return {"data": self._data}


class ErrorResponse(Response):
    SUCCESS = False

    def __init__(
        self,
        reason: str = "Something goes wrong",
        status: int = 400,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self._reason = reason
        self.status = status
        self._extra_headers = extra_headers or {}

    def payload(self) -> dict[str, Any]:
        return {"reason": self._reason}

    def headers(self) -> dict[str, str]:
        return self._extra_headers
