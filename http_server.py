import logging
from collections.abc import Iterable
from wsgiref.simple_server import make_server
from wsgiref.types import StartResponse, WSGIApplication, WSGIEnvironment

from blog.exceptions import HttpException
from blog.http.actions.action import Action
from blog.http.actions.users.create_user import CreateUser
from blog.http.actions.users.find_by_username import FindByUsername
from blog.http.request import Request
from blog.http.response import ErrorResponse
from bootstrap import build_container

container = build_container()
logger = container.get(logging.Logger)

routes: dict[str, dict[str, type[Action]]] = {
    "GET": {"/users/show": FindByUsername},
    "POST": {"/users/create": CreateUser},
}


def log_requests(
    app: WSGIApplication,
    logger: logging.Logger,
) -> WSGIApplication:
    def wrapped(
        environ: WSGIEnvironment,
        start_response: StartResponse,
    ) -> Iterable[bytes]:
        def start_response_with_status(status_line, headers, exc_info=None):
            status = status_line.split(" ", 1)[0]
            logger.info(
                "%s %s %s",
                environ.get("REQUEST_METHOD", ""),
                environ.get("PATH_INFO", ""),
                status,
            )
            if exc_info is None:
                return start_response(status_line, headers)
            return start_response(status_line, headers, exc_info)

        return app(environ, start_response_with_status)

    return wrapped


def application(environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
    request = Request(environ)

    try:
        method = request.method()
        path = request.path()
    except HttpException as error:
        logger.warning(str(error))
        return ErrorResponse(str(error)).send(start_response)

    if method not in routes or path not in routes[method]:
        message = f"Route not found: {method} {path}"
        logger.info(message)
        return ErrorResponse(message, status=404).send(start_response)

    try:
        action = container.get(routes[method][path])
        response = action.handle(request)
    except Exception as error:
        logger.exception("Unhandled error")
        return ErrorResponse(str(error), status=500).send(start_response)

    return response.send(start_response)


if __name__ == "__main__":
    with make_server("0.0.0.0", 8000, log_requests(application, logger)) as server:
        print("Сервер запущен: http://localhost:8000")
        server.serve_forever()
