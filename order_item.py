"""Позиция заказа."""

from errors import DeliveryError


class OrderItem:
    """Позиция заказа: название товара, количество и цена за единицу."""

    def __init__(self, title: str, quantity: int, price: float):
        if not title.strip():
            raise DeliveryError("Название товара не может быть пустым.")
        if quantity <= 0:
            raise DeliveryError("Количество должно быть больше нуля.")
        if price < 0:
            raise DeliveryError("Цена не может быть отрицательной.")
        self.__title = title.strip()
        self.__quantity = quantity
        self.__price = float(price)

    @property
    def title(self) -> str:
        return self.__title

    @property
    def quantity(self) -> int:
        return self.__quantity

    @property
    def price(self) -> float:
        return self.__price

    @property
    def total(self) -> float:
        """Стоимость позиции (цена × количество)."""
        return self.__price * self.__quantity

    def __str__(self) -> str:
        return (f"{self.__title}: {self.__quantity} шт. × "
                f"{self.__price:.2f} = {self.total:.2f} руб.")