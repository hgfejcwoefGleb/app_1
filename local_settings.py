DEBUG = True
ALLOWED_HOSTS = ["*"]

from integration_utils.bitrix24.local_settings_class import LocalSettingsClass

TINKOFF_API_KEY = "your-api-key"
ENDPOINT_TINKOFF = "your-secret-key"
API_KEY_TINKOFF = "your-api-key"
SECRET_KEY_TINKOFF = "your-secret-key"

OPEN_AI_API_KEY = "your-api-key"


APP_SETTINGS = LocalSettingsClass(
    portal_domain="b24-iw7q6a.bitrix24.ru",
    app_domain="127.0.0.1:8000",
    app_name="is-demo",
    salt="wefiewofioiI(IF(Eufrew8fju8ewfjhwkefjlewfjlJFKjewubhybfwybgybHBGYBGF",
    secret_key="wefewfkji4834gudrj.kjh237tgofhfjekewf.kjewkfjeiwfjeiwjfijewf",
    application_bitrix_client_id="local.68e3c47fce9a69.77121424",
    application_bitrix_client_secret="F1V8QZlHw3rsRZMf4aujzTlm4OZjYvT1VT5YPaqGv2PdXNMwPt",
    application_index_path="/",
)

DOMAIN = "http://127.0.0.1:8000/"


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql_psycopg2",
        "NAME": "is_demo",  # Or path to database file if using sqlite3.
        "USER": "postgres",  # Not used with sqlite3.
        "PASSWORD": "postgres",  # Not used with sqlite3.
        "HOST": "localhost",
    },
}
