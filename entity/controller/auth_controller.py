from fastapi import APIRouter, Request, Response

from app.config.dependencies import AuthenticationManagerDep, session_manager
from app.config.settings import get_settings
from app.dto import LoginRequest, LoginResponse, MessageResponse

router = APIRouter(prefix="/api/auth", tags=["Аутентификация"])


@router.post("/login", summary="Войти в систему")
def login(
    login_request: LoginRequest, response: Response, manager: AuthenticationManagerDep
) -> LoginResponse:
    details = manager.authenticate(login_request.email, login_request.password)
    response.set_cookie(
        key=get_settings().session_cookie,
        value=session_manager.create(details.user_id),
        httponly=True,  # cookie недоступна скриптам на странице
        samesite="lax",  # и не отправляется с POST-запросами с чужих сайтов
    )
    return LoginResponse(
        message="Успешный вход в систему",
        user_id=details.user_id,
        email=details.username,
        role="USER",
    )


@router.post("/logout", summary="Выйти из системы")
def logout(request: Request, response: Response) -> MessageResponse:
    cookie_name = get_settings().session_cookie
    session_manager.invalidate(request.cookies.get(cookie_name, ""))
    response.delete_cookie(cookie_name)
    return MessageResponse(message="Успешный выход из системы")
