from django.contrib import admin, messages
from .models import User, DoctorProfile

admin.site.register(User)

@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "specialization", "license_number", "is_approved", "created_at")
    list_filter = ("user__is_approved", "specialization")
    search_fields = ("user__email", "license_number")
    actions = ["approve_doctors", "revoke_approval"]

    @admin.display(boolean=True, description="Approved")
    def is_approved(self, obj):
        return obj.user.is_approved

    @admin.action(description="Approve selected doctors")
    def approve_doctors(self, request, queryset):
        count = 0
        for profile in queryset.select_related("user"):
            profile.user.is_approved = True
            profile.user.save(update_fields=["is_approved"])
            count += 1
        self.message_user(request, f"{count} doctor(s) approved.", messages.SUCCESS)

    @admin.action(description="Revoke approval for selected doctors")
    def revoke_approval(self, request, queryset):
        count = 0
        for profile in queryset.select_related("user"):
            profile.user.is_approved = False
            profile.user.save(update_fields=["is_approved"])
            count += 1
        self.message_user(request, f"{count} doctor(s) set to unapproved.", messages.WARNING)