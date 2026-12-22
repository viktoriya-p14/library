import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from threading import Lock

import bcrypt


class PasswordEncoder:
    """Хеширование паролей алгоритмом BCrypt."""

    MAX_PASSWORD_BYTES = 72  # ограничение самого алгоритма

    def __init__(self, rounds: int = 10) -> None:
        self._rounds = rounds

    def encode(self, raw_password: str) -> str:
        salt = bcrypt.gensalt(self._rounds)
        return bcrypt.hashpw(raw_password.encode(), salt).decode()

    def matches(self, raw_password: str, encoded_password: str) -> bool:
        raw = raw_password.encode()
        if len(raw) > self.MAX_PASSWORD_BYTES:
            return False
        return bcrypt.checkpw(raw, encoded_password.encode())


@dataclass(frozen=True)
class UserDetails:
    """Сведения о пользователе, нужные системе безопасности."""

    user_id: int
    username: str
    password: str = field(repr=False)
    authorities: frozenset[str]

    def has_role(self, role: str) -> bool:
        return f"ROLE_{role}" in self.authorities


@dataclass
class UserSession:
    user_id: int
    expires_at: datetime


class SessionManager:
    """Хранит сессии вошедших пользователей в памяти сервера.

    Клиент получает в cookie только случайный идентификатор сессии.
    Каждый запрос продлевает сессию, выход из системы удаляет её.
    """

    def __init__(self, lifetime: timedelta) -> None:
        self._lifetime = lifetime
        self._sessions: dict[str, UserSession] = {}
        self._lock = Lock()

    def create(self, user_id: int) -> str:
        session_id = secrets.token_urlsafe(32)
        with self._lock:
            self._remove_expired()
            self._sessions[session_id] = UserSession(
                user_id, datetime.now() + self._lifetime
            )
        return session_id

    def get_user_id(self, session_id: str) -> int | None:
        """Вернуть id владельца сессии или None, если она не найдена или истекла."""
        with self._lock:
            session = self._sessions.get(session_id)
            if session is None:
                return None
            if session.expires_at <= datetime.now():
                del self._sessions[session_id]
                return None
            session.expires_at = datetime.now() + self._lifetime
            return session.user_id

    def invalidate(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)

    def _remove_expired(self) -> None:
        now = datetime.now()
        self._sessions = {
            key: session
            for key, session in self._sessions.items()
            if session.expires_at > now
        }
