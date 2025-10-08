from datetime import timedelta

from django.db import models
from django.utils import timezone

PRODUCT_LINKS_TTL = 30

import uuid


class ProductPublicLinkManager(models.Manager):

    def delete_expired(self):
        self.get_queryset().filter(expires_at__lt=timezone.now()).delete()


class ProductPublicLink(models.Model):
    product_id = models.PositiveIntegerField("ID товара в Битрикс24")
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(
        default=lambda: timezone.now() + timedelta(minutes=PRODUCT_LINKS_TTL)
    )

    objects = ProductPublicLinkManager()

    def is_expired(self):
        return timezone.now() > self.expires_at

    def get_absolute_url(self):
        from django.urls import reverse

        return reverse("public_product_page", kwargs={"token": self.token})

    def __str__(self):
        return f"Ссылка на товар {self.product_id} ({self.token})"
