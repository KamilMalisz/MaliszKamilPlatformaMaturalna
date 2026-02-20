from django.urls import path
from . import views

urlpatterns = [
    # Student quiz views
    path('course/<int:course_id>/', views.course_quizzes, name='course-quizzes'),
    path('<int:quiz_id>/', views.quiz_detail, name='quiz-detail'),
    path('<int:quiz_id>/start/', views.start_quiz, name='start-quiz'),
    path('<int:quiz_id>/attempts/', views.quiz_attempts, name='quiz-attempts'),
    path('attempt/<int:attempt_id>/', views.attempt_detail, name='attempt-detail'),
    path('attempt/<int:attempt_id>/submit/', views.submit_quiz, name='submit-quiz'),
    
    # Instructor quiz management views
    path('course/<int:course_id>/create/', views.create_quiz, name='create-quiz'),
    path('<int:quiz_id>/update/', views.update_quiz, name='update-quiz'),
    path('<int:quiz_id>/delete/', views.delete_quiz, name='delete-quiz'),
    path('<int:quiz_id>/add-question/', views.add_question, name='add-question'),
    path('question/<int:question_id>/update/', views.update_question, name='update-question'),
    path('question/<int:question_id>/delete/', views.delete_question, name='delete-question'),
]