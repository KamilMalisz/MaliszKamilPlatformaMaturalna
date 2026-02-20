from rest_framework import serializers
from .models import MotivationalQuote, SuccessStory, StudyTip, StudyTipLike, DailyMotivation, TodoItem, StudyPlanItem, UserChecklistItem

class MotivationalQuoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = MotivationalQuote
        fields = ['id', 'text', 'author', 'category', 'created_at']

class SuccessStorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SuccessStory
        fields = ['id', 'title', 'content', 'author_name', 'author_photo', 
                 'graduation_year', 'current_occupation', 'university', 
                 'subjects_studied', 'tips', 'is_featured', 'created_at']

class StudyTipSerializer(serializers.ModelSerializer):
    is_liked = serializers.SerializerMethodField()
    tags_list = serializers.SerializerMethodField()

    class Meta:
        model = StudyTip
        fields = ['id', 'title', 'content', 'difficulty_level', 'estimated_time', 
                 'tags', 'tags_list', 'likes_count', 'is_liked', 'created_at']

    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

    def get_tags_list(self, obj):
        return [tag.strip() for tag in obj.tags.split(',') if tag.strip()]

class DailyMotivationSerializer(serializers.ModelSerializer):
    quote = MotivationalQuoteSerializer(read_only=True)
    tip_of_the_day = StudyTipSerializer(read_only=True)
    featured_story = SuccessStorySerializer(read_only=True)

    class Meta:
        model = DailyMotivation
        fields = ['id', 'date', 'quote', 'tip_of_the_day', 'featured_story', 'created_at']


class TodoItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = TodoItem
        fields = ['id', 'text', 'completed', 'order', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class StudyPlanItemSerializer(serializers.ModelSerializer):
    day_name = serializers.SerializerMethodField()

    class Meta:
        model = StudyPlanItem
        fields = ['id', 'day_of_week', 'day_name', 'subject', 'order', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_day_name(self, obj):
        return obj.get_day_of_week_display()


class UserChecklistItemSerializer(serializers.ModelSerializer):
    text = serializers.SerializerMethodField()

    class Meta:
        model = UserChecklistItem
        fields = ['id', 'item_id', 'text', 'completed', 'completed_at', 'created_at', 'updated_at']
        read_only_fields = ['id', 'text', 'created_at', 'updated_at']

    def get_text(self, obj):
        return obj.text