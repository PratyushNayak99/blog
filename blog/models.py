from django.db import models

# Create your models here.
class user (models.Model):
    name =  models.CharField(max_length=60)

from django.db import models
from accounts.models import CustomUser
from django.utils.text import slugify
from django.conf import settings



class BlogPost(models.Model):
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='posts')
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True,blank=True)
    body = models.TextField()
    cover_image = models.ImageField(upload_to='blog_images/', null=True, blank=True)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_blogs', blank=True)

    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            num = 1
            while self.__class__.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{num}"
                num += 1
            self.slug = slug
        super(BlogPost, self).save(*args, **kwargs)

    def total_likes(self):
        return self.likes.count()


    def __str__(self):
        return self.title

from django.db import models
from accounts.models import CustomUser  # Assuming you're using a custom user model

class Comment(models.Model):
    blog = models.ForeignKey('BlogPost', on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.author.username} on {self.blog.title}"
