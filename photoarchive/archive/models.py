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
        super().save(*args, **kwargs)  # сначала сохраняем объект, чтобы файл появился на диске

        if not self.preview:
            preview_path = os.path.join(settings.MEDIA_ROOT, 'previews', f'{self.id}_preview.jpg')

            try:
                if self.file.name.lower().endswith(('.png', '.jpg', '.jpeg')):
                    # создаём превью для изображений
                    img = Image.open(self.file.path)
                    img.thumbnail((300, 300))
                    os.makedirs(os.path.dirname(preview_path), exist_ok=True)
                    img.save(preview_path)
                    self.preview = f'previews/{self.id}_preview.jpg'

                elif self.file.name.lower().endswith('.pdf'):
                    # создаём превью для PDF
                    POPPLER_PATH = r"D:\Poppler\poppler-25.12.0\Library\bin"
                    pages = convert_from_path(
                        self.file.path,
                        first_page=1,
                        last_page=1,
                        size=(300, 300),
                        poppler_path=POPPLER_PATH
                    )
                    if pages:
                        os.makedirs(os.path.dirname(preview_path), exist_ok=True)
                        pages[0].save(preview_path, 'JPEG')
                        self.preview = f'previews/{self.id}_preview.jpg'

            except Exception as e:
                # если генерация превью не удалась — просто игнорируем
                print(f"Preview generation failed: {e}")

            super().save(update_fields=['preview'])
