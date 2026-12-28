from django import forms

from .mixins import ImageValidationMixin


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(ImageValidationMixin, forms.FileField):
    widget = MultipleFileInput

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [self.validate_image_upload(single_file_clean(file, initial)) for file in data]
        return [self.validate_image_upload(single_file_clean(data, initial))] if data else []


class BaseContentForm(forms.ModelForm):
    images = MultipleImageField(
        required=False,
        label='Изображения',
        widget=MultipleFileInput(
            attrs={
                'accept': 'image/jpeg,image/png,.jpg,.jpeg,.png',
                'class': 'file-upload-input',
                'multiple': True,
            }
        ),
    )
    image_order = forms.CharField(required=False, widget=forms.HiddenInput())
    deleted_image_ids = forms.CharField(required=False, widget=forms.HiddenInput())

    class Meta:
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'class': 'form-control'}),
        }
