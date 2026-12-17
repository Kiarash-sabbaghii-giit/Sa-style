from django.contrib import admin
from .models import Product, Cart, CartItem, Order, OrderItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "price", "category", "created_at")
    list_filter = ("category",)
    search_fields = ("name",)
    ordering = ("-created_at",)
    # چون managed=False هستیم، اضافه/حذف از ادمین رو محدود می‌کنیم
    def has_add_permission(self, request):
        return False  # اگر خواستی True کن

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "session_key", "total_items", "total_price", "updated_at")

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("id", "cart", "product", "quantity", "subtotal")

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "full_name", "phone", "total_price", "is_paid", "created_at")
    list_filter = ("is_paid", "created_at")
    search_fields = ("full_name", "phone", "user__username")
    inlines = [OrderItemInline]