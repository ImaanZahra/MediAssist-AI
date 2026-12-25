from django import forms
from PIL import Image
from .models import Case
from .validators import check_xray_quality

MAX_MB = 10
MAX_FILES = 5


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    widget = MultipleFileInput

    def clean(self, data, initial=None):
        single_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [single_clean(d, initial) for d in data]
        return [single_clean(data, initial)]


class CaseUploadForm(forms.Form):
    body_region = forms.ChoiceField(choices=Case.BodyRegion.choices)
    symptoms = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False)
    images = MultipleImageField(
        widget=MultipleFileInput(attrs={"accept": "image/png,image/jpeg"})
    )

    def clean_images(self):
        files = self.cleaned_data["images"]
        if len(files) > MAX_FILES:
            raise forms.ValidationError(f"You can upload at most {MAX_FILES} images per case.")

        errors = []
        for f in files:
            if f.size > MAX_MB * 1024 * 1024:
                errors.append(f"{f.name}: the file is larger than {MAX_MB} MB.")
                continue
            if Image.open(f).format not in ("JPEG", "PNG"):
                errors.append(f"{f.name}: please upload a JPG or PNG image.")
                continue
            f.seek(0)
            for problem in check_xray_quality(f):
                errors.append(f"{f.name}: {problem}")

        if errors:
            errors.append(
                "Please replace the images listed above with clearer, higher-quality X-rays and upload again."
            )
            raise forms.ValidationError(errors)
        return files