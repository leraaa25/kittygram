from django.contrib import admin

from .models import Like


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'cat', 'created_at')
    list_filter = ('created_at',)
