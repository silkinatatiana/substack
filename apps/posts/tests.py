import io

from PIL import Image
from ckeditor.widgets import CKEditorWidget
from django import forms
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from apps.forms import MultipleImageField
from apps.private_messages.forms import MessageForm

from .forms import PostForm


class ContentFormTests(SimpleTestCase):
    def test_post_keeps_editor_and_image_controls(self):
        form = PostForm()
        self.assertIsInstance(form.fields['text'].widget, CKEditorWidget)
        for field in ('images', 'image_order', 'deleted_image_ids'):
            self.assertIn(field, form.fields)

    def test_message_creates_instance_with_trimmed_text(self):
        form = MessageForm(data={'text': '  Привет!  ', 'sender': '123'})
        self.assertTrue(form.is_valid(), form.errors)
        message = form.save(commit=False)
        self.assertEqual(message.text, 'Привет!')
        self.assertIsNone(message.sender_id)
        self.assertEqual(
            set(form.fields),
            {'text', 'images', 'image_order', 'deleted_image_ids'},
        )

    def test_message_rejects_empty_text(self):
        for text in ('', '   '):
            with self.subTest(text=text):
                form = MessageForm(data={'text': text})
                self.assertFalse(form.is_valid())
                self.assertEqual(
                    form.errors['text'],
                    ['Введите сообщение или прикрепите изображение'],
                )

    def test_message_accepts_image_without_text(self):
        content = io.BytesIO()
        Image.new('RGB', (1, 1)).save(content, format='PNG')
        image = SimpleUploadedFile(
            'message.png', content.getvalue(), content_type='image/png',
        )
        form = MessageForm(data={'text': ''}, files={'images': [image]})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save(commit=False).text, '')
        self.assertEqual(len(form.cleaned_data['images']), 1)
        self.assertNotIn('required', form.fields['text'].widget_attrs(form.fields['text'].widget))

    def test_message_image_count_limit(self):
        content = io.BytesIO()
        Image.new('RGB', (1, 1)).save(content, format='PNG')
        for count in (10, 11):
            with self.subTest(count=count):
                images = [
                    SimpleUploadedFile(f'{index}.png', content.getvalue(), content_type='image/png')
                    for index in range(count)
                ]
                form = MessageForm(data={'text': ''}, files={'images': images})
                self.assertEqual(form.is_valid(), count == 10)
                if count == 11:
                    self.assertIn('не более 10', form.errors['images'][0])
                    self.assertNotIn('text', form.errors)
                self.assertEqual(form.fields['images'].widget.attrs['data-max-files'], 10)

    def test_multiple_images_are_validated_and_readable(self):
        content = io.BytesIO()
        Image.new('RGB', (1, 1)).save(content, format='PNG')
        files = [
            SimpleUploadedFile(name, content.getvalue(), content_type='image/png')
            for name in ('one.png', 'two.png')
        ]
        cleaned = MultipleImageField(required=False).clean(files)
        self.assertEqual(len(cleaned), 2)
        for image in cleaned:
            self.assertEqual(image.read(), content.getvalue())

    def test_invalid_images_are_rejected(self):
        for name, content in (('fake.png', b'invalid'), ('image.gif', b'GIF89a')):
            with self.subTest(name=name):
                with self.assertRaises(forms.ValidationError):
                    MultipleImageField().clean(SimpleUploadedFile(name, content))

    def test_oversized_image_is_rejected(self):
        field = MultipleImageField()
        image = SimpleUploadedFile('large.png', b'x')
        image.size = field.max_image_size + 1
        with self.assertRaisesMessage(forms.ValidationError, '5MB'):
            field.clean(image)

    def test_optional_images_can_be_omitted(self):
        self.assertEqual(MultipleImageField(required=False).clean(None), [])
