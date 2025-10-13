import os

from dotenv import load_dotenv
from geopy.exc import ConfigurationError, GeocoderRateLimited
from geopy.geocoders import Yandex

from integration_utils.bitrix24.exceptions import BitrixApiError

load_dotenv()


def get_address_str(company):
    address = company.get("ADDRESS", "")
    country = address.get("COUNTRY", "")
    province = address.get("PROVINCE", "")
    city = address.get("CITY", "")
    address_1 = address.get("ADDRESS_1", "")
    address_2 = address.get("ADDRESS_2", "")
    return f"{country}, {province}, {city}, {address_1}, {address_2}"


class CompanyService:
    def __init__(self, but):
        self.but = but
        self.companies = []
        self.companies_with_add = {}
        self.all_addresses = []

    @property
    def companies_with_address(self):
        return self.companies_with_add

    def _find_address_by_id(self, id_):
        for addr in self.all_addresses:
            if not addr.get("ANCHOR_ID"):
                raise BitrixApiError("Anchor id not found")
            if addr["ANCHOR_ID"] == id_:
                return addr
        return None

    def get_companies_with_add(self):
        try:
            self.companies = self.but.call_list_method(
                "crm.company.list",
                {
                    "select": [
                        "ID",
                        "TITLE",
                    ]
                },
            )
            self.all_addresses = self.but.call_list_method(
                "crm.address.list",
                {
                    "select": [
                        "ADDRESS_1",
                        "ADDRESS_2",
                        "CITY",
                        "REGION",
                        "PROVINCE",
                        "COUNTRY",
                        "ANCHOR_ID",
                    ],
                    "filter": {"ANCHOR_TYPE_ID": "4"},
                },
            )

            for company in self.companies:
                if not company.get("ADDRESS"):
                    address = self._find_address_by_id(company["ID"])
                    if address:
                        company["ADDRESS"] = address
                        self.companies_with_add[company["TITLE"]] = company
        except BitrixApiError as e:
            print(f"Ошибка БитриксАпи при получение компаний {e}")
        except Exception as e:
            print(f"Неизвестная ошибка при колучении компаний {e}")

    def get_coordinates(self):
        try:
            self.get_companies_with_add()
            yandex_geo = Yandex(os.getenv("YANDEX_API_KEY"))
            for company in self.companies_with_add.values():
                cur_address = get_address_str(company)
                cur_location = yandex_geo.geocode(cur_address)
                company["coords"] = [cur_location.latitude, cur_location.longitude]
        except ConfigurationError as e:
            print(f"Неправильные данные для геокодера Yandex {e}")
        except GeocoderRateLimited as e:
            print(f"Служба геокодер ограничила частоту запросов {e}")
        except Exception as e:
            print(f"Ошибка при использовании геокодера {e}")
