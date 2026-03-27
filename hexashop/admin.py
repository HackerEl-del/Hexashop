from django.contrib import admin
from .models import *

admin.site.register(User)
admin.site.register(Category)
admin.site.register(SocialMedia)
admin.site.register(Service)
admin.site.register(ContactMessage)
admin.site.register(Basket)
admin.site.register(Like)
admin.site.register(Comment)

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

class ProductTypeInline(admin.TabularInline):
    model = ProductType
    extra = 1

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductImageInline, ProductTypeInline]
    list_display = ('title', 'category', 'created_at', 'total_orders')
    search_fields = ('title',)

class ExploreImageInline(admin.TabularInline):
    model = ExploreImage
    extra = 1

@admin.register(Explore)
class ExploreAdmin(admin.ModelAdmin):
    inlines = [ExploreImageInline]
    list_display = ('id', 'title')

class AboutItemInline(admin.TabularInline):
    model = AboutItem
    extra = 1

class AboutImageInline(admin.TabularInline):
    model = AboutImage
    extra = 1

@admin.register(About)
class AboutAdmin(admin.ModelAdmin):
    inlines = [AboutItemInline, AboutImageInline]
    list_display = ('id', 'title')

class TeamLinksINline(admin.TabularInline):
    model = TeamLinks
    extra = 1

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    inlines = [TeamLinksINline]
    list_display = ('id', 'full_name')
    search_fields = ('full_name',)