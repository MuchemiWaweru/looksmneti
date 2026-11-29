from django.contrib import admin

from django.contrib import admin
from .models import Category, Item, ItemImage, RegisteredMember


class ItemImageInline(admin.TabularInline):
    model = ItemImage
    extra = 3

@admin.register(RegisteredMember)
class RegisteredMemberAdmin(admin.ModelAdmin):
    list_display = ("registered_id", "display_name", "is_staff", "is_active")
    list_filter = ("is_staff", "is_active")
    search_fields = ("registered_id", "display_name")

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("category", "price", "size", "status", "quantity")
    list_filter = ("status", "category")
    search_fields = ("category__name", "size")
    inlines = [ItemImageInline]

