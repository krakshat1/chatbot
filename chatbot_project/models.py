from django.db import models


class Response(models.Model):
    text = models.TextField()

    class Meta:
        verbose_name_plural = "Responses"

    def __str__(self):
        return self.text
