from django.db import models
from PIL import Image
import os
from pdf2image import convert_from_path
from django.conf import settings

class Document(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    date_original = models.DateField()
    file = models.FileField(upload_to='documents/')
    preview = models.ImageField(upload_to='previews/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # создаём превью только если ещё нет
        if not self.preview:
            filename = self.file.path
            preview_path = os.path.join(settings.MEDIA_ROOT, 'previews', f'{self.id}_preview.jpg')

            if self.file.name.lower().endswith(('.png', '.jpg', '.jpeg')):
                # изображение
                img = Image.open(filename)
                img.thumbnail((300, 300))
                os.makedirs(os.path.dirname(preview_path), exist_ok=True)
                img.save(preview_path)
                self.preview = f'previews/{self.id}_preview.jpg'
                super().save(update_fields=['preview'])

            elif self.file.name.lower().endswith('.pdf'):
                # pdf -> изображение
                pages = convert_from_path(filename, first_page=1, last_page=1, size=(300, 300))
                if pages:
                    os.makedirs(os.path.dirname(preview_path), exist_ok=True)
                    pages[0].save(preview_path, 'JPEG')
                    self.preview = f'previews/{self.id}_preview.jpg'
                    super().save(update_fields=['preview'])
