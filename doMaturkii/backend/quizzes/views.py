from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import Quiz, Question, Answer, QuizAttempt, StudentAnswer
from .serializers import (QuizSerializer, QuizAttemptSerializer, StudentAnswerSerializer,
                         QuizCreateSerializer, QuestionCreateSerializer, AnswerCreateSerializer,
                         QuestionSerializer)
from courses.models import Course

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def course_quizzes(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    quizzes = Quiz.objects.filter(course=course, is_active=True)
    serializer = QuizSerializer(quizzes, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def quiz_detail(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    serializer = QuizSerializer(quiz)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    
    # Sprawdź liczbę prób
    attempts_count = QuizAttempt.objects.filter(student=request.user, quiz=quiz).count()
    if attempts_count >= quiz.max_attempts:
        return Response({'error': 'Przekroczono maksymalną liczbę prób'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    # Utwórz nową próbę
    attempt = QuizAttempt.objects.create(
        student=request.user,
        quiz=quiz,
        attempt_number=attempts_count + 1
    )
    
    serializer = QuizAttemptSerializer(attempt)
    return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_quiz(request, attempt_id):
    attempt = get_object_or_404(QuizAttempt, id=attempt_id, student=request.user)
    
    if attempt.completed_at:
        return Response({'error': 'Quiz już został ukończony'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    answers_data = request.data.get('answers', [])
    total_points = 0
    earned_points = 0
    
    for answer_data in answers_data:
        question = get_object_or_404(Question, id=answer_data['question'])
        total_points += question.points

        student_answer = StudentAnswer.objects.create(
            attempt=attempt,
            question=question,
            selected_answer_id=answer_data.get('selected_answer')
        )

        # Obsługa wielokrotnych odpowiedzi
        selected_answers_ids = answer_data.get('selected_answers', [])
        if selected_answers_ids:
            student_answer.selected_answers.set(selected_answers_ids)

        # Sprawdź poprawność odpowiedzi
        if question.question_type in ['multiple_choice', 'true_false']:
            if student_answer.selected_answer and student_answer.selected_answer.is_correct:
                student_answer.is_correct = True
                student_answer.points_earned = question.points
                earned_points += question.points
        elif question.question_type == 'multiple_select':
            # Sprawdź wybrane odpowiedzi - częściowe punkty za poprawne odpowiedzi
            correct_answers = set(question.answers.filter(is_correct=True).values_list('id', flat=True))
            selected_answers = set(selected_answers_ids)
            all_answers = set(question.answers.values_list('id', flat=True))

            # Policz poprawne i niepoprawne odpowiedzi
            correct_selected = len(correct_answers.intersection(selected_answers))
            incorrect_selected = len(selected_answers - correct_answers)
            total_correct = len(correct_answers)

            # Oblicz punkty: +1 za każdą poprawną, -0.5 za każdą niepoprawną (min 0)
            if total_correct > 0:
                points_ratio = max(0, (correct_selected - 0.5 * incorrect_selected) / total_correct)
                student_answer.points_earned = int(question.points * points_ratio)
                student_answer.is_correct = points_ratio >= 0.6  # 60% to uznanie za poprawną
                earned_points += student_answer.points_earned
            else:
                student_answer.is_correct = False
                student_answer.points_earned = 0

        student_answer.save()
    
    # Oblicz wynik
    score = int((earned_points / total_points) * 100) if total_points > 0 else 0
    attempt.score = score
    attempt.passed = score >= attempt.quiz.passing_score
    attempt.completed_at = timezone.now()
    attempt.save()
    
    serializer = QuizAttemptSerializer(attempt)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def quiz_attempts(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    attempts = QuizAttempt.objects.filter(student=request.user, quiz=quiz)
    serializer = QuizAttemptSerializer(attempts, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def attempt_detail(request, attempt_id):
    attempt = get_object_or_404(QuizAttempt, id=attempt_id, student=request.user)
    serializer = QuizAttemptSerializer(attempt)
    return Response(serializer.data)

# Instructor quiz management views
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_quiz(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    
    # Check if user is the teacher of this course
    if course.teacher != request.user:
        return Response({'error': 'Tylko nauczyciel kursu może tworzyć quizy'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    serializer = QuizCreateSerializer(data=request.data)
    if serializer.is_valid():
        quiz = serializer.save(course=course)
        response_serializer = QuizSerializer(quiz)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    
    # Check if user is the teacher of this course
    if quiz.course.teacher != request.user:
        return Response({'error': 'Tylko nauczyciel kursu może edytować quizy'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    serializer = QuizCreateSerializer(quiz, data=request.data, partial=True)
    if serializer.is_valid():
        quiz = serializer.save()
        response_serializer = QuizSerializer(quiz)
        return Response(response_serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    
    # Check if user is the teacher of this course
    if quiz.course.teacher != request.user:
        return Response({'error': 'Tylko nauczyciel kursu może usuwać quizy'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    quiz.delete()
    return Response({'message': 'Quiz został usunięty'}, status=status.HTTP_204_NO_CONTENT)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_question(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    
    # Check if user is the teacher of this course
    if quiz.course.teacher != request.user:
        return Response({'error': 'Tylko nauczyciel kursu może dodawać pytania'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    serializer = QuestionCreateSerializer(data=request.data)
    if serializer.is_valid():
        question = serializer.save(quiz=quiz)
        response_serializer = QuestionSerializer(question)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_question(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    
    # Check if user is the teacher of this course
    if question.quiz.course.teacher != request.user:
        return Response({'error': 'Tylko nauczyciel kursu może edytować pytania'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    serializer = QuestionCreateSerializer(question, data=request.data, partial=True)
    if serializer.is_valid():
        question = serializer.save()
        response_serializer = QuestionSerializer(question)
        return Response(response_serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_question(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    
    # Check if user is the teacher of this course
    if question.quiz.course.teacher != request.user:
        return Response({'error': 'Tylko nauczyciel kursu może usuwać pytania'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    question.delete()
    return Response({'message': 'Pytanie zostało usunięte'}, status=status.HTTP_204_NO_CONTENT)
