"""Сервис управления заказами и курьерами (бизнес-логика без ввода/вывода)."""

from client import Client
from courier import Courier
from delivery_methods import (DeliveryMethod, ExpressDelivery, PickupDelivery,
                              StandardDelivery)
from errors import DeliveryError
from order import Order
from order_item import OrderItem
from product import Product
from statuses import OrderStatus


class OrderService:
    """Хранит заказы, курьеров и способы доставки; выполняет операции."""

    def __init__(self) -> None:
        self.__orders: dict[int, Order] = {}
        self.__couriers: dict[int, Courier] = {}
        self.__products: dict[int, Product] = {}
        self.__delivery_methods: list[DeliveryMethod] = [
            StandardDelivery(), ExpressDelivery(), PickupDelivery(),
        ]
        self.__next_order_id = 1
        self.__next_client_id = 1
        self.__next_courier_id = 1
        self.__next_product_id = 1

    # ---- заказы ----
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

    def add_item(self, order_id: int, product_id: int, quantity: int) -> None:
        """Добавляет товар из каталога в заказ и списывает его со склада."""
        product = self.get_product(product_id)
        order = self.get_order(order_id)
        product.check_available(quantity)
        order.add_item(OrderItem(product.title, quantity, product.price,
                                 product.id))
        product.reserve(quantity)

    def is_available(self, method: DeliveryMethod) -> bool:
        """Способ доступен, если курьер не нужен или есть свободный курьер."""
        return not method.requires_courier or bool(self.list_couriers(True))

    def choose_delivery(self, order_id: int, method_index: int) -> Order:
        """Выбирает способ доставки; если нужен курьер, назначает свободного."""
        methods = self.__delivery_methods
        if not 0 <= method_index < len(methods):
            raise DeliveryError("Такого способа доставки нет.")
        method = methods[method_index]
        order = self.get_order(order_id)
        courier = None
        if method.requires_courier:
            free = self.list_couriers(only_available=True)
            if not free:
                raise DeliveryError(
                    f"Способ доставки «{method.name}» недоступен: "
                    "нет свободных курьеров.")
            courier = free[0]
        order.set_delivery(method)
        if courier is not None:
            order.assign_courier(courier)
        return order

    def change_status(self, order_id: int, status: OrderStatus) -> Order:
        order = self.get_order(order_id)
        order.change_status(status)
        if status is OrderStatus.CANCELLED:
            self._return_to_stock(order)
        return order

    def _return_to_stock(self, order: Order) -> None:
        """При отмене заказа возвращает его товары на склад."""
        for item in order.items:
            if item.product_id is not None:
                self.get_product(item.product_id).restock(item.quantity)

    @property
    def delivery_methods(self) -> tuple[DeliveryMethod, ...]:
        return tuple(self.__delivery_methods)

    # ---- курьеры ----
    def add_courier(self, name: str) -> Courier:
        courier = Courier(self.__next_courier_id, name)
        self.__couriers[courier.id] = courier
        self.__next_courier_id += 1
        return courier

    def list_couriers(self, only_available: bool = False) -> list[Courier]:
        return [c for c in self.__couriers.values()
                if c.is_available or not only_available]

    # ---- каталог товаров ----
    def add_product(self, title: str, price: float, stock: int) -> Product:
        title = Product.validate_title(title)
        if any(p.title.lower() == title.lower() for p in self.__products.values()):
            raise DeliveryError(f"Товар «{title}» уже есть в каталоге.")
        product = Product(self.__next_product_id, title, price, stock)
        self.__products[product.id] = product
        self.__next_product_id += 1
        return product

    def find_product(self, title: str) -> Product | None:
        """Ищет товар по названию (без учёта регистра)."""
        title = title.strip().lower()
        for product in self.__products.values():
            if product.title.lower() == title:
                return product
        return None

    def restock_product(self, product_id: int, quantity: int) -> Product:
        """Пополняет склад: увеличивает остаток товара на quantity."""
        product = self.get_product(product_id)
        product.restock(quantity)
        return product

    def get_product(self, product_id: int) -> Product:
        try:
            return self.__products[product_id]
        except KeyError:
            raise DeliveryError(f"Товар №{product_id} не найден.") from None

    def list_products(self) -> list[Product]:
        return list(self.__products.values())
