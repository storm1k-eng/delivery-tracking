from pathlib import Path

from src.services.delivery_service import DeliveryService
from src.services.courier_service import CourierService
from src.interface.menu import ConsoleMenu
from src.utils.config_loader import load_settings
from src.utils.logger import get_logger


def main():
    try:
        settings = load_settings("config/settings.json")

        paths = [
            settings["applications_path"],
            settings["couriers_path"],
            settings["report_path"],
            settings["log_path"],
        ]
        if len(set(Path(p).resolve() for p in paths)) != len(paths):
            raise ValueError(
                "Пути к журналу, заявкам, курьерам и отчёту должны быть разными файлами."
            )

        delivery = DeliveryService(
            settings["applications_path"],
            settings["couriers_path"],
        )
        courier = CourierService(
            settings["couriers_path"],
            settings["applications_path"],
        )
        logger = get_logger(settings["log_path"])
        ConsoleMenu(delivery, courier, settings, logger).run()
    except (ValueError, OSError) as error:
        print(f"Не удалось запустить программу: {error}")


if __name__ == "__main__":
    main()