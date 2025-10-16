import csv
import io

from setuptools.config._validate_pyproject import ValidationError

from .base_importer import BaseImporter


class CSVImporter(BaseImporter):
    def _import_large_file(self):
        self.file.seek(0)
        text_file = io.TextIOWrapper(self.file, encoding="utf-8")
        try:
            reader = csv.DictReader(text_file)

            batch = []
            num_errors = 0

            for row in reader:
                batch.append(row)
                if len(batch) >= self.batch_size:
                    prepared_data = self._prepare_contact_data(batch)
                    num_errors += self._send_contact_batches(
                        prepared_data, self.update_existing
                    )
                    batch = []

            if batch:
                prepared_data = self._prepare_contact_data(batch)
                num_errors += self._send_contact_batches(
                    prepared_data, self.update_existing
                )
            return num_errors
        except csv.Error as e:
            print(f"CSV Error при импорте файла CSV большого размера: {e}")
            raise
        except Exception as e:
            print(f"Ошибка при импорте файла CSV большого размера")
            raise
        finally:
            text_file.detach()

    def _import_small_file(self):
        try:
            file_content = self.file.read().decode("utf-8")
            text_wrapper = io.StringIO(file_content)
            reader = csv.DictReader(text_wrapper)
            row_data = list(reader)
            prepared_data = self._prepare_contact_data(row_data)
            num_errors = self._send_contact_batches(prepared_data, self.update_existing)
            return num_errors
        except IOError as e:
            raise ValidationError(f"Ошибка чтения файла: {str(e)}")
        except OSError as e:
            raise ValidationError(f"Системная ошибка при чтении файла: {str(e)}")
        except MemoryError as e:
            raise ValidationError("Файл слишком большой для обработки")
        except AttributeError as e:
            print(f"Ошибка при чтении файла, у объекта нет данного метода {e}")
            raise
        except Exception as e:
            print(f"Ошибка при импорте файла {e}")
            raise
