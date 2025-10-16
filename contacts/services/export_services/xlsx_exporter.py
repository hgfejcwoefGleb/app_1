import io
from datetime import datetime

from django.http import StreamingHttpResponse
from openpyxl import Workbook

from integration_utils.bitrix24.exceptions import BitrixApiError

from .base_exporter import BaseExporter


class XLSXExporter(BaseExporter):
    try:

        def export(self):
            def generate_xlsx_completely_streaming():
                buffer = io.BytesIO()
                wb = Workbook(write_only=True)
                ws = wb.create_sheet(title="Контакты")
                ws.append(self._get_export_headers())
                contact_count = 0
                for batch in self._get_contacts_generator():
                    for contact in batch:
                        contact_count += 1
                        print(contact_count)
                        prepared = self._prepare_contact_data(contact)
                        row = self._get_export_data_row(prepared)
                        ws.append(row)

                wb.save(buffer)
                buffer.seek(0)

                while True:
                    data = buffer.read(4096)
                    if not data:
                        break
                    yield data
                buffer.close()

            response = StreamingHttpResponse(
                generate_xlsx_completely_streaming(),
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            filename = f"contacts_export_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
            response["Content-Disposition"] = f'attachment; filename="{filename}"'
            return response

    except BitrixApiError as e:
        print(f"Ошибка Битрикс24 при экспорте csv файла {e}")
        raise
    except Exception as e:
        print(f"Ошибка при экспорте csv файла {e}")
        raise
