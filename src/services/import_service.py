import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass
class ImportResult:
    success: bool
    applications: list
    errors: list

    @property
    def imported_count(self):
        return len(self.applications)


class ImportService:
    HEADERS = [
        "id",
        "recipient_name",
        "address",
        "deadline"
    ]

    def __init__(self, application_factory=None):
        self.application_factory = application_factory

    def _create_application(self, row):
        if self.application_factory is None:
            from src.models.application import Application
            factory = Application
        else:
            factory = self.application_factory

        return factory(
            id=row["id"],
            recipient_name=row["recipient_name"],
            address=row["address"],
            deadline=date.fromisoformat(row["deadline"]),
            status="новая",
            courier_id=None
        )

    @staticmethod
    def _get_value(application, field):
        if isinstance(application, dict):
            return application.get(field)

        return getattr(application, field)

    def import_file(self, file_path, existing_applications=None):
        path = Path(file_path)
        existing_applications = existing_applications or []

        if not path.exists():
            return ImportResult(
                False, [], ["Файл не найден"]
            )

        imported = []
        errors = []
        seen_ids = {
            str(self._get_value(app, "id"))
            for app in existing_applications
        }

        try:
            with path.open(
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as file:
                reader = csv.DictReader(file)

                if reader.fieldnames != self.HEADERS:
                    return ImportResult(
                        False,
                        [],
                        ["Строка 1: неверные заголовки CSV"]
                    )

                for line_number, row in enumerate(reader, start=2):
                    application_id = (row.get("id") or "").strip()
                    name = (row.get("recipient_name") or "").strip()
                    address = (row.get("address") or "").strip()
                    deadline = (row.get("deadline") or "").strip()

                    if not application_id:
                        errors.append(
                            f"Строка {line_number}: пустой номер заявки"
                        )
                        continue

                    if application_id in seen_ids:
                        errors.append(
                            f"Строка {line_number}: повторяющийся номер заявки"
                        )
                        continue

                    if not name:
                        errors.append(
                            f"Строка {line_number}: не указано имя получателя"
                        )
                        continue

                    if not address:
                        errors.append(
                            f"Строка {line_number}: не указан адрес"
                        )
                        continue

                    try:
                        date.fromisoformat(deadline)
                    except ValueError:
                        errors.append(
                            f"Строка {line_number}: некорректная дата"
                        )
                        continue

                    try:
                        application = self._create_application({
                            "id": application_id,
                            "recipient_name": name,
                            "address": address,
                            "deadline": deadline
                        })
                    except (TypeError, ValueError) as error:
                        errors.append(
                            f"Строка {line_number}: {error}"
                        )
                        continue

                    imported.append(application)
                    seen_ids.add(application_id)

        except (OSError, csv.Error, UnicodeError) as error:
            return ImportResult(
                False,
                [],
                [f"Ошибка чтения файла: {error}"]
            )

        if errors:
            return ImportResult(
                success=False,
                applications=[],
                errors=errors
            )

        return ImportResult(
            success=True,
            applications=imported,
            errors=[]
        )