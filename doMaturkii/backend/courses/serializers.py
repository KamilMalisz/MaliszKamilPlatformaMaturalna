from rest_framework import serializers
from .models import Subject, Course, Enrollment, Favorite, CourseRating
from accounts.serializers import UserSerializer
from quizzes.serializers import QuizCreateSerializer

class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = '__all__'

class CourseSerializer(serializers.ModelSerializer):
    teacher = UserSerializer(read_only=True)
    subject = SubjectSerializer(read_only=True)
    subject_id = serializers.IntegerField(write_only=True)
    average_rating = serializers.SerializerMethodField()
    total_students = serializers.SerializerMethodField()
    is_favorite = serializers.SerializerMethodField()
    is_enrolled = serializers.SerializerMethodField()

    def validate(self, data):
        print("DEBUG: CourseSerializer validate() called with data:", data)
        return super().validate(data)

    def create(self, validated_data):
        print("DEBUG: CourseSerializer create() called with validated_data:", validated_data.keys())

        # Extract quiz data if provided
        quiz_data = validated_data.pop('quiz', None)

        # Always ensure is_active is True for new courses
        validated_data['is_active'] = True

        print("DEBUG: Final validated_data after setting is_active:", validated_data.keys())

        try:
            # Create the course first
            course = super().create(validated_data)
            print(f"DEBUG: Created course. Course ID: {course.id}")

            # Create quiz if data provided
            if quiz_data:
                from quizzes.models import Quiz, Question, Answer

                print(f"DEBUG: Quiz data: {quiz_data}")

                # Set quiz title if not provided
                if not quiz_data.get('title'):
                    quiz_data['title'] = f"Quiz - {course.title}"

                questions_data = quiz_data.pop('questions', [])
                quiz = Quiz.objects.create(course=course, **quiz_data)

                print(f"DEBUG: Created quiz. Quiz ID: {quiz.id}")

                # Create questions and answers
                for question_data in questions_data:
                    answers_data = question_data.pop('answers', [])
                    question = Question.objects.create(quiz=quiz, **question_data)

                    for answer_data in answers_data:
                        Answer.objects.create(question=question, **answer_data)

                print(f"DEBUG: Created course with quiz. Course ID: {course.id}, Quiz ID: {quiz.id}")

            return course
        except Exception as e:
            print("DEBUG: Error in CourseSerializer create():", str(e))
            raise

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'subject', 'subject_id', 'teacher',
                 'difficulty', 'pdf_file', 'video_file', 'thumbnail', 'is_active',
                 'created_at', 'updated_at', 'average_rating', 'total_students',
                 'is_favorite', 'is_enrolled']
        read_only_fields = ['teacher', 'created_at', 'updated_at', 'average_rating',
                           'total_students', 'is_favorite', 'is_enrolled']

    def get_average_rating(self, obj):
        from django.db.models import Avg
        avg_rating = obj.ratings.aggregate(avg=Avg('rating'))['avg']
        return round(avg_rating, 1) if avg_rating else 0.0

    def get_total_students(self, obj):
        return obj.enrollments.count()

    def get_is_favorite(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.favorites.filter(student=request.user).exists()
        return False

    def get_is_enrolled(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.enrollments.filter(student=request.user).exists()
        return False

class CourseCreateSerializer(CourseSerializer):
    quiz = QuizCreateSerializer(write_only=True, required=False)

    class Meta(CourseSerializer.Meta):
        fields = CourseSerializer.Meta.fields + ['quiz']

class EnrollmentSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)
    student = UserSerializer(read_only=True)

    class Meta:
        model = Enrollment
        fields = '__all__'

class FavoriteSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)

    class Meta:
        model = Favorite
        fields = '__all__'

class CourseRatingSerializer(serializers.ModelSerializer):
    student = UserSerializer(read_only=True)

    class Meta:
        model = CourseRating
        fields = '__all__'