from django.urls import path
from location.views import home, like_review, add_review, add_location, add_rating, dislike_review, edit_location, delete_location

urlpatterns = [
    path('', home, name='home'),
    path('add/', add_location, name='location_add'),
    path('<int:location_id>/rate/', add_rating, name='add_rating'),
    path('<int:location_id>/review/', add_review, name='add_review'),
    path('review/<int:review_id>/like/', like_review, name='like_review'),
    path('review/<int:review_id>/dislike/', dislike_review, name='dislike_review'),
    path('<int:pk>/edit/', edit_location, name='edit_location'),
    path('<int:pk>/delete/', delete_location, name='delete_location'),
]


