from django.contrib.auth import get_user_model
from django.db.models import Count
from django.shortcuts import render

from cats.models import Cat
from likes.models import Like

User = get_user_model()


def index(request):
    top_cat = (Cat.objects.annotate(likes_count=Count('likes'))
               .order_by('-likes_count').first())
    context = {
        'cats_count': Cat.objects.count(),
        'users_count': User.objects.count(),
        'likes_count': Like.objects.count(),
        'top_cat': top_cat.name if top_cat and hasattr(top_cat, 'likes_count') and top_cat.likes_count > 0 else '—',
    }
    return render(request, 'index.html', context)
