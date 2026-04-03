from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


class Like(models.Model):
    cat = models.ForeignKey(
        'cats.Cat', on_delete=models.CASCADE,
        related_name='likes', verbose_name='Кот')
    user = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='cat_likes', verbose_name='Пользователь')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['cat', 'user'],
                name='unique_like'
            )
        ]

    def __str__(self):
        return f'{self.user} ♥ {self.cat}'
