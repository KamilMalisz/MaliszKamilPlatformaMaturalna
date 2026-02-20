from django.urls import path
from . import views

urlpatterns = [
    path('subjects/', views.SubjectListView.as_view(), name='subject-list'),
    path('', views.CourseListView.as_view(), name='course-list'),
    path('<int:pk>/', views.CourseDetailView.as_view(), name='course-detail'),
    path('<int:course_id>/enroll/', views.enroll_course, name='enroll-course'),
    path('<int:course_id>/unenroll/', views.unenroll_course, name='unenroll-course'),
    path('<int:course_id>/favorite/', views.toggle_favorite, name='toggle-favorite'),
    path('<int:course_id>/rate/', views.rate_course, name='rate-course'),
    path('my-courses/', views.my_courses, name='my-courses'),
    path('my-favorites/', views.my_favorites, name='my-favorites'),
    path('my-created-courses/', views.my_created_courses, name='my-created-courses'),
]