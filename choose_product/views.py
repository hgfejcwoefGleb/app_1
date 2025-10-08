import logging
import os

from django.shortcuts import render, get_object_or_404
import qrcode
from io import BytesIO
import base64
from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth

from integration_utils.bitrix24.bitrix_token import BitrixToken
from .forms import ProductIdForm
from .models import ProductPublicLink
import requests
logger = logging.getLogger(__name__)

@main_auth(on_cookies=True)
def show_choose_product_page(request):
    """
        View для ввода ID товара и его валидации
        """
    qr_code = None
    error_message = None

    """try:"""
    if request.method == "POST":
        form = ProductIdForm(request.POST)
        if form.is_valid():
            but = request.bitrix_user_token
            if not but:
                raise RuntimeError("Нет активного админского токена для получения сделок")
            product_id = form.cleaned_data['product_id']
            result = but.call_api_method("crm.product.get", {'id': product_id})
            if result and "result" in result:
                public_link = ProductPublicLink.objects.create(product_id=product_id)
                public_url = request.build_absolute_uri(public_link.get_absolute_url())

                #генерируем qr_code
                qr = qrcode.QRCode(version=1, box_size=10, border=4)
                qr.add_data(public_url)
                qr.make(fit=True)
                img = qr.make_image(fill_color="black", back_color="white")

                # Конвертируем в base64 для встраивания в HTML
                buffer = BytesIO()
                img.save(buffer, format="PNG")
                qr_code = base64.b64encode(buffer.getvalue()).decode()
                return render(request, "choose_product.html", {
                    "form": form,
                    "public_url": public_url,
                    "qr_code": qr_code,
                })
            else:
                error_message = f"Товар с ID {product_id} не найден!"
        else:
            error_message = "Некорректный ID товара."
    else :
        form = ProductIdForm()
        return render(request, "choose_product.html", {"form": form})
    """except Exception as e:
        logger.error(e)
        return render(
            request, "error.html", {"error_message": f"Произошла ошибка: {str(e)}"}
        )
    """

def public_product_page(request, token):
    """Фунция для отображения страницы товара без авторизации"""
    link = get_object_or_404(ProductPublicLink, token=token)
    context = {}
    #try:
    WEBHOOK_TOKEN = "ol3vjntbi3dta89b"
    PORTAL_DOMAIN = "b24-iw7q6a.bitrix24.ru"

    #bt = BitrixToken(domain=PORTAL_DOMAIN, web_hook_auth=WEBHOOK_TOKEN)
    #bt.call_api_method("crm.product.get", {'id': link.product_id})
    #catalog.product.get
    #bt = BitrixToken(domain=PORTAL_DOMAIN, web_hook_auth=WEBHOOK_TOKEN)
    #bt.call_api_method("catalog.product.get", {'id': link.product_id})
    # Формируем URL вручную
    url = f"https://{PORTAL_DOMAIN}/rest/1/{WEBHOOK_TOKEN}/crm.product.get"
    # Выполняем запрос
    response = requests.post(url, json={'id': link.product_id}, timeout=10)
    if response.status_code == 200:
        product_result = response.json()

        if product_result and "result" in product_result:
            product_data = product_result["result"]
            print(product_data)
            context = {
                "name": product_data["NAME"],
                'product_description': product_data["DESCRIPTION"],
                'product_price': product_data.get('PRICE', 'Цена не указана'),
                'currency': product_data.get('CURRENCY_ID', 'RUB'),
                "product_image_url": None
            }
            url = f"https://{PORTAL_DOMAIN}/rest/1/{WEBHOOK_TOKEN}/catalog.productImage.list"
            image_data = requests.post(url, json={'productId': link.product_id,
                                                  'select': ["detailUrl"]}, timeout=10).json()['result']['productImages']
            if image_data:
                context['product_image_url'] = image_data[0]["detailUrl"]
                return render(request, "product_page.html", context)

    """except Exception as e:
        logger.error(e)
        return render(
            request, "error.html", {"error_message": f"Произошла ошибка: {str(e)}"}
        )
    """

