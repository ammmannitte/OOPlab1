"""Способы доставки: общий контракт и три реализации."""

from abc import ABC, abstractmethod

from statuses import OrderStatus


class DeliveryMethod(ABC):
    """Контракт способа доставки."""

    requires_courier: bool = True
    dispatch_status: OrderStatus = OrderStatus.IN_TRANSIT

    @property
    @abstractmethod
    def name(self) -> str:
        """Название способа доставки."""

    @abstractmethod
    def calculate_cost(self, items_total: float) -> float:
        """Стоимость доставки для заказа на сумму items_total."""

    @abstractmethod
    def estimate_time(self) -> str:
        """Ориентировочный срок доставки."""

    def __str__(self) -> str:
        return self.name


class StandardDelivery(DeliveryMethod):
    """Стандартная доставка курьером."""

    BASE_COST = 250.0
    FREE_FROM = 3000.0

    @property
    def name(self) -> str:
        return "Стандартная доставка"

    def calculate_cost(self, items_total: float) -> float:
        return 0.0 if items_total >= self.FREE_FROM else self.BASE_COST

    def estimate_time(self) -> str:
        return "1–3 дня"


class ExpressDelivery(DeliveryMethod):
    """Экспресс-доставка"""

    BASE_COST = 600.0
    PERCENT = 0.05

    @property
    def name(self) -> str:
        return "Экспресс-доставка"

    def calculate_cost(self, items_total: float) -> float:
        return self.BASE_COST + items_total * self.PERCENT

    def estimate_time(self) -> str:
        return "2–4 часа"


class PickupDelivery(DeliveryMethod):
    """Самовывоз: бесплатно, курьер не нужен."""

    requires_courier = False
    dispatch_status = OrderStatus.READY_FOR_PICKUP

    @property
    def name(self) -> str:
        return "Самовывоз"

    def calculate_cost(self, items_total: float) -> float:
        return 0.0

    def estimate_time(self) -> str:
        return "готов к выдаче через 1 час"
