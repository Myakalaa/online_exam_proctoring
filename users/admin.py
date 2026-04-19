from django.contrib import admin
from .models import FaceUser

@admin.register(FaceUser)
class FaceUserAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'rollno', 'gender', 'screenshots')
    search_fields = ('name', 'rollno', 'gender')
    list_filter = ('gender',)
