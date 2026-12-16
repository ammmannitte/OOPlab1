"""Точка входа: консольный симулятор службы доставки."""

from console_ui import ConsoleUI
from order_service import OrderService


def main() -> None:
    service = OrderService()
    service.add_courier("Иван Петров")
    service.add_courier("Анна Смирнова")
    for title, price, stock in (("Книга", 500, 10), ("Чай", 250, 20),
                                ("Кофе", 400, 5), ("Блокнот", 120, 30),
                                ("Ручка", 60, 50)):
        service.add_product(title, price, stock)
    try:
        ConsoleUI(service).run()
    except (EOFError, KeyboardInterrupt):
        print("\nРабота завершена.")


if __name__ == "__main__":
    main()
