# cases/views.py
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache

from .forms import CaseUploadForm
from .models import Case, XRayImage


@never_cache
@login_required
def submit_case(request):
    if request.user.role != "patient":
        messages.error(request, "Only patients can upload X-rays.")
        return redirect("dashboard:home")

    form = CaseUploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            case = Case.objects.create(
                patient=request.user,
                body_region=form.cleaned_data["body_region"],
                symptoms=form.cleaned_data["symptoms"],
            )
            for f in form.cleaned_data["images"]:
                XRayImage.objects.create(case=case, image=f, original_name=f.name)
        messages.success(request, "Your X-ray images were uploaded.")
        return redirect("cases:detail", pk=case.pk)
    return render(request, "cases/submit.html", {"form": form})


@never_cache
@login_required
def case_detail(request, pk):
    case = get_object_or_404(Case, pk=pk, patient=request.user)
    return render(request, "cases/detail.html", {"case": case})


@login_required
def xray_file(request, pk):
    img = get_object_or_404(XRayImage.objects.select_related("case"), pk=pk)
    user = request.user
    if user != img.case.patient and user != img.case.assigned_doctor:
        raise Http404
    return FileResponse(img.image.open("rb"))