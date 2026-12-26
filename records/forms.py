from django import forms
from datetime import date
from .models import Allergy, Medication, HistoryEntry

INPUT = "w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-teal-500"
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
        INPUT = "w-full border border-slate-200 rounded-xl px-3 py-2"


class _Styled:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.widget.attrs.setdefault("class", INPUT)


class SurgeryForm(_Styled, forms.ModelForm):
    class Meta:
        model = HistoryEntry
        fields = ["title", "year", "notes"]
        labels = {"title": "Surgery / procedure", "year": "Year"}
        widgets = {"notes": forms.Textarea(attrs={"rows": 2})}

    def clean_year(self):
        y = self.cleaned_data.get("year")
        if y is not None and not (1900 <= y <= date.today().year):
            raise forms.ValidationError("Enter a valid year.")
        return y


class FamilyHistoryForm(_Styled, forms.ModelForm):
    class Meta:
        model = HistoryEntry
        fields = ["title", "relation", "notes"]
        labels = {"title": "Condition", "relation": "Family member (e.g. Mother)"}
        widgets = {"notes": forms.Textarea(attrs={"rows": 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["relation"].required = True