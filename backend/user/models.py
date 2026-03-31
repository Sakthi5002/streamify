from django.db import models
from django.contrib.auth.models import User, AbstractUser
from songs.models import Language, Genre

# Create your models here.

class User(AbstractUser):
    pass

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to='profile_pictures/', null=True, blank=True)
    language_pref = models.ManyToManyField(Language, blank=True)
    genre_pref = models.ManyToManyField(Genre, blank=True)

    def __str__(self):
        return self.user.username