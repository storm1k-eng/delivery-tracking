from pathlib import Path


from src.services.delivery_service import DeliveryService
from src.services.courier_service import CourierService
from src.interface.menu import ConsoleMenu
from src.utils.config_loader import load_settings
from src.utils.logger import get_logger



def main():
    try:
        settings = load_settings("config/settings.json")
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