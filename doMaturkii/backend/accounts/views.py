from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from .models import User, StudentProfile, TeacherProfile, TeacherRating
from .serializers import UserSerializer, StudentProfileSerializer, TeacherProfileSerializer, LoginSerializer, TeacherRatingSerializer

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data
        })
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile(request):
    user = request.user
    user_data = UserSerializer(user).data
    
    if user.user_type == 'student' and hasattr(user, 'student_profile'):
        profile_data = StudentProfileSerializer(user.student_profile).data
        user_data['profile'] = profile_data
    elif user.user_type == 'teacher' and hasattr(user, 'teacher_profile'):
        profile_data = TeacherProfileSerializer(user.teacher_profile).data
        user_data['profile'] = profile_data
    
    return Response(user_data)

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    user = request.user
    user_serializer = UserSerializer(user, data=request.data, partial=True)

    if user_serializer.is_valid():
        user_serializer.save()

        if user.user_type == 'student' and hasattr(user, 'student_profile'):
            profile_serializer = StudentProfileSerializer(
                user.student_profile, data=request.data.get('profile', {}), partial=True
            )
            if profile_serializer.is_valid():
                profile_serializer.save()
        elif user.user_type == 'teacher' and hasattr(user, 'teacher_profile'):
            profile_serializer = TeacherProfileSerializer(
                user.teacher_profile, data=request.data.get('profile', {}), partial=True
            )
            if profile_serializer.is_valid():
                profile_serializer.save()

        return Response(UserSerializer(user).data)

    return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def rate_teacher(request, teacher_id):
    teacher = get_object_or_404(User, id=teacher_id, user_type='teacher')

    if request.user.id == teacher.id:
        return Response({'error': 'Nie możesz ocenić samego siebie'},
                       status=status.HTTP_400_BAD_REQUEST)

    rating_value = request.data.get('rating')
    review_text = request.data.get('review', '')

    if not rating_value or not (1 <= int(rating_value) <= 5):
        return Response({'error': 'Ocena musi być między 1 a 5'},
                       status=status.HTTP_400_BAD_REQUEST)

    rating, created = TeacherRating.objects.update_or_create(
        student=request.user,
        teacher=teacher,
        defaults={'rating': rating_value, 'review': review_text}
    )

    serializer = TeacherRatingSerializer(rating)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def teacher_ratings(request, teacher_id):
    teacher = get_object_or_404(User, id=teacher_id, user_type='teacher')
    ratings = TeacherRating.objects.filter(teacher=teacher).order_by('-created_at')
    serializer = TeacherRatingSerializer(ratings, many=True)
    return Response(serializer.data)
