from django.db import models

import uuid

class ProductPublicLinkManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(expires_at__gt=timezone.now())

class ProductPublicLink(models.Model):
    product_id = models.PositiveIntegerField("ID товара в Битрикс24")
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('public_product_page', kwargs={'token': self.token})

    def __str__(self):
        return f"Ссылка на товар {self.product_id} ({self.token})"

