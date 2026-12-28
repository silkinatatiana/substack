from django import forms

from apps.forms import BaseContentForm

from .models import Message


class MessageForm(BaseContentForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['text'].required = False

    def clean(self):
        cleaned_data = super().clean()
        text = cleaned_data.get('text', '').strip()
        images = cleaned_data.get('images', [])

        if not text and not images:
            self.add_error(
                'text',
                'Введите сообщение или прикрепите изображение',
            )

        return cleaned_data

    class Meta(BaseContentForm.Meta):
        model = Message
        widgets = {
            **BaseContentForm.Meta.widgets,
            'text': forms.Textarea(attrs={
                'id': 'message-text',
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Напишите сообщение',
                'autofocus': True,
            }),
        }
