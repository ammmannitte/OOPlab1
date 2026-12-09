from client import Client
from courier import Courier
from delivery_methods import DeliveryMethod
from errors import DeliveryError
from order_item import OrderItem
from statuses import FINAL_STATUSES, STATUS_FLOW, OrderStatus


class Order:
    """Заказ: композиция клиента, позиций, способа доставки и курьера."""

    def __init__(self, order_id: int, client: Client):
        if order_id <= 0:
            raise DeliveryError("Номер заказа должен быть положительным.")
        self.__id = order_id
        self.__client = client
        self.__items: list[OrderItem] = []
        self.__delivery: DeliveryMethod | None = None
        self.__courier: Courier | None = None
        self.__status = OrderStatus.NEW

    '''чтение состояния'''
    @property
    def id(self) -> int:
        return self.__id

    @property
    def client(self) -> Client:
        return self.__client

    @property
    def items(self) -> tuple[OrderItem, ...]:
        return tuple(self.__items)

    @property
    def delivery(self) -> DeliveryMethod | None:
        return self.__delivery

    @property
    def courier(self) -> Courier | None:
        return self.__courier

    @property
    def status(self) -> OrderStatus:
        return self.__status

    @property
    def items_total(self) -> float:
        return sum(item.total for item in self.__items)

    @property
    def delivery_cost(self) -> float:
        if self.__delivery is None:
            return 0.0
        return self.__delivery.calculate_cost(self.items_total)

    @property
    def total(self) -> float:
        """Итоговая стоимость: товары + доставка."""
        return self.items_total + self.delivery_cost

    '''операции'''
    def _ensure_editable(self) -> None:
        if self.__status not in (OrderStatus.NEW, OrderStatus.CONFIRMED):
            raise DeliveryError(
                f"Заказ в статусе «{self.__status.value}» изменять нельзя."
            )

    def add_item(self, item: OrderItem) -> None:
        """Добавляет позицию (только пока заказ новый)."""
        if self.__status is not OrderStatus.NEW:
            raise DeliveryError("Позиции можно добавлять только в новый заказ.")
        self.__items.append(item)

    def set_delivery(self, delivery: DeliveryMethod) -> None:
        """Выбирает способ доставки; лишнего курьера освобождает."""
        self._ensure_editable()
        self.__delivery = delivery
        if not delivery.requires_courier:
            self._release_courier()

    def assign_courier(self, courier: Courier) -> None:
        """Назначает курьера, если способ доставки это предусматривает."""
        self._ensure_editable()
        if self.__delivery is None:
            raise DeliveryError("Сначала выберите способ доставки.")
        if not self.__delivery.requires_courier:
            raise DeliveryError(
                f"Для способа «{self.__delivery.name}» курьер не требуется."
            )
        courier.mark_busy()
        self._release_courier()
        self.__courier = courier

    def available_statuses(self) -> list[OrderStatus]:
        """Статусы, в которые заказ можно перевести из текущего."""
        result = set(STATUS_FLOW[self.__status])
        if self.__status is OrderStatus.CONFIRMED and self.__delivery:
            dispatch = {OrderStatus.IN_TRANSIT, OrderStatus.READY_FOR_PICKUP}
            result -= dispatch - {self.__delivery.dispatch_status}
        return sorted(result, key=lambda s: list(OrderStatus).index(s))

    def change_status(self, new_status: OrderStatus) -> None:
        """Переводит заказ в новый статус, проверяя допустимость."""
        if new_status not in self.available_statuses():
            raise DeliveryError(
                f"Переход «{self.__status.value}» → «{new_status.value}» "
                "недопустим."
            )
        if new_status is OrderStatus.CONFIRMED:
            if not self.__items:
                raise DeliveryError("Нельзя подтвердить заказ без позиций.")
            if self.__delivery is None:
                raise DeliveryError("Нельзя подтвердить заказ без доставки.")
        if (new_status is OrderStatus.IN_TRANSIT
                and self.__courier is None):
            raise DeliveryError("Нельзя отправить заказ: не назначен курьер.")
        self.__status = new_status
        if new_status in FINAL_STATUSES:
            self._release_courier()

    def _release_courier(self) -> None:
        if self.__courier is not None:
            self.__courier.mark_available()
            self.__courier = None

    def describe(self) -> str:
        """Текстовая карточка заказа."""
        lines = [
            f"Заказ №{self.__id} — {self.__status.value}",
            f"Клиент: {self.__client}",
            "Позиции:",
        ]
        lines += [f"  - {item}" for item in self.__items] or ["  (пусто)"]
        if self.__delivery:
            lines.append(
                f"Доставка: {self.__delivery.name}, "
                f"{self.delivery_cost:.2f} руб., срок: "
                f"{self.__delivery.estimate_time()}"
            )
            if self.__delivery.requires_courier:
                courier = self.__courier.name if self.__courier else "не назначен"
                lines.append(f"Курьер: {courier}")
        else:
            lines.append("Доставка: не выбрана")
        lines.append(f"Итого: {self.total:.2f} руб.")
        return "\n".join(lines)
