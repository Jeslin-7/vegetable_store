from django.contrib import admin
from .models import Category, Vegetable, Cart, Order

admin.site.register(Category)
admin.site.register(Vegetable)
admin.site.register(Cart)
admin.site.register(Order)