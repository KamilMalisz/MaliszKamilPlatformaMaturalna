from rest_framework import serializers
from .models import TutoringAnnouncement, TutoringRequest, TutoringReview
from accounts.serializers import UserSerializer
from courses.serializers import SubjectSerializer

class TutoringAnnouncementSerializer(serializers.ModelSerializer):
    tutor = UserSerializer(read_only=True)
    subject = SubjectSerializer(read_only=True)
    subject_id = serializers.IntegerField(write_only=True)
    average_rating = serializers.SerializerMethodField()
    total_reviews = serializers.SerializerMethodField()

    class Meta:
        model = TutoringAnnouncement
        fields = ['id', 'title', 'description', 'subject', 'subject_id', 'tutor',
                 'hourly_rate', 'availability', 'experience_level', 'location',
                 'contact_phone', 'contact_email', 'is_active', 'created_at',
                 'updated_at', 'average_rating', 'total_reviews']

    def get_average_rating(self, obj):
        reviews = obj.reviews.all()
        if reviews:
            return sum(review.rating for review in reviews) / len(reviews)
        return 0

    def get_total_reviews(self, obj):
        return obj.reviews.count()

class TutoringRequestSerializer(serializers.ModelSerializer):
    student = UserSerializer(read_only=True)
    announcement = TutoringAnnouncementSerializer(read_only=True)

    class Meta:
        model = TutoringRequest
        fields = '__all__'

class TutoringReviewSerializer(serializers.ModelSerializer):
    student = UserSerializer(read_only=True)

    class Meta:
        model = TutoringReview
        fields = '__all__'