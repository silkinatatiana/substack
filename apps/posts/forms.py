from ckeditor.widgets import CKEditorWidget
from django import forms

from apps.forms import BaseContentForm

from .models import Post


class PostForm(BaseContentForm):
    class Meta(BaseContentForm.Meta):
        model = Post
        fields = ['title', 'text', 'category', 'visibility']
        widgets = {
            'title': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'Заголовок'}
            ),
            'text': CKEditorWidget(config_name='awesome_ckeditor'),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'visibility': forms.Select(attrs={'class': 'form-control'}),
        }
