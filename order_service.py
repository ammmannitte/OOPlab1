"""Сервис управления заказами и курьерами"""

from client import Client
from courier import Courier
from delivery_methods import (DeliveryMethod, ExpressDelivery, PickupDelivery,
                              StandardDelivery)
from errors import DeliveryError
from order import Order
from order_item import OrderItem
from statuses import OrderStatus


class OrderService:
    """Хранит заказы, курьеров и способы доставки; выполняет операции."""

    def __init__(self) -> None:
        self.__orders: dict[int, Order] = {}
        self.__couriers: dict[int, Courier] = {}
        self.__delivery_methods: list[DeliveryMethod] = [
            StandardDelivery(), ExpressDelivery(), PickupDelivery(),
        ]
        self.__next_order_id = 1
        self.__next_client_id = 1
        self.__next_courier_id = 1

    ''' заказы '''
    def create_order(self, name: str, phone: str, address: str) -> Order:
        client = Client(self.__next_client_id, name, phone, address)
        order = Order(self.__next_order_id, client)
        self.__orders[order.id] = order
        self.__next_client_id += 1
        self.__next_order_id += 1
        return order

    def get_order(self, order_id: int) -> Order:
        try:
            return self.__orders[order_id]
        except KeyError:
            raise DeliveryError(f"Заказ №{order_id} не найден.") from None

    def list_orders(self) -> list[Order]:
        return list(self.__orders.values())

    def add_item(self, order_id: int, title: str, quantity: int,
                 price: float) -> None:
        self.get_order(order_id).add_item(OrderItem(title, quantity, price))

    def set_delivery(self, order_id: int, method_index: int) -> Order:
        methods = self.__delivery_methods
        if not 0 <= method_index < len(methods):
            raise DeliveryError("Такого способа доставки нет.")
        order = self.get_order(order_id)
        order.set_delivery(methods[method_index])
        return order

    def change_status(self, order_id: int, status: OrderStatus) -> Order:
        order = self.get_order(order_id)
        order.change_status(status)
        return order

    @property
    def delivery_methods(self) -> tuple[DeliveryMethod, ...]:
        return tuple(self.__delivery_methods)

    '''курьеры '''
    def add_courier(self, name: str) -> Courier:
        courier = Courier(self.__next_courier_id, name)
        self.__couriers[courier.id] = courier
        self.__next_courier_id += 1
        return courier

    def list_couriers(self, only_available: bool = False) -> list[Courier]:
        return [c for c in self.__couriers.values()
                if c.is_available or not only_available]

    def assign_courier(self, order_id: int, courier_id: int) -> Order:
        order = self.get_order(order_id)
        try:
            courier = self.__couriers[courier_id]
        except KeyError:
            raise DeliveryError(f"Курьер №{courier_id} не найден.") from None
        order.assign_courier(courier)
        return order