from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from rest_framework import generics, permissions, filters, status
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .forms import LocationForm
from .models import Location, Category, Rating, Review, ReviewVote
from .serializer import (
    LocationSerializer,
    CategorySerializer,
    RatingSerializer,
    ReviewSerializer,
    ReviewVoteSerializer,
)
from .utils import export_to_csv, export_to_json


class LocationListCreateAPIView(generics.ListCreateAPIView):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    filter_backends = (DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter)
    filterset_fields = {'categories': ['exact', 'in']}
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class LocationRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]


class CategoryListCreateAPIView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = (permissions.IsAuthenticated,)


class RatingCreateUpdateView(generics.CreateAPIView):
    queryset = Rating.objects.all()
    serializer_class = RatingSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def perform_create(self, serializer):
        location_id = self.kwargs.get('location_id')
        location = get_object_or_404(Location, id=location_id)
        rating, created = Rating.objects.update_or_create(
            user=self.request.user,
            location=location,
            defaults={'value': serializer.validated_data['value']},
        )
        return rating


class ReviewListCreateAPIView(generics.ListCreateAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)

    def get_queryset(self):
        location_id = self.kwargs.get('location_id')
        return Review.objects.filter(location_id=location_id)

    def perform_create(self, serializer):
        location_id = self.kwargs.get('location_id')
        location = get_object_or_404(Location, id=location_id)
        serializer.save(user=self.request.user, location=location)


class ReviewVoteView(generics.CreateAPIView):
    queryset = ReviewVote.objects.all()
    serializer_class = ReviewVoteSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def perform_create(self, serializer):
        review_id = self.kwargs.get('review_id')
        review = get_object_or_404(Review, id=review_id)
        vote, created = ReviewVote.objects.update_or_create(
            user=self.request.user,
            review=review,
            defaults={'value': serializer.validated_data['value']},
        )
        return vote


class LocationExportView(generics.GenericAPIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, format):
        locations = Location.objects.all()
        if format == 'csv':
            return export_to_csv(locations)
        elif format == 'json':
            return export_to_json(locations)
        return Response({'error': 'Invalid format'}, status=status.HTTP_400_BAD_REQUEST)


def home(request):
    locations = Location.objects.all().with_ratings().prefetch_related('categories', 'reviews')

    query = request.GET.get('q')
    category = request.GET.get('category')
    sort = request.GET.get('sort')

    if query:
        locations = locations.filter(Q(name__icontains=query) | Q(description__icontains=query))

    if category:
        locations = locations.filter(categories__name__iexact=category)

    if sort == 'rating':
        locations = locations.order_by('-average_rating')
    else:
        locations = locations.order_by('name')

    context = {
        'locations': locations,
        'categories': Category.objects.all(),
        'selected_category': category,
        'search_query': query,
        'sort_option': sort,
    }
    return render(request, 'location/home.html', context)



@login_required
def add_location(request):
    if request.method == 'POST':
        form = LocationForm(request.POST)
        if form.is_valid():
            location = form.save(commit=False)
            location.created_by = request.user
            location.save()
            form.save_m2m()
            return redirect('home')
    else:
        form = LocationForm()

    return render(request, 'location/add_location.html', {'form': form})


@login_required
def add_rating(request, location_id):
    location = get_object_or_404(Location, pk=location_id)
    if request.method == 'POST':
        try:
            value = int(request.POST.get('value', 0))
        except ValueError:
            value = 0
        if 1 <= value <= 5:
            Rating.objects.update_or_create(
                user=request.user,
                location=location,
                defaults={'value': value}
            )
    return redirect('home')


@login_required
def add_review(request, location_id):
    location = get_object_or_404(Location, pk=location_id)
    if request.method == 'POST':
        text = request.POST.get('text')
        if text:
            Review.objects.create(user=request.user, location=location, text=text)
    return redirect('home')


@login_required
def like_review(request, review_id):
    review = get_object_or_404(Review, pk=review_id)
    vote, created = ReviewVote.objects.get_or_create(user=request.user, review=review)
    vote.value = 1
    vote.save()
    return redirect('home')


@login_required
def dislike_review(request, review_id):
    review = get_object_or_404(Review, pk=review_id)
    vote, created = ReviewVote.objects.get_or_create(user=request.user, review=review)
    vote.value = -1
    vote.save()
    return redirect('home')

@login_required
def like_location(request, pk):
    review = get_object_or_404(Review, pk=pk)
    vote, created = ReviewVote.objects.get_or_create(user=request.user, review=review)
    vote.value = 1
    vote.save()
    return redirect('home')

@login_required
def comment_location(request, pk):
    if request.method == 'POST':
        location = get_object_or_404(Location, pk=pk)
        text = request.POST.get('text')
        if text:
            Review.objects.create(user=request.user, location=location, text=text)
    return redirect('home')

@login_required
def edit_location(request, pk):
    location = get_object_or_404(Location, pk=pk, created_by=request.user)
    if request.method == 'POST':
        form = LocationForm(request.POST, instance=location)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = LocationForm(instance=location)
    return render(request, 'location/edit_location.html', {'form': form, 'location': location})


@login_required
def delete_location(request, pk):
    location = get_object_or_404(Location, pk=pk, created_by=request.user)
    if request.method == 'POST':
        location.delete()
        return redirect('home')
    return render(request, 'location/delete_location.html', {'location': location})