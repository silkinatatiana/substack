from django import forms

from apps.forms import BaseContentForm

from .models import Message


class MessageForm(BaseContentForm):
    max_images = 10

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['text'].required = False
        self.fields['images'].widget.attrs['data-max-files'] = self.max_images

    def clean(self):
        cleaned_data = super().clean()
        text = cleaned_data.get('text', '').strip()
        images = cleaned_data.get('images', [])

        if len(images) > self.max_images:
            self.add_error(
                'images',
                f'Можно прикрепить не более {self.max_images} изображений к сообщению',
            )

        if not text and not images and 'images' not in self.errors:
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
