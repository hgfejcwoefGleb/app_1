import io
from plistlib import InvalidFileException

from openpyxl import load_workbook

from integration_utils.bitrix24.exceptions import BitrixApiError

from .base_importer import BaseImporter


class XLSXImporter(BaseImporter):

    def _import_large_file(self):
        try:
            self.file.seek(0)

            batch = []
            num_errors = 0
            workbook = None

            workbook = load_workbook(
                self.file,
                read_only=True,
                data_only=True,
            )

            sheet = workbook.active

            headers = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True))

            if sheet.max_row < 2:
                raise ValueError(
                    "Файл не содержит данных (только заголовки или пустой)"
                )

            if not headers:
                raise ValueError("Не удалось прочитать заголовки файла")

            key_mapping = {
                "имя": "имя",
                "фамилия": "фамилия",
                "номер телефона": "номер телефона",
                "почта": "почта",
                "компания": "компания",
            }

            for row_values in sheet.iter_rows(min_row=2, values_only=True):
                contact_dict = {}
                for i, header in enumerate(headers):
                    if header in key_mapping:
                        value = row_values[i]
                        contact_dict[key_mapping[header]] = (
                            str(value) if value is not None else ""
                        )

                batch.append(contact_dict)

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

        except InvalidFileException as e:
            print(f"екорректный XLSX файл: {e}")
            raise
        except BitrixApiError as e:
            print(f"Ошибка API Битрикс24: {e}")
            raise
        except ValueError as e:
            print(f"Ошибка данных: {e}")
            raise
        except MemoryError as e:
            print(f"Недостаточно памяти: {e}")
            raise
        except Exception as e:
            print(f"Неожиданная ошибка при импорте XLSX: {e}")
            raise
        finally:
            if workbook:
                workbook.close()

    def _import_small_file(self):
        try:
            self.file.seek(0)
            workbook = load_workbook(filename=io.BytesIO(self.file.read()))
            sheet = workbook.active

            if sheet.max_row < 2:
                raise ValueError("Файл не содержит данных")

            headers = [cell.value for cell in sheet[1]]
            row_data = []

            if not headers:
                raise ValueError("Не удалось прочитать заголовки")

            key_mapping = {
                "имя": "имя",
                "фамилия": "фамилия",
                "номер телефона": "номер телефона",
                "почта": "почта",
                "компания": "компания",
            }
            for row in sheet.iter_rows(min_row=2, values_only=True):
                contact_dict = {}
                for header, value in zip(headers, row):
                    if header in key_mapping:
                        contact_dict[key_mapping[header]] = (
                            str(value) if value is not None else ""
                        )
                row_data.append(contact_dict)

            prepared_data = self._prepare_contact_data(row_data)
            num_errors = self._send_contact_batches(prepared_data, self.update_existing)
            return num_errors
        except InvalidFileException as e:
            print(f"Некорректный XLSX файл: {e}")
            raise
        except BitrixApiError as e:
            print(f"Ошибка API Битрикс24: {e}")
            raise
        except ValueError as e:
            print(f"Ошибка данных: {e}")
            raise
        except MemoryError as e:
            print(f"Недостаточно памяти: {e}")
            raise ValueError("Файл слишком большой для обработки")
        except Exception as e:
            print(f"Неожиданная ошибка при импорте XLSX: {e}")
            raise ValueError(f"Ошибка обработки файла: {str(e)}")
        finally:
            if workbook:
                workbook.close()
