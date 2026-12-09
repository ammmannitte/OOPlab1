"""Курьер службы доставки."""

from errors import DeliveryError


class Courier:
    """Курьер: имя, телефон и признак доступности."""

    def __init__(self, courier_id: int, name: str):
        if courier_id <= 0:
            raise DeliveryError("ID курьера должен быть положительным числом.")
        if not name.strip():
            raise DeliveryError("Имя курьера не может быть пустым.")
        self.__id = courier_id
        self.__name = name.strip()
        self.__available = True

    @property
    def id(self) -> int:
        return self.__id

    @property
    def name(self) -> str:
        return self.__name

    @property
    def is_available(self) -> bool:
        return self.__available

    def mark_busy(self) -> None:
        """Помечает курьера занятым."""
        if not self.__available:
            raise DeliveryError(f"Курьер «{self.__name}» уже занят.")
        self.__available = False

    def mark_available(self) -> None:
        """Освобождает курьера."""
        self.__available = True

    def __str__(self) -> str:
        state = "свободен" if self.__available else "занят"
        return f"#{self.__id} {self.__name} ({state})"