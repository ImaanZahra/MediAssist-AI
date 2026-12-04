from django.contrib import admin

from .models import Allergy, Medication

admin.site.register(Allergy)
admin.site.register(Medication)