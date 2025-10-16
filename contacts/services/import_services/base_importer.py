from abc import ABC, abstractmethod

from integration_utils.bitrix24.exceptions import BitrixApiError
from integration_utils.bitrix24.functions.call_list_method import call_list_method
from utils import binary_search_comp


class BaseImporter(ABC):
    def __init__(self, but, file, *args, **kwargs):
        self.file = file
        self.but = but
        self.companies_with_ids = []
        self.update_existing = kwargs.get("update_existing", True)
        self.batch_size = kwargs.get("batch_size", 100)
        self.contact_lookup = {}

    def _find_existing_contact(self, contact_data):
        email = (
            contact_data.get("EMAIL")[0]["VALUE"] if contact_data.get("EMAIL") else None
        )
        phone = (
            contact_data.get("PHONE")[0]["VALUE"] if contact_data.get("PHONE") else None
        )
        contact_id = self.contact_lookup.get((email, phone))
        return {"ID": contact_id} if contact_id else None

    def _preload_companies_with_ids(self):
        try:
            self.companies_with_ids = call_list_method(
                self.but,
                "crm.company.list",
                fields={"select": ["ID", "TITLE"], "order": {"TITLE": "ASC"}},
            )
            if not self.companies_with_ids:
                raise BitrixApiError()
            self.companies_with_ids = self.companies_with_ids
        except BitrixApiError as e:
            print(f"Ошибка Битрикс24 при предзагрузке компаний {e}")
            raise
        except Exception as e:
            print(f"Ошибка при предзагрузке компаний {e}")
            raise

    # [{'ID': '1', 'TITLE': 'НИУ ВШЭ НН'}, {'ID': '3', 'TITLE': 'Без адреса'}, {'ID': '5', 'TITLE': 'Адвокат'}, {'ID': '7', 'TITLE': 'Офис'}]

    def _preload_contacts(self):
        try:
            contacts = call_list_method(
                self.but,
                "crm.contact.list",
                fields={
                    "select": ["PHONE", "EMAIL"],
                },
            )

            for c in contacts:
                if c.get("EMAIL") and c.get("PHONE"):
                    key = (c["EMAIL"][0]["VALUE"], c["PHONE"][0]["VALUE"])
                    self.contact_lookup[key] = c["ID"]
        except BitrixApiError as e:
            print(f"Ошибка Битрикс24 при предзагрузке контактов {e}")
            raise
        except Exception as e:
            print(f"Ошибка при предзагрузке контактов {e}")
            raise

    def _find_company_id(self, title) -> int | None:
        comp_index = binary_search_comp(self.companies_with_ids, title)
        if comp_index != -1:
            return self.companies_with_ids[comp_index]["ID"]
        return None

    def import_file(self):
        self._preload_contacts()
        self._preload_companies_with_ids()
        if self.file.multiple_chunks():
            num_errors = self._import_large_file()
        else:
            num_errors = self._import_small_file()
        return num_errors

    @abstractmethod
    def _import_small_file(self):
        pass

    @abstractmethod
    def _import_large_file(self):
        pass

    def _prepare_contact_data(
        self, row_data: list[dict]
    ):  # [{имя,фамилия,номер телефона,почта,компания}]
        prepared_data = []
        for row in row_data:
            cur_row = {
                "fields": {
                    "NAME": row["имя"],
                    "LAST_NAME": row["фамилия"],
                    "PHONE": [{"VALUE": row["номер телефона"], "VALUE_TYPE": "WORK"}],
                    "EMAIL": [{"VALUE": row["почта"], "VALUE_TYPE": "WORK"}],
                    "COMPANY_ID": self._find_company_id(row["компания"]),
                }
            }
            # {
            # 'fields': {'NAME': 'Иван', 'LAST_NAME': 'Петров',
            # 'PHONE': [{'VALUE': '+79161234567', 'VALUE_TYPE': 'WORK'}],
            # 'EMAIL': [{'VALUE': 'ivan.petrov@mail.ru', 'VALUE_TYPE': 'WORK'}], 'COMPANY_ID': '5'}
            # }
            prepared_data.append(cur_row)
        return prepared_data

    def _send_contact_batches(self, prepared_data: list[dict], update_existing):
        try:
            num_errors = 0
            methods = []
            for row in prepared_data:
                contact = self._find_existing_contact(row["fields"])
                if contact and update_existing:
                    row["id"] = contact["ID"]
                    methods.append(("crm.contact.update", row))
                elif contact and not update_existing:
                    print(f"Пропуск контакта {contact}")
                    continue
                else:
                    methods.append(("crm.contact.add", row))
            result = self.but.batch_api_call(methods)
            if not result.all_ok:
                for res in result.values():
                    if res["error"] is not None:
                        num_errors += 1
            return num_errors
        except BitrixApiError as e:
            print(f"Ошибка Битрикс24 при импортировании контактов {e}")
            raise
        except Exception as e:
            print(f"Ошибка при импортировании контактов {e}")
            raise
