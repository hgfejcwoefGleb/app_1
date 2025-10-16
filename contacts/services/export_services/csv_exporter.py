import csv
from datetime import datetime

from django.http import StreamingHttpResponse

from integration_utils.bitrix24.exceptions import BitrixApiError

from .base_exporter import BaseExporter


class CSVExporter(BaseExporter):
    def export(self):
        try:

            def generate_csv():
                class Echo:
                    def write(self, value):
                        return value

                writer = csv.writer(Echo())

                headers = self._get_export_headers()
                if not headers:
                    raise ValueError("Не удалось получить заголовки для экспорта")
                yield writer.writerow(headers)

                for batch in self._get_contacts_generator():
                    for contact in batch:
                        prepared_contact = self._prepare_contact_data(contact)
                        row_data = self._get_export_data_row(prepared_contact)
                        yield writer.writerow(row_data)

            response = StreamingHttpResponse(
                (line.encode("utf-8") for line in generate_csv()),
                content_type="text/csv; charset=utf-8",
            )
            file_name = f"contacts_export_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
            response["Content-Disposition"] = f'attachment; filename="{file_name}"'
            return response
        except BitrixApiError as e:
            print(f"Ошибка Битрикс24 при импорте csv файла {e}")
            raise
        except Exception as e:
            print(f"Ошибка при импорте csv файла {e}")
            raise
