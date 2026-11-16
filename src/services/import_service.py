import csv
from dataclasses import dataclass, field
from pathlib import Path

from src.models.application import Application
from src.storage.csv_storage import CSVStorage


IMPORT_HEADERS = [
    "id",
    "recipient_name",
    "address",
    "deadline",
]

APPLICATION_HEADERS = [
    "id",
    "recipient_name",
    "address",
    "deadline",
    "status",
    "courier_id",
]


@dataclass
class ImportResult:
    success: bool
    imported_count: int = 0
    errors: list = field(default_factory=list)


class ImportService:
    def __init__(self, applications_path, storage=None):
        self.applications_path = Path(applications_path)
        self.storage = storage or CSVStorage()

    def import_file(self, file_path):
        file_path = Path(file_path)

        try:
            existing_rows = self.storage.read_rows(
                self.applications_path,
                APPLICATION_HEADERS,
            )

            existing_ids = {
                str(row.get("id") or "").strip()
                for row in existing_rows
            }

            imported_ids = set()
            new_applications = []
            errors = []

            with file_path.open(
                "r",
                encoding="utf-8-sig",
                newline="",
            ) as file:
                reader = csv.DictReader(file)

                if reader.fieldnames != IMPORT_HEADERS:
                    return ImportResult(
                        success=False,
                        errors=["Неверные заголовки CSV-файла"],
                    )

                for line_number, row in enumerate(reader, start=2):
                    try:
                        if None in row:
                            raise ValueError(
                                "Количество столбцов не соответствует заголовкам"
                            )

                        application = Application(
                            id=row.get("id"),
                            recipient_name=row.get("recipient_name"),
                            address=row.get("address"),
                            deadline=row.get("deadline"),
                        )

                        if application.id in existing_ids:
                            raise ValueError(
                                "Заявка с таким ID уже существует в базе"
                            )

                        if application.id in imported_ids:
                            raise ValueError(
                                "Повторяющийся ID внутри импортируемого файла"
                            )

                        imported_ids.add(application.id)
                        new_applications.append(application)

                    except (ValueError, TypeError, KeyError) as error:
                        errors.append(
                            f"Строка {line_number}: {error}"
                        )

            if errors:
                return ImportResult(
                    success=False,
                    imported_count=0,
                    errors=errors,
                )

            new_rows = [
                application.to_dict()
                for application in new_applications
            ]

            self.storage.write_rows(
                self.applications_path,
                existing_rows + new_rows,
                APPLICATION_HEADERS,
            )

            return ImportResult(
                success=True,
                imported_count=len(new_rows),
                errors=[],
            )

        except (OSError, csv.Error, ValueError) as error:
            return ImportResult(
                success=False,
                imported_count=0,
                errors=[str(error)],
            )