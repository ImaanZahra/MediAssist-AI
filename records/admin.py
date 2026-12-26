from django.contrib import admin
from .models import HistoryEntry, AccessGrant
from .models import Allergy, Medication

admin.site.register(Allergy)
admin.site.register(Medication)

admin.site.register(HistoryEntry)
admin.site.register(AccessGrant)