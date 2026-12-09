"""Статусы заказа и карта допустимых переходов между ними."""

from enum import Enum


class OrderStatus(Enum):
    """Возможные статусы заказа."""

    NEW = "Новый"
    CONFIRMED = "Подтверждён"
    IN_TRANSIT = "В пути"
    READY_FOR_PICKUP = "Готов к выдаче"
    DELIVERED = "Выдан / доставлен"
    CANCELLED = "Отменён"


# Карта переходов: из какого статуса в какие можно перейти.
STATUS_FLOW: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.NEW: {OrderStatus.CONFIRMED, OrderStatus.CANCELLED},
    OrderStatus.CONFIRMED: {
        OrderStatus.IN_TRANSIT,
        OrderStatus.READY_FOR_PICKUP,
        OrderStatus.CANCELLED,
    },
    OrderStatus.IN_TRANSIT: {OrderStatus.DELIVERED, OrderStatus.CANCELLED},
    OrderStatus.READY_FOR_PICKUP: {OrderStatus.DELIVERED, OrderStatus.CANCELLED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
}

# Статусы, после которых заказ закрыт и курьер освобождается.
FINAL_STATUSES = {OrderStatus.DELIVERED, OrderStatus.CANCELLED}