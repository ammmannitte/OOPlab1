"""Точка входа: консольный симулятор службы доставки."""

from console_ui import ConsoleUI
from order_service import OrderService


def main() -> None:
    service = OrderService()
    service.add_courier("Иван Петров")
    service.add_courier("Анна Смирнова")
    try:
        ConsoleUI(service).run()
    except (EOFError, KeyboardInterrupt):
        print("\nРабота завершена.")


if __name__ == "__main__":
    main()