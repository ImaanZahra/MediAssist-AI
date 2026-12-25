from django import forms
from PIL import Image
from .models import Case
from .validators import check_xray_quality

MAX_MB = 10

class CaseUploadForm(forms.Form):
    body_region = forms.ChoiceField(choices=Case.BodyRegion.choices)
    symptoms = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False)
    image = forms.ImageField(widget=forms.ClearableFileInput(attrs={"accept": "image/png,image/jpeg"}))

    def clean_image(self):
        f = self.cleaned_data["image"]
        if f.size > MAX_MB * 1024 * 1024:
            raise forms.ValidationError(f"The file is larger than {MAX_MB} MB.")
        if Image.open(f).format not in ("JPEG", "PNG"):
            raise forms.ValidationError("Please upload a JPG or PNG image.")
        f.seek(0)

        problems = check_xray_quality(f)
        if problems:
            raise forms.ValidationError(
                problems + ["Please replace this image with a clearer, higher-quality X-ray and upload it again."]
            )
        return f