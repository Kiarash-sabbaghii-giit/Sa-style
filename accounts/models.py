from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """کاربر با فیلدهای اضافی (نام‌خانوادگی، کد ملی، آدرس و ...)"""
    national_code = models.CharField("کد ملی", max_length=10, blank=True, null=True, unique=True)
    phone = models.CharField("شماره تماس", max_length=15, blank=True, null=True, unique=True)
    address = models.TextField("آدرس", blank=True, null=True)
    postal_code = models.CharField("کد پستی", max_length=10, blank=True, null=True)

    class Meta:
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"

    def __str__(self):
        return self.get_full_name() or self.username