from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .forms import AllergyForm, MedicationForm
from .models import Allergy, Medication


@never_cache
@login_required
def medical_info(request):
    if request.user.role != "patient":
        messages.error(request, "Only patients can manage medical information.")
        return redirect("dashboard:home")

    allergy_form = AllergyForm(prefix="a")
    med_form = MedicationForm(prefix="m")

    if request.method == "POST":
        kind = request.POST.get("kind")
        if kind == "allergy":
            allergy_form = AllergyForm(request.POST, prefix="a")
            if allergy_form.is_valid():
                obj = allergy_form.save(commit=False)
                obj.patient = request.user
                obj.save()
                messages.success(request, "Allergy added.")
                return redirect("records:medical_info")
        elif kind == "medication":
            med_form = MedicationForm(request.POST, prefix="m")
            if med_form.is_valid():
                obj = med_form.save(commit=False)
                obj.patient = request.user
                obj.save()
                messages.success(request, "Medication added.")
                return redirect("records:medical_info")

    return render(request, "records/medical_info.html", {
        "allergies": Allergy.objects.filter(patient=request.user),
        "medications": Medication.objects.filter(patient=request.user),
        "allergy_form": allergy_form,
        "med_form": med_form,
    })


@login_required
@require_POST
def delete_allergy(request, pk):
    get_object_or_404(Allergy, pk=pk, patient=request.user).delete()
    messages.success(request, "Allergy removed.")
    return redirect("records:medical_info")


@login_required
@require_POST
def delete_medication(request, pk):
    get_object_or_404(Medication, pk=pk, patient=request.user).delete()
    messages.success(request, "Medication removed.")
    return redirect("records:medical_info")