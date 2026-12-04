from django import forms

from .models import Allergy, Medication

CSS = "w-full border rounded-lg p-2 text-sm"


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", CSS)


class AllergyForm(StyledModelForm):
    class Meta:
        model = Allergy
        fields = ("name", "reaction", "severity")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Penicillin"}),
            "reaction": forms.TextInput(attrs={"placeholder": "e.g. Skin rash"}),
        }


class MedicationForm(StyledModelForm):
    class Meta:
        model = Medication
        fields = ("name", "dosage", "frequency", "notes")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Metformin"}),
            "dosage": forms.TextInput(attrs={"placeholder": "e.g. 500 mg"}),
            "frequency": forms.TextInput(attrs={"placeholder": "e.g. Twice daily"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }