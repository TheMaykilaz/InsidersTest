from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg, Manager



User = get_user_model()

class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class LocationQuerySet(models.QuerySet):
    def with_ratings(self):
        return self.annotate(
            average_rating=Avg('ratings__value')
        )

class Location(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    address = models.CharField(max_length=225)
    categories= models.ManyToManyField(Category, related_name='locations')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null = True,  related_name='created_locations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def average_rating(self):
        return self.ratings.aggregate(Avg('rating'))['rating__avg'] or 0

    objects = LocationQuerySet.as_manager()



    def __str__(self):
        return self.name

class Rating(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null = True, related_name='ratings')
    location = models.ForeignKey(Location, on_delete=models.CASCADE,  related_name='ratings')
    value = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'location')

    def __str__(self):
        if self.user and self.location:
            return f" {self.user.username} оцінив  - {self.location.name} на {self.value}"
        return "Неповні дані"

class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='reviews')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.user and self.location:
            return f" Ревю {self.user.username} про {self.location.name}"
        return " Рейтинг: Неповні дані"

class ReviewVote(models.Model):
    VOTE_CHOICES = [
        (1, 'Like'),
        (-1, 'Dislike')
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='review_votes')
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='votes')
    value = models.IntegerField(choices=VOTE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'review')

    def __str__(self):
        if self.user:
            return f"{self.user.username} {'сподобався' if self.value == 1 else 'несподобався'} оцінено {self.review.user.username}"
        return  " Рейтинг: Неповні дані"

