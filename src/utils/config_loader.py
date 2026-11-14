import json
from pathlib import Path


DEFAULT_SETTINGS = {
    "applications_path": "data/applications.csv",
    "couriers_path": "data/couriers.csv",
    "report_path": "reports/delivery_report.xlsx",
    "log_path": "logs/actions.log",
}


def load_settings(path="config/settings.json"):
    settings_path = Path(path)
    try:
        # ПРАВКА 1: используем utf-8-sig для чтения файлов с BOM
        with settings_path.open("r", encoding="utf-8-sig") as file:
            raw = json.load(file)
    except FileNotFoundError as error:
        raise ValueError(f"Файл настроек не найден: {settings_path}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"Некорректный JSON в настройках: {error}") from error
    except OSError as error:
        raise ValueError(f"Не удалось прочитать настройки: {error}") from error

    if not isinstance(raw, dict):
        raise ValueError("Настройки должны быть JSON-объектом")

    result = dict(DEFAULT_SETTINGS)
    result.update(raw)

    for key in DEFAULT_SETTINGS:
        value = result.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"В настройке «{key}» должен быть указан путь")

    # ПРАВКА 2: проверка, что все пути уникальны
    paths = {
        "applications_path": Path(result["applications_path"]).resolve(),
        "couriers_path": Path(result["couriers_path"]).resolve(),
        "report_path": Path(result["report_path"]).resolve(),
        "log_path": Path(result["log_path"]).resolve(),
    }

    seen = {}
    for key, path in paths.items():
        if path in seen:
            raise ValueError(
                f"Пути «{seen[path]}» и «{key}» указывают на один и тот же файл: {path}. "
                "Укажите разные файлы для заявок, курьеров, отчёта и журнала."
            )
        seen[path] = key

    return result