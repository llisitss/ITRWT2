import hashlib
import hmac
import os
from dataclasses import dataclass, field

from blog.uuid import UUID
from blog.person.name import Name

@dataclass(frozen=True)
class User:
    uuid: UUID
    username: str
    hashed_password: str = field(repr=False)
    name: Name

    @staticmethod
    def _hash(password: str) -> str:
        n, r, p = 2**14, 8, 1
        salt = os.urandom(16)
        hashed = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p).hex()
        return f"scrypt${n}${r}${p}${salt.hex()}${hashed}"

    @classmethod
    def create_from(cls, username: str, password: str, name: Name) -> "User":
        uuid = UUID.random()
        return cls(uuid, username, cls._hash(password), name)

    def check_password(self, password: str) -> bool:
        if self.hashed_password.startswith("scrypt$"):
            return self._check_scrypt_password(password)

        if len(self.hashed_password) == 64:
            legacy_hash = hashlib.sha256(f"{self.uuid}{password}".encode()).hexdigest()
            return hmac.compare_digest(self.hashed_password, legacy_hash)

        return False

    def _check_scrypt_password(self, password: str) -> bool:
        parts = self.hashed_password.split("$")
        if len(parts) != 6 or parts[0] != "scrypt":
            return False

        try:
            n, r, p = (int(value) for value in parts[1:4])
            salt = bytes.fromhex(parts[4])
            hashed = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p).hex()
        except ValueError:
            return False

        return hmac.compare_digest(parts[5], hashed)

    def __str__(self) -> str:
        return f"Пользователь {self.username}: {self.name}"
