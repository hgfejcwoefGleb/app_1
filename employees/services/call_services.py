import random
from datetime import datetime, timedelta, timezone
from time import sleep

from integration_utils.bitrix24.exceptions import BitrixApiError


class CallService:
    def __init__(self, bitrix_user_token):
        self.bitrix_user_token = bitrix_user_token
        self.users_ids_phones = [
            {"ID": "1", "PERSONAL_MOBILE": "+7123456788"},
            {"ID": "13", "PERSONAL_MOBILE": "+7123456780"},
            {"ID": "15", "PERSONAL_MOBILE": "+7123456781"},
            {"ID": "17", "PERSONAL_MOBILE": "+7123456782"},
            {"ID": "19", "PERSONAL_MOBILE": "+7123456783"},
            {"ID": "21", "PERSONAL_MOBILE": "+7123456784"},
            {"ID": "23", "PERSONAL_MOBILE": "+7123456785"},
            {"ID": "25", "PERSONAL_MOBILE": "+7123456787"},
            {"ID": "27", "PERSONAL_MOBILE": "+7123456786"},
        ]

    def _make_outgoing_call(self):
        random_user = random.choice(self.users_ids_phones)
        USER_PHONE_INNER = random_user.get("PERSONAL_MOBILE")
        USER_ID = random_user.get("ID")
        params = {
            "USER_PHONE_INNER": USER_PHONE_INNER,
            "USER_ID": USER_ID,
            "TYPE": 1,
            "PHONE_NUMBER": f"+7123{random.randint(1000000, 9999999)}",
            "SHOW": 0,
        }
        result = self.bitrix_user_token.call_api_method(
            "telephony.externalcall.register", params
        )
        if not result.get("result"):
            raise Exception("Cannot register call")
        return result, USER_ID

    def _finish_outgoing_call(self, call_id, user_id):
        try:
            params = {
                "CALL_ID": call_id,
                "USER_ID": user_id,
                "DURATION": random.randint(60, 300),
            }
            result = self.bitrix_user_token.call_api_method(
                "telephony.externalcall.finish", params
            )
            return result
        except BitrixApiError as e:
            print(f"Ошибка БитриксАпи: {e}")
            return None
        except Exception as e:
            print(f"Ошибка в завершении звонков {e}")
            return None

    def registrate_calls(self, num_calls):
        try:
            for _ in range(num_calls):
                result, user_id = self._make_outgoing_call()
                if result and "result" in result and result["result"].get("CALL_ID"):
                    sleep(2)
                    self._finish_outgoing_call(result["result"]["CALL_ID"], user_id)
                else:
                    raise Exception("Cannot register call")
        except BitrixApiError as e:
            print(f"Ошибка БитриксАпи: {e}")
            return None
        except Exception as e:
            print(f"Ошибка в регистрации звонков {e}")
            return None

    def return_calls_history(self):
        try:
            now = datetime.now(timezone(timedelta(hours=3)))
            since = now - timedelta(hours=24)
            since = since.isoformat()
            calls_history = self.bitrix_user_token.call_api_method(
                "voximplant.statistic.get",
                {
                    "FILTER": {
                        "CALL_TYPE": 1,
                        ">CALL_DURATION": 60,
                        ">CALL_START_DATE": since,
                    },
                },
            ).get("result")
            if not calls_history:
                raise Exception("Cannot get call history")
            return calls_history
        except BitrixApiError as e:
            print(f"Ошибка БитриксАпи: {e}")
            return None
        except Exception as e:
            print(f"Ошибка при возвращени истории звонков {e}")
            return None
