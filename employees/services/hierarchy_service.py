class HierarchyService:
    def __init__(self, bitrix_user_token):
        self.bitrix_user_token = bitrix_user_token
        self._departments = []

    def _get_departments(self):
        self._departments = self.bitrix_user_token.call_api_method("department.get")["result"]

    def _add_employees_for_departments(self):
        self._get_departments()
        for department in self._departments:
            department['EMPLOYEES'] = self.bitrix_user_token.call_api_method("im.department.employees.get", params={'ID': [department["ID"]]})['result'][department["ID"]]
        print(self._departments)

    def _get_managers_for_employee(self, department):
        department_parents_ids = [department['ID']]
        while department.get("PARENT", ""):
            department = self.bitrix_user_token.call_api_method("department.get", {"ID": department["PARENT"]})["result"][0]
            department_parents_ids.append(department["ID"])
        managers_ids = [self.bitrix_user_token.call_api_method("im.department.managers.get", params={'ID': [dep_id]})['result'] for dep_id in department_parents_ids]
        return managers_ids

    def build_hierarchy(self):
        self._add_employees_for_departments()
        #for department in self._departments:
        #    for empl in department['EMPLOYEES']:
        #        empl['managers'] = self._get_managers_for_employee(department)
        #hierarchy_data = []
        #for department in self._departments:
        #    empls = [{empl["name"]: empl["managers"] } for empl in department['EMPLOYEES']]
        #    hierarchy_data.append({department["NAME"]: empls})
        #return hierarchy_data


