"""Товар каталога со складским остатком."""

from errors import DeliveryError


class Product:
    """Товар: идентификатор, название, цена за единицу и остаток на складе."""

    def __init__(self, product_id: int, title: str, price: float, stock: int):
        if product_id <= 0:
            raise DeliveryError("ID товара должен быть положительным числом.")
        self.__id = product_id
        self.__title = self.validate_title(title)
        self.__price = self.validate_price(price)
        self.__stock = self.validate_stock(stock)

    @staticmethod
    def validate_title(title: str) -> str:
        title = title.strip()
        if not title:
            raise DeliveryError("Название товара не может быть пустым.")
        return title

    @staticmethod
    def validate_price(price: float) -> float:
        if price <= 0:
            raise DeliveryError("Цена товара должна быть больше нуля.")
        return float(price)

    @staticmethod
    def validate_stock(stock: int) -> int:
        if stock < 0:
            raise DeliveryError(
                "Количество на складе не может быть отрицательным.")
        return stock

    @property
    def id(self) -> int:
        return self.__id

    @property
    def title(self) -> str:
        return self.__title

    @property
    def price(self) -> float:
        return self.__price

    @property
    def stock(self) -> int:
        """Сколько единиц товара сейчас доступно на складе."""
        return self.__stock

    def check_available(self, quantity: int) -> None:
        """Проверяет, что на складе есть нужное количество."""
        if self.__stock == 0:
            raise DeliveryError(f"Товара «{self.__title}» нет в наличии.")
        if quantity > self.__stock:
            raise DeliveryError(
                f"Такое количество недоступно. "
                f"Доступно: {self.__stock} шт.")

    def reserve(self, quantity: int) -> None:
        """Списывает товар со склада при добавлении в заказ."""
        self.check_available(quantity)
        self.__stock -= quantity

    def restock(self, quantity: int) -> None:
        """Возвращает товар на склад (например, при отмене заказа)."""
        if quantity < 0:
            raise DeliveryError("Количество не может быть отрицательным.")
        self.__stock += quantity

    def __str__(self) -> str:
        stock = f"в наличии: {self.__stock} шт." if self.__stock else "нет в наличии"
        return f"#{self.__id} {self.__title} — {self.__price:.2f} руб., {stock}"
