from blog.exceptions import AuthException, AuthTokenRepositoryException, HttpException
from blog.http.actions.action import Action
from blog.http.auth.authentication import TokenAuthentication
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.repositories.auth_tokens.interface import AuthTokensRepository


class Logout(Action):
    def __init__(
        self,
        auth_tokens_repository: AuthTokensRepository,
        authentication: TokenAuthentication,
    ) -> None:
        self._auth_tokens_repository = auth_tokens_repository
        self._authentication = authentication

    def handle(self, request: Request) -> Response:
        try:
            self._authentication.user(request)
        except AuthException as error:
            return ErrorResponse(str(error), status=401)

        try:
            token = request.header("Authorization").removeprefix("Bearer ")
            self._auth_tokens_repository.delete(token)
        except AuthTokenRepositoryException:
            return ErrorResponse(f"Bad token: [{token}]", status=401)
        except HttpException as error:
            return ErrorResponse(str(error), status=401)

        return SuccessfulResponse()