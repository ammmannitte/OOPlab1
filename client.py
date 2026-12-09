"""Клиент службы доставки."""

import re

from errors import DeliveryError

_PHONE_RE = re.compile(r"^\+?\d{5,15}$")


class Client:
    """Клиент: хранит контактные данные и адрес доставки."""

    def __init__(self, client_id: int, name: str, phone: str, address: str):
        if client_id <= 0:
            raise DeliveryError("ID клиента должен быть положительным числом.")
        self.__id = client_id
        self.__name = self.validate_name(name)
        self.__phone = self.validate_phone(phone)
        self.__address = self.validate_address(address)

    @staticmethod
    def validate_name(name: str) -> str:
        name = name.strip()
        if not name:
            raise DeliveryError("Имя клиента не может быть пустым.")
        return name

    @staticmethod
    def validate_phone(phone: str) -> str:
        phone = phone.strip()
        if not _PHONE_RE.match(phone):
            raise DeliveryError(
                "Телефон должен содержать от 5 до 15 цифр "
                "(допустим «+» в начале)."
            )
        return phone

    @staticmethod
    def validate_address(address: str) -> str:
        address = address.strip()
        if not address:
            raise DeliveryError("Адрес не может быть пустым.")
        return address

    @property
    def id(self) -> int:
        return self.__id

    @property
    def name(self) -> str:
        return self.__name

    @property
    def phone(self) -> str:
        return self.__phone

    @property
    def address(self) -> str:
        return self.__address

    def change_address(self, new_address: str) -> None:
        """Изменяет адрес клиента с проверкой."""
        self.__address = self.validate_address(new_address)

    def __str__(self) -> str:
        return f"{self.__name}, тел. {self.__phone}, адрес: {self.__address}"