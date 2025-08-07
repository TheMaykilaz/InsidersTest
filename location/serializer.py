from rest_framework import serializers
from .models import Location, Category, Review, ReviewVote
from users.serializer import UserSerializer
from django.db import models


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class LocationSerializer(serializers.ModelSerializer):
    categories = CategorySerializer(many=True, read_only=True)
    avarage_rating = serializers.SerializerMethodField()
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = Location
        fields = '__all__'

    def average_rating(self, obj):
        return obj.average_rating

class RatingSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Review
        fields = '__all__'
        read_only_fields = ('user', 'created_at', 'updated_at')


class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    vote_count = serializers.SerializerMethodField()
    user_vote = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = '__all__'
        read_only_fields = ('user', 'created_at', 'updated_at', 'vote_count', 'user_vote')

    def get_vote_count(self, obj):
        return obj.votes.aggregate(models.Sum('value'))['value__sum'] or 0

    def get_user_vote(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            vote = obj.votes.filter(user=request.user).first()
            if vote:
                return vote.value
            return None

class ReviewVoteSerializer(serializers.ModelSerializer):
    class Meta:

        model = ReviewVote
        fields = '__all__'
        read_only_fields = ('user', 'created_at')


