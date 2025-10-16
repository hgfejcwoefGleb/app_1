from abc import ABC, abstractmethod

from integration_utils.bitrix24.exceptions import BitrixApiError
from integration_utils.bitrix24.functions.call_list_fast import call_list_fast


class BaseExporter(ABC):
    def __init__(self, but, *args, **kwargs):
        self.but = but

    def _get_contacts_generator(self, batch_size=500):
        try:
            contacts_generator = call_list_fast(
                self.but,
                "crm.contact.list",
                params={
                    "select": self._get_contact_fields(),
                },
            )
            current_batch = []
            for contact in contacts_generator:
                current_batch.append(contact)
                if len(current_batch) >= batch_size:
                    comp_map = self._get_companies_names(current_batch)
                    current_batch = self._map_comp_names_with_contacts(
                        current_batch, comp_map
                    )
                    yield current_batch
                    current_batch = []

            if current_batch:
                yield current_batch

        except BitrixApiError as e:
            print(f"Ошибка Битрикс24 при получении генератора контактов {e}")
            raise
        except Exception as e:
            print(f"Ошибка при получении генератора контактов {e}")
            raise

    def _get_companies_names(self, batch):
        try:
            comp_map = {}
            company_ids = [
                contact["COMPANY_ID"] for contact in batch if contact.get("COMPANY_ID")
            ]
            if not company_ids:
                return comp_map

            companies_result = self.but.call_api_method(
                "crm.company.list",
                {"filter": {"ID": company_ids}, "select": ["ID", "TITLE"]},
            )

            for company in companies_result.get("result", []):
                comp_map[company["ID"]] = company.get("TITLE", "")
            return comp_map
        except BitrixApiError as e:
            print(f"Ошибка Битрикс24 при получении компаний {e}")
            raise
        except Exception as e:
            print(f"Ошибка при получении компаний {e}")
            raise

    def _map_comp_names_with_contacts(self, batch, comp_map):
        for contact in batch:
            if contact["COMPANY_ID"] == "0":
                contact["COMPANY"] = "Не указана"
            else:
                contact["COMPANY"] = comp_map[contact["COMPANY_ID"]]
        return batch

    def _get_contact_fields(self):
        return ["NAME", "LAST_NAME", "PHONE", "EMAIL", "COMPANY_ID"]

    def _prepare_contact_data(self, contact):
        return {
            "name": contact.get("NAME"),
            "last_name": contact.get("LAST_NAME"),
            "phone": self._get_phone(contact),
            "email": self._get_email(contact),
            "company": contact.get("COMPANY"),
        }

    def _get_phone(self, contact):
        return contact.get("PHONE")[0].get("VALUE") if contact.get("PHONE") else None

    def _get_email(self, contact):
        return contact.get("EMAIL")[0].get("VALUE") if contact.get("EMAIL") else None

    def _get_export_headers(self):
        return ["имя", "фамилия", "номер_телефона", "почта", "компания"]

    def _get_export_data_row(self, prepared_contact):
        return [
            prepared_contact["name"],
            prepared_contact["last_name"],
            prepared_contact["phone"],
            prepared_contact["email"],
            prepared_contact["company"],
        ]

    @abstractmethod
    def export(self):
        pass
