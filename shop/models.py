from django.db import models
from django.conf import settings


class Product(models.Model):
    """به جدول Products موجود در SQL Server وصل می‌شود (managed=False)"""
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=500, db_column="Name")
    price = models.DecimalField(max_digits=18, decimal_places=0, db_column="Price", default=0)
    image_url = models.URLField(max_length=1000, db_column="ImageUrl")
    category = models.CharField(max_length=200, db_column="Category")
    created_at = models.DateTimeField(db_column="CreatedAt", auto_now_add=True)

    class Meta:
        managed = False
        db_table = "Products"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    @property
    def category_display(self):
        return CATEGORY_LABELS.get(self.category, self.category)


# برچسب فارسی دسته‌بندی‌ها (طبق عکس‌هایت)
CATEGORY_LABELS = {
    "kids-clothes": "لباس کودک",
    "kids-footwear": "کفش کودک",
    "men-accessories": "اکسسوری مردانه",
    "men-clothing": "لباس مردانه",
    "men-shoes": "کفش مردانه",
    "men-sportswear": "ورزشی مردانه",
    "unikids-accessories": "اکسسوری کودک",
    "women-accessories": "اکسسوری زنانه",
    "women-clothing": "لباس زنانه",
    "women-shoes": "کفش زنانه",
    "women-sportswear": "ورزشی زنانه",
}


class Cart(models.Model):
    """سبد خرید هر کاربر (یا مهمان با session_key)"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             null=True, blank=True, related_name="carts")
    session_key = models.CharField(max_length=64, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"Cart #{self.id} - {self.user or self.session_key}"

    @property
    def total_price(self):
        return sum(item.subtotal for item in self.items.all())

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("cart", "product")

    @property
    def subtotal(self):
        return self.product.price * self.quantity


class Order(models.Model):
    """سفارش نهایی‌شده"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    postal_code = models.CharField(max_length=10)
    total_price = models.DecimalField(max_digits=18, decimal_places=0, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.id} - {self.user}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    product_name = models.CharField(max_length=500)
    image_url = models.URLField(max_length=1000)
    price = models.DecimalField(max_digits=18, decimal_places=0)
    quantity = models.PositiveIntegerField()