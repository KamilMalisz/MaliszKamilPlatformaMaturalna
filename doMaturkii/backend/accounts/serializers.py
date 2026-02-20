from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, StudentProfile, TeacherProfile, TeacherRating

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    average_rating = serializers.SerializerMethodField()
    total_ratings = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name',
                 'user_type', 'phone', 'date_of_birth', 'avatar', 'password',
                 'average_rating', 'total_ratings']

    def get_average_rating(self, obj):
        if obj.user_type == 'teacher':
            ratings = obj.received_ratings.all()
            if ratings:
                return sum(rating.rating for rating in ratings) / len(ratings)
        return 0

    def get_total_ratings(self, obj):
        if obj.user_type == 'teacher':
            return obj.received_ratings.count()
        return 0

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()

        if user.user_type == 'student':
            StudentProfile.objects.create(user=user)
        elif user.user_type == 'teacher':
            TeacherProfile.objects.create(user=user)

        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        user = super().update(instance, validated_data)

        if password:
            user.set_password(password)
            user.save()

        return user

class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = '__all__'

class TeacherProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeacherProfile
        fields = '__all__'

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        if email and password:
            user = authenticate(request=self.context.get('request'),
                              username=email, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            
            data['user'] = user
            return data
        else:
            raise serializers.ValidationError('Must include email and password')

class TeacherRatingSerializer(serializers.ModelSerializer):
    student = UserSerializer(read_only=True)
    teacher = UserSerializer(read_only=True)

    class Meta:
        model = TeacherRating
        fields = ['id', 'student', 'teacher', 'rating', 'review', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']