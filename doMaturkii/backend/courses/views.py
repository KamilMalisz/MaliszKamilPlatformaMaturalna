from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404
from .models import Subject, Course, Enrollment, Favorite, CourseRating
from .serializers import (SubjectSerializer, CourseSerializer, CourseCreateSerializer, EnrollmentSerializer,
                         FavoriteSerializer, CourseRatingSerializer)
from .permissions import IsTeacherOrReadOnly, IsCourseTeacherOrReadOnly

class SubjectListView(generics.ListCreateAPIView):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [AllowAny]

class CourseListView(generics.ListCreateAPIView):
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]

    def get_permissions(self):
        """
        Allow anyone to view courses, but only teachers to create them
        """
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsTeacherOrReadOnly()]

    def get_serializer_class(self):
        """
        Use CourseCreateSerializer for creation, CourseSerializer for listing
        """
        if self.request.method == 'POST':
            return CourseCreateSerializer
        return CourseSerializer
    
    def post(self, request, *args, **kwargs):
        print("DEBUG: CourseListView.post() method called")
        print("DEBUG: Request method:", request.method)
        print("DEBUG: Request user:", request.user)
        print("DEBUG: Request data keys:", list(request.data.keys()) if request.data else "No data")
        print("DEBUG: Request FILES keys:", list(request.FILES.keys()) if request.FILES else "No files")
        return super().post(request, *args, **kwargs)
    
    def get_queryset(self):
        queryset = Course.objects.filter(is_active=True)
        print(f"DEBUG: Total courses in queryset: {queryset.count()}")
        for course in queryset:
            print(f"DEBUG: Course ID: {course.id}, Title: {course.title}, Active: {course.is_active}")

        subject = self.request.query_params.get('subject')
        difficulty = self.request.query_params.get('difficulty')
        search = self.request.query_params.get('search')

        if subject:
            queryset = queryset.filter(subject_id=subject)
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        if search:
            queryset = queryset.filter(title__icontains=search)

        print(f"DEBUG: Final queryset count: {queryset.count()}")
        return queryset

    def perform_create(self, serializer):
        print("DEBUG: Request data:", self.request.data)
        print("DEBUG: Request FILES:", self.request.FILES)
        try:
            # Parse quiz data if provided
            quiz_data = self.request.data.get('quiz')
            if quiz_data:
                import json
                try:
                    quiz_data = json.loads(quiz_data)
                    print("DEBUG: Parsed quiz data:", quiz_data)
                    # Add quiz data to validated_data
                    serializer.validated_data['quiz'] = quiz_data
                except json.JSONDecodeError as e:
                    print("DEBUG: Error parsing quiz JSON:", str(e))

            serializer.save(teacher=self.request.user)
        except Exception as e:
            print("DEBUG: Error in perform_create:", str(e))
            raise

class CourseDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsCourseTeacherOrReadOnly]

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def enroll_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user,
        course=course
    )
    
    if created:
        return Response({'message': 'Zapisano na kurs'}, status=status.HTTP_201_CREATED)
    else:
        return Response({'message': 'Już jesteś zapisany na ten kurs'}, status=status.HTTP_200_OK)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def unenroll_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    try:
        enrollment = Enrollment.objects.get(student=request.user, course=course)
        enrollment.delete()
        return Response({'message': 'Wypisano z kursu'}, status=status.HTTP_200_OK)
    except Enrollment.DoesNotExist:
        return Response({'error': 'Nie jesteś zapisany na ten kurs'}, 
                       status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_favorite(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    favorite, created = Favorite.objects.get_or_create(
        student=request.user,
        course=course
    )
    
    if not created:
        favorite.delete()
        return Response({'message': 'Usunięto z ulubionych', 'is_favorite': False})
    else:
        return Response({'message': 'Dodano do ulubionych', 'is_favorite': True})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_courses(request):
    enrollments = Enrollment.objects.filter(student=request.user)
    serializer = EnrollmentSerializer(enrollments, many=True, context={'request': request})
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_favorites(request):
    favorites = Favorite.objects.filter(student=request.user)
    serializer = FavoriteSerializer(favorites, many=True, context={'request': request})
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_created_courses(request):
    """Get courses created by the authenticated teacher"""
    if request.user.user_type != 'teacher':
        return Response({'error': 'Only teachers can access this endpoint'},
                       status=status.HTTP_403_FORBIDDEN)

    courses = Course.objects.filter(teacher=request.user)
    serializer = CourseSerializer(courses, many=True, context={'request': request})
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def rate_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    rating_value = request.data.get('rating')
    review_text = request.data.get('review', '')

    if not rating_value or not (1 <= int(rating_value) <= 5):
        return Response({'error': 'Ocena musi być między 1 a 5'},
                       status=status.HTTP_400_BAD_REQUEST)

    rating, created = CourseRating.objects.update_or_create(
        student=request.user,
        course=course,
        defaults={'rating': rating_value, 'review': review_text}
    )

    # Return updated course data with new average rating
    course_serializer = CourseSerializer(course, context={'request': request})
    return Response({
        'rating': CourseRatingSerializer(rating).data,
        'course': course_serializer.data,
        'message': 'Ocena została dodana!' if created else 'Ocena została zaktualizowana!'
    })
