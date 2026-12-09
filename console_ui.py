"""Консольный интерфейс"""

from collections.abc import Callable

from client import Client
from errors import DeliveryError
from order import Order
from order_service import OrderService

MENU = """
===== Служба доставки =====
1. Создать заказ
2. Показать заказы
3. Выбрать способ доставки
4. Назначить курьера
5. Изменить статус заказа
6. Добавить курьера
7. Показать курьеров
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

    # ---- сценарии ----
    def run(self) -> None:
        actions = {
            "1": self.create_order,
            "2": self.show_orders,
            "3": self.choose_delivery,
            "4": self.assign_courier,
            "5": self.change_status,
            "6": self.add_courier,
            "7": self.show_couriers,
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

    def create_order(self) -> None:
        print("\n-- Новый заказ --")
        # Каждое поле запрашивается отдельно, пока не пройдёт проверку.
        name = self._ask("Имя клиента: ", Client.validate_name)
        phone = self._ask("Телефон клиента: ", Client.validate_phone)
        address = self._ask("Адрес доставки: ", Client.validate_address)
        order = self.__service.create_order(name, phone, address)
        print(f"Создан заказ №{order.id}. Добавьте позиции.")
        while True:
            title = self._ask_text("Название товара: ")
            qty = self._ask("Количество: ", self._positive_int)
            price = self._ask("Цена за единицу: ", self._non_negative_float)
            self.__service.add_item(order.id, title, qty, price)
            if input("Добавить ещё позицию? (д/н): ").strip().lower() \
                    not in ("д", "да", "y", "yes"):
                break
        self._say(order.describe())

    @classmethod
    def _positive_int(cls, raw: str) -> int:
        value = cls._int(raw)
        if value <= 0:
            raise ValueError("значение должно быть больше нуля")
        return value

    @classmethod
    def _non_negative_float(cls, raw: str) -> float:
        value = cls._float(raw)
        if value < 0:
            raise ValueError("значение не может быть отрицательным")
        return value

    def show_orders(self) -> None:
        orders = self.__service.list_orders()
        if not orders:
            self._say("Заказов пока нет.")
            return
        for order in orders:
            print("\n" + "-" * 40)
            print(order.describe())

    def choose_delivery(self) -> None:
        order = self._pick_order()
        if order is None:
            return
        methods = self.__service.delivery_methods
        print("Способы доставки:")
        for i, method in enumerate(methods, 1):
            cost = method.calculate_cost(order.items_total)
            print(f"{i}. {method.name} — {cost:.2f} руб., "
                  f"срок: {method.estimate_time()}")
        choice = self._ask_int("Номер способа: ")
        order = self.__service.set_delivery(order.id, choice - 1)
        self._say(f"Выбрано: {order.delivery.name}\n{order.describe()}")

    def assign_courier(self) -> None:
        order = self._pick_order()
        if order is None:
            return
        free = self.__service.list_couriers(only_available=True)
        if not free:
            self._say("Свободных курьеров нет. Добавьте курьера (пункт 6).")
            return
        print("Свободные курьеры:")
        for courier in free:
            print(f"  {courier}")
        courier_id = self._ask_int("ID курьера: ")
        order = self.__service.assign_courier(order.id, courier_id)
        self._say(f"Курьер назначен.\n{order.describe()}")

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