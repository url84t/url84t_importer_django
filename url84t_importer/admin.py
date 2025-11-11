from django.contrib import admin
from .models import DataMap, FieldMap

class FieldMapInline(admin.TabularInline):
    model = FieldMap
    extra = 1

@admin.register(DataMap)
class DataMapAdmin(admin.ModelAdmin):
    inlines = [FieldMapInline]

admin.site.register(FieldMap)