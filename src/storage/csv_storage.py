import csv
import os
import tempfile
from pathlib import Path


class CSVStorage:
    """Чтение и безопасная запись CSV-файлов."""

    @staticmethod
    def read_rows(path, headers):
        path = Path(path)

        if not path.exists() or path.stat().st_size == 0:
            return []

        with path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            if reader.fieldnames != list(headers):
                raise ValueError(
                    f"Неверные заголовки CSV-файла: {reader.fieldnames}"
                )

            return list(reader)

    @staticmethod
    def write_rows(path, rows, headers):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                suffix=".tmp",
                prefix=f"{path.stem}_",
                dir=path.parent,
                delete=False,
            ) as temp_file:
                temp_path = Path(temp_file.name)

                writer = csv.DictWriter(
                    temp_file,
                    fieldnames=list(headers),
                    extrasaction="raise",
                )

                writer.writeheader()
                writer.writerows(rows)

                temp_file.flush()
                os.fsync(temp_file.fileno())

            os.replace(temp_path, path)

        except Exception:
            if temp_path is not None and temp_path.exists():
                temp_path.unlink()
            raise

    @staticmethod
    def append_rows(path, rows, headers):
        existing_rows = CSVStorage.read_rows(path, headers)
        CSVStorage.write_rows(
            path,
            existing_rows + list(rows),
            headers,
        )