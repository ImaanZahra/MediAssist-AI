from django import forms
from datetime import date
from .models import Allergy, Medication, HistoryEntry, MedicalDocument
import os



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

ALLOWED_DOC_EXT = {".pdf", ".jpg", ".jpeg", ".png"}
MAX_DOC_MB = 10


class DocumentUploadForm(_Styled, forms.ModelForm):
    class Meta:
        model = MedicalDocument
        fields = ["doc_type", "title", "file", "notes"]
        labels = {"doc_type": "Document type", "title": "Title", "file": "File (PDF, JPG or PNG)"}
        widgets = {"notes": forms.Textarea(attrs={"rows": 2})}

    def clean_file(self):
        f = self.cleaned_data["file"]
        ext = os.path.splitext(f.name)[1].lower()
        if ext not in ALLOWED_DOC_EXT:
            raise forms.ValidationError("Only PDF, JPG or PNG files are supported.")
        if f.size > MAX_DOC_MB * 1024 * 1024:
            raise forms.ValidationError(f"The file is larger than {MAX_DOC_MB} MB.")
        head = f.read(8)
        f.seek(0)
        ok = (
            (ext == ".pdf" and head.startswith(b"%PDF"))
            or (ext in (".jpg", ".jpeg") and head.startswith(b"\xff\xd8"))
            or (ext == ".png" and head.startswith(b"\x89PNG"))
        )
        if not ok:
            raise forms.ValidationError("The file content does not match its type.")
        return f