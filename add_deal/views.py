import logging

from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse
from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth

from .forms import AddDealForm

logger = logging.getLogger(__name__)


@main_auth(on_cookies=True)
def create_deal(request):
    try:
        if request.method == "POST":
            add_deal_form = AddDealForm(request.POST)

            if add_deal_form.is_valid():
                deal_fields = {
                    "fields": {
                        "TITLE": add_deal_form.cleaned_data["title"],
                        "OPPORTUNITY": add_deal_form.cleaned_data["opportunity"],
                        "UF_CRM_COMPANY_COUNTRY": add_deal_form.cleaned_data[
                            "company_country"
                        ],
                    }
                }
                close_date = add_deal_form.cleaned_data.get("close_date")
                if close_date:
                    deal_fields["fields"]["CLOSEDATE"] = close_date.strftime(
                        "%Y-%m-%dT%H:%M:%S"
                    )
                but = request.bitrix_user_token
                if not but:
                    raise RuntimeError(
                        "Нет активного токена для создания поля в Битрикс24"
                    )
                result = but.call_api_method("crm.deal.add", deal_fields)
                if result and "result" in result:
                    deal_id = result["result"]
                    messages.success(request, f"Сделка успешно создана! ID: {deal_id}")
                    return redirect(reverse("create_deal") + "?success=true")
                else:
                    error_msg = result.get("error_description", "Неизвестная ошибка")
                    messages.error(request, f"Ошибка при создании сделки: {error_msg}")

        else:
            add_deal_form = AddDealForm()

        success_message = request.GET.get("success") == "true"

        return render(
            request,
            "create_deal.html",
            {"form": add_deal_form, "show_success_message": success_message},
        )
    except Exception as e:
        logger.error(e)
        return render(
            request, "error.html", {"error_message": f"Произошла ошибка: {str(e)}"}
        )
