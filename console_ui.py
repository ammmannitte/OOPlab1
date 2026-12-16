"""Консольный интерфейс: только ввод/вывод, без бизнес-правил."""

from collections.abc import Callable

from client import Client
from errors import DeliveryError
from order import Order
from order_service import OrderService
from product import Product
from statuses import OrderStatus

MENU = """
===== Служба доставки =====
1. Создать заказ
2. Показать заказы
3. Изменить статус заказа
4. Добавить курьера
5. Показать курьеров
6. Показать каталог товаров
7. Добавить товар / пополнить склад
0. Выход"""


class ConsoleUI:
    """Меню и диалоги с пользователем."""

    def __init__(self, service: OrderService):
        self.__service = service

    # ---- вспомогательный ввод ----
    @staticmethod
    def _say(message: str) -> None:
        print(f"\n>>> {message}")

    @staticmethod
    def _ask(prompt: str, parse: Callable[[str], object]):
        """Спрашивает значение, пока не будет введено корректное."""
        while True:
            raw = input(prompt).strip()
            try:
                return parse(raw)
            except (ValueError, DeliveryError) as err:
                print(f"Ошибка: {err}")

    @staticmethod
    def _int(raw: str) -> int:
        try:
            return int(raw)
        except ValueError:
            raise ValueError("нужно ввести целое число") from None

    @staticmethod
    def _float(raw: str) -> float:
        try:
            return float(raw.replace(",", "."))
        except ValueError:
            raise ValueError("нужно ввести число") from None

    @classmethod
    def _positive_int(cls, raw: str) -> int:
        value = cls._int(raw)
        if value <= 0:
            raise ValueError("значение должно быть больше нуля")
        return value

    def _ask_int(self, prompt: str) -> int:
        return self._ask(prompt, self._int)

    def _ask_text(self, prompt: str) -> str:
        def non_empty(raw: str) -> str:
            if not raw:
                raise ValueError("поле не может быть пустым")
            return raw
        return self._ask(prompt, non_empty)

    def _pick_order(self) -> Order | None:
        if not self.__service.list_orders():
            self._say("Заказов пока нет.")
            return None
        order_id = self._ask_int("Номер заказа: ")
        try:
            return self.__service.get_order(order_id)
        except DeliveryError as err:
            self._say(str(err))
            return None

    # ---- главный цикл ----
    def run(self) -> None:
        actions = {
            "1": self.create_order,
            "2": self.show_orders,
            "3": self.change_status,
            "4": self.add_courier,
            "5": self.show_couriers,
            "6": self.show_products,
            "7": self.add_product,
        }
        while True:
            print(MENU)
            command = input("Выберите действие: ").strip()
            if command == "0":
                self._say("Работа завершена.")
                return
            action = actions.get(command)
            if action is None:
                self._say("Неверная команда, выберите пункт из меню.")
                continue
            try:
                action()
            except DeliveryError as err:
                self._say(f"Ошибка: {err}")

    # ---- создание заказа ----
    def create_order(self) -> None:
        if not any(p.stock > 0 for p in self.__service.list_products()):
            self._say("Нет товаров в наличии. Пополните склад (пункт 7).")
            return
        print("\n-- Новый заказ --")
        # Каждое поле запрашивается отдельно, пока не пройдёт проверку.
        name = self._ask("Имя клиента: ", Client.validate_name)
        phone = self._ask("Телефон клиента: ", Client.validate_phone)
        address = self._ask("Адрес доставки: ", Client.validate_address)
        order = self.__service.create_order(name, phone, address)
        print(f"Создан заказ №{order.id}. Добавьте позиции из каталога.")
        self._add_items(order)
        self._choose_delivery(order)

    def _add_items(self, order: Order) -> None:
        while True:
            self._print_products()
            product = self._ask("ID товара: ", self._parse_product)
            qty = self._ask("Количество: ",
                            lambda raw: self._parse_quantity(product, raw))
            self.__service.add_item(order.id, product.id, qty)
            print(f"Добавлено: {product.title} × {qty}.")
            if not any(p.stock > 0 for p in self.__service.list_products()):
                print("Все товары на складе закончились.")
                return
            if input("Добавить ещё позицию? (д/н): ").strip().lower() \
                    not in ("д", "да", "y", "yes"):
                return

    def _parse_product(self, raw: str) -> Product:
        product = self.__service.get_product(self._int(raw))
        product.check_available(1)      # товар с нулевым остатком не выбрать
        return product

    def _parse_quantity(self, product: Product, raw: str) -> int:
        quantity = self._positive_int(raw)
        product.check_available(quantity)
        return quantity

    def _choose_delivery(self, order: Order) -> None:
        """Спрашивает способ доставки; курьер назначается автоматически."""
        while True:
            print("\nСпособы доставки:")
            for i, method in enumerate(self.__service.delivery_methods, 1):
                cost = method.calculate_cost(order.items_total)
                note = ("" if self.__service.is_available(method)
                        else "  [недоступно: нет свободных курьеров]")
                print(f"{i}. {method.name} — {cost:.2f} руб., "
                      f"срок: {method.estimate_time()}{note}")
            print("0. Отменить заказ")
            choice = self._ask_int("Номер способа доставки: ")
            if choice == 0:
                self.__service.change_status(order.id, OrderStatus.CANCELLED)
                self._say("Заказ отменён, товары возвращены на склад.")
                return
            try:
                order = self.__service.choose_delivery(order.id, choice - 1)
            except DeliveryError as err:
                self._say(f"{err} Выберите другой способ.")
                continue
            if order.courier is not None:
                print(f"Курьер назначен автоматически: {order.courier.name}.")
            self._say(order.describe())
            return

    # ---- остальные сценарии ----
    def show_orders(self) -> None:
        orders = self.__service.list_orders()
        if not orders:
            self._say("Заказов пока нет.")
            return
        for order in orders:
            print("\n" + "-" * 40)
            print(order.describe())

    def change_status(self) -> None:
        order = self._pick_order()
        if order is None:
            return
        statuses = order.available_statuses()
        if not statuses:
            self._say(f"Заказ в статусе «{order.status.value}» — "
                      "дальнейшие переходы невозможны.")
            return
        print(f"Текущий статус: {order.status.value}. Можно перейти в:")
        for i, status in enumerate(statuses, 1):
            print(f"{i}. {status.value}")
        choice = self._ask_int("Номер статуса: ")
        if not 1 <= choice <= len(statuses):
            self._say("Такого варианта нет.")
            return
        order = self.__service.change_status(order.id, statuses[choice - 1])
        self._say(order.describe())

    def add_courier(self) -> None:
        name = self._ask_text("Имя курьера: ")
        courier = self.__service.add_courier(name)
        self._say(f"Добавлен курьер: {courier}")

    def show_couriers(self) -> None:
        couriers = self.__service.list_couriers()
        if not couriers:
            self._say("Курьеров пока нет.")
            return
        print()
        for courier in couriers:
            print(courier)

    # ---- каталог ----
    def _print_products(self) -> None:
        print("Каталог товаров:")
        for product in self.__service.list_products():
            print(f"  {product}")

    def show_products(self) -> None:
        if not self.__service.list_products():
            self._say("Каталог товаров пуст.")
            return
        print()
        self._print_products()

    def add_product(self) -> None:
        """Добавляет новый товар или пополняет склад существующего."""
        print("\n-- Добавление товара / пополнение склада --")
        title = self._ask("Название товара: ", Product.validate_title)
        existing = self.__service.find_product(title)
        if existing is not None:
            print(f"Товар уже есть в каталоге: {existing}")
            quantity = self._ask(
                "Сколько единиц добавить на склад: ",
                lambda raw: Product.validate_stock(self._int(raw))
            )
            product = self.__service.restock_product(existing.id, quantity)
            self._say(f"Склад пополнен: {product}")
            return
        price = self._ask(
            "Цена за единицу: ",
            lambda raw: Product.validate_price(self._float(raw)))
        stock = self._ask(
            "Количество на складе: ",
            lambda raw: Product.validate_stock(self._int(raw)))
        product = self.__service.add_product(title, price, stock)
        self._say(f"Товар добавлен: {product}")
