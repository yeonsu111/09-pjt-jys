from django.contrib import admin
from .models import News

@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "pub_date", "created_at")
    search_fields = ("title",)
