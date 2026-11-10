import csv
from pathlib import Path


class CSVStorage:
    @staticmethod
    def read_rows(file_path, expected_headers=None):
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Файл не найден: {path}"
            )

        with path.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:
            reader = csv.DictReader(file)

            if reader.fieldnames is None:
                raise ValueError("CSV-файл не содержит заголовков")

            if expected_headers is not None:
                if reader.fieldnames != expected_headers:
                    raise ValueError(
                        "Неверные заголовки CSV-файла"
                    )

            return list(reader)

    @staticmethod
    def write_rows(file_path, rows, headers):
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open(
            "w",
            encoding="utf-8-sig",
            newline=""
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=headers
            )

            writer.writeheader()
            writer.writerows(rows)

    @staticmethod
    def append_rows(file_path, rows, headers):
        path = Path(file_path)

        if path.exists():
            existing = CSVStorage.read_rows(
                path,
                expected_headers=headers
            )
        else:
            existing = []

        CSVStorage.write_rows(
            path,
            existing + list(rows),
            headers
        )