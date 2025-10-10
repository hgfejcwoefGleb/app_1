from integration_utils.bitrix24.exceptions import BitrixApiError


class HierarchyService:
    def __init__(self, bitrix_user_token):
        self.bitrix_user_token = bitrix_user_token
        self._departments = []
        self._users = []
        self._managers_ids = {}

    def _get_departments(self):
        try:
            self._departments = self.bitrix_user_token.call_api_method(
                "department.get"
            ).get("result")
            if not self._departments:
                raise BitrixApiError("No departments found")
        except BitrixApiError as e:
            print(f"Ошибка БитриксАпи при получении департаментов: {e}")
            return None
        except Exception as e:
            print(f"Неизвестная ошибка при получении департаментов {e}")
            return None

    def _get_managers_ids(self):
        try:
            dep_ids = [d.get("ID") for d in self._departments]
            for dep_id in dep_ids:
                if not dep_id:
                    raise BitrixApiError("Cannot find department ID")
            self._managers_ids = self.bitrix_user_token.call_api_method(
                "im.department.managers.get", params={"ID": dep_ids}
            ).get("result")
            if not self._managers_ids:
                raise BitrixApiError("No managers found")
            self._managers_ids = {k: v[0] for k, v in self._managers_ids.items()}
        except BitrixApiError as e:
            print(f"Ошибка БитриксАпи при получении id менеджеров: {e}")
            return None
        except Exception as e:
            print(f"Неизвестная ошибка при получении id менеджеров {e}")
            return None

    def _get_all_active_users(self):
        try:
            self._users = self.bitrix_user_token.call_list_method(
                "user.get",
                {
                    "select": ["ID", "NAME", "LAST_NAME", "UF_DEPARTMENT"],
                    "filter": {"ACTIVE": True, "USER_TYPE": "employee"},
                },
            )
            if not self._users:
                raise BitrixApiError("No users found")
        except BitrixApiError as e:
            print(f"Ошибка БитриксАпи при получении всех активных пользователей: {e}")
            return None
        except Exception as e:
            print(f"Неизвестная ошибка при получении всех активных пользователей {e}")
            return None

    def _add_employees_for_departments(self):
        self._get_departments()
        self._get_all_active_users()
        for department in self._departments:
            department["EMPLOYEES"] = []
            for user in self._users:
                if int(department.get("ID")) in user.get("UF_DEPARTMENT"):
                    department["EMPLOYEES"].append(user)

    def _find_parent(self, id_):
        for department in self._departments:
            if department.get("ID") == id_:
                return department
            if not department.get("ID"):
                raise BitrixApiError("Cannot find department ID")
        return None

    def _get_managers_for_employee(self, department, user_id):
        department_parents_ids = [department["ID"]]
        while department.get("PARENT", ""):
            department = self._find_parent(department["PARENT"])
            if not department.get("ID"):
                raise BitrixApiError("Cannot find department ID")
            department_parents_ids.append(department.get("ID"))
        employees_manager_ids = [
            self._managers_ids[dep_id] for dep_id in department_parents_ids
        ]
        if user_id in employees_manager_ids:
            employees_manager_ids.remove(user_id)
        return employees_manager_ids

    def _get_user_by_id(self, user_id):
        for user in self._users:
            if int(user.get("ID")) == int(user_id):
                return user["NAME"] + " " + user["LAST_NAME"]
            if not user.get("ID"):
                raise BitrixApiError("Cannot find user ID")
        raise Exception("Неизвестный пользователь")

    def build_hierarchy(self):
        self._add_employees_for_departments()
        self._get_managers_ids()

        hierarchy_data = []

        for department in self._departments:
            empls = []
            for empl in department["EMPLOYEES"]:
                managers_for_this_department = self._get_managers_for_employee(
                    department, user_id=int(empl["ID"])
                )

                full_name = f"{empl['NAME']} {empl['LAST_NAME']}"
                empls.append({
                    full_name: managers_for_this_department,
                    "ID": empl["ID"]
                })

            if empls:
                hierarchy_data.append({department["NAME"]: empls})

        return hierarchy_data

        """hierarchy_data = [{'Битрикс': [{'Эдвард Снегов': [23], 'ID': '12'}, {'Олег Капибаров': []},
                                       {'Петр Петров': [1, 23]}]}, {'Бухгалтерия': [{'Борис Бритвинов': [23]}, {
            'Эльвира Силуанова': [15, 23]}, {'Стелла Аленова': [15, 23]}]}, {'ИТ': [{'Аноном Варбет': [23]}, {'Иван Иванов': [1, 23]}]}, {'3': [{'Ливси Докторов': [25, 1, 23]}, {'Петр Петров': [1, 23]}]}]
        """

    def make_flat_hierarchy(self, emplys_ids):
        employee_data = {}
        hierarchy_data = self.build_hierarchy()
        print("Hierarchy data:", hierarchy_data)

        for department_dict in hierarchy_data:
            department_name = list(department_dict.keys())[0]
            employees_list = department_dict[department_name]

            for employee_dict in employees_list:
                employee_name = list(employee_dict.keys())[0]
                employee_id = employee_dict["ID"]
                managers_ids = employee_dict[employee_name]
                managers = [self._get_user_by_id(id_) for id_ in managers_ids]

                print(f"Processing {employee_name} in {department_name}: managers = {managers}")

                if employee_name in employee_data:
                    employee_data[employee_name]["departments"].append(department_name)
                    employee_data[employee_name]["managers_by_department"][department_name] = managers

                    for manager in managers:
                        if manager not in employee_data[employee_name]["managers"]:
                            employee_data[employee_name]["managers"].append(manager)
                else:
                    employee_data[employee_name] = {
                        "departments": [department_name],
                        "managers": managers.copy(),  # копируем список
                        "managers_by_department": {
                            department_name: managers
                        },
                        "user_id": employee_id,
                        "num_calls": emplys_ids.get(employee_id, 0),
                    }

        return employee_data
