import base64
import logging
import os
from io import BytesIO

import qrcode
import requests
from django.shortcuts import get_object_or_404, render

from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth
from integration_utils.bitrix24.exceptions import BitrixApiError
from utils import _log_error

from .forms import ProductIdForm
from .models import ProductPublicLink

logger = logging.getLogger(__name__)
from dotenv import load_dotenv

load_dotenv()


@main_auth(on_cookies=True)
def show_choose_product_page(request):
    """
    View для ввода ID товара и его валидации
    """
    ProductPublicLink.objects.delete_expired()
    form = ProductIdForm(request.POST)
    try:
        if request.method == "POST" and form.is_valid():
            but = request.bitrix_user_token
            if not but:
                return render(
                    request,
                    "error.html",
                    {
                        "form": form,
                        "error_message": "Нет активного токена для доступа к Битрикс24",
                    },
                )
            product_id = form.cleaned_data["product_id"]
            result = but.call_api_method("crm.product.get", {"id": product_id})
            if result and "result" in result:
                public_link = ProductPublicLink.objects.create(product_id=product_id)
                public_url = request.build_absolute_uri(public_link.get_absolute_url())

                # генерируем qr_code
                qr = qrcode.QRCode(version=1, box_size=10, border=4)
                qr.add_data(public_url)
                qr.make(fit=True)
                img = qr.make_image(fill_color="black", back_color="white")

                # Конвертируем в base64 для встраивания в HTML
                buffer = BytesIO()
                img.save(buffer, format="PNG")
                qr_code = base64.b64encode(buffer.getvalue()).decode()
                return render(
                    request,
                    "choose_product.html",
                    {
                        "form": form,
                        "public_url": public_url,
                        "qr_code": qr_code,
                    },
                )
            else:
                return render(
                    request,
                    "error.html",
                    {
                        "form": form,
                        "error_message": f"Товар с ID {product_id} не найден",
                    },
                )
        else:
            form = ProductIdForm()
            return render(request, "choose_product.html", {"form": form})
    except BitrixApiError as e:
        _log_error(request, "show_choose_product_page", e, logger)
    except Exception as e:
        _log_error(request, "show_choose_product_page", e, logger)
        return render(
            request, "error.html", {"error_message": f"Произошла ошибка: {str(e)}"}
        )


def public_product_page(request, token):
    """Функция для отображения страницы товара без авторизации"""
    link = get_object_or_404(ProductPublicLink, token=token)

    # catalog.product.get

    try:
        WEBHOOK_TOKEN = os.getenv("WEBHOOK_TOKEN")
        PORTAL_DOMAIN = os.getenv("PORTAL_DOMAIN")
        # bt = BitrixToken(domain=PORTAL_DOMAIN, web_hook_auth=WEBHOOK_TOKEN)
        # bt.call_api_method("crm.product.get", {'id': link.product_id})
        # bt = BitrixToken(domain=PORTAL_DOMAIN, web_hook_auth=WEBHOOK_TOKEN)
        # bt.call_api_method("catalog.product.get", {'id': link.product_id})
        if link.is_expired():
            return render(request, "error.html", {"error_message": "Ссылка устарела"})

        url = f"https://{PORTAL_DOMAIN}/rest/1/{WEBHOOK_TOKEN}/crm.product.get"
        response = requests.post(url, json={"id": link.product_id}, timeout=10)
        if response.status_code != 200:
            return render(
                request,
                "error.html",
                {
                    "error_message": f"Ошибка получения данных товара: {response.status_code}"
                },
            )

        product_result = response.json()

        if not product_result or "result" not in product_result:
            return render(
                request, "error.html", {"error_message": "Товар не найден в системе"}
            )

        product_data = product_result["result"]
        context = {
            "name": product_data["NAME"],
            "product_description": product_data["DESCRIPTION"],
            "product_price": product_data.get("PRICE", "Цена не указана"),
            "currency": product_data.get("CURRENCY_ID", "RUB"),
            "product_image_url": None,
        }

        url = (
            f"https://{PORTAL_DOMAIN}/rest/1/{WEBHOOK_TOKEN}/catalog.productImage.list"
        )
        try:
            image_response = requests.post(
                url,
                json={"productId": link.product_id, "select": ["detailUrl"]},
                timeout=10,
            )
            if image_response.status_code == 200:
                image_result = image_response.json()
                if image_result and "result" in image_result:
                    image_data = image_result["result"].get("productImages", [])
                    if image_data:
                        context["product_image_url"] = image_data[0]["detailUrl"]

            return render(request, "product_page.html", context)

        except Exception as image_error:
            _log_error(request, "public_product_page_image", image_error, logger)
            # Все равно возвращаем страницу товара, но без изображения
            return render(request, "product_page.html", context)

    except requests.exceptions.Timeout as e:
        _log_error(request, "public_product_page", e, logger)
        return render(
            request,
            "error.html",
            {"error_message": "Превышено время ожидания ответа от сервера"},
        )

    except requests.exceptions.ConnectionError as e:
        _log_error(request, "public_product_page", e, logger)
        return render(
            request, "error.html", {"error_message": "Ошибка подключения к серверу"}
        )

    except requests.exceptions.HTTPError as e:
        _log_error(request, "public_product_page", e, logger)
        return render(
            request, "error.html", {"error_message": f"HTTP ошибка: {str(e)}"}
        )

    except requests.exceptions.RequestException as e:
        _log_error(request, "public_product_page", e, logger)
        return render(
            request, "error.html", {"error_message": f"Ошибка запроса: {str(e)}"}
        )

    except Exception as e:
        _log_error(request, "public_product_page", e, logger)
        return render(
            request,
            "error.html",
            {"error_message": f"Произошла непредвиденная ошибка: {str(e)}"},
        )
