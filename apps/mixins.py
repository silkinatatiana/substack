import io

from PIL import Image
from django import forms
from django.core.files.uploadedfile import UploadedFile, SimpleUploadedFile


class ImageValidationMixin:
    allowed_image_extensions = {'jpg', 'jpeg', 'png'}
    allowed_image_formats = {'JPEG', 'PNG'}
    max_image_size = 5 * 1024 * 1024

    def validate_image_upload(self, image):
        if not image or not isinstance(image, UploadedFile):
            return image

        if image.size > self.max_image_size:
            raise forms.ValidationError('Размер файла не должен превышать 5MB')

        image.seek(0)
        content = image.read()

        ext = image.name.rsplit('.', 1)[-1].lower() if '.' in image.name else ''
        if ext not in self.allowed_image_extensions:
            raise forms.ValidationError(
                f'Допустимые форматы: {", ".join(sorted(self.allowed_image_extensions))}'
            )

        try:
            with Image.open(io.BytesIO(content)) as img:
                img.verify()
            with Image.open(io.BytesIO(content)) as img:
                if img.format not in self.allowed_image_formats:
                    raise forms.ValidationError('Допустимые форматы: jpg, jpeg, png')
        except forms.ValidationError:
            raise
        except Exception:
            raise forms.ValidationError('Файл не является допустимым изображением')

        return SimpleUploadedFile(
            image.name,
            content,
            content_type=getattr(image, 'content_type', 'application/octet-stream'),
        )
