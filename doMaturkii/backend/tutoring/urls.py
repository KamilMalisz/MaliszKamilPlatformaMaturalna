from django.urls import path
from . import views

urlpatterns = [
    path('', views.TutoringAnnouncementListView.as_view(), name='tutoring-list'),
    path('create/', views.TutoringAnnouncementListView.as_view(), name='tutoring-create'),
    path('<int:pk>/', views.TutoringAnnouncementDetailView.as_view(), name='tutoring-detail'),
    path('<int:announcement_id>/request/', views.create_tutoring_request, name='create-tutoring-request'),
    path('<int:announcement_id>/review/', views.review_tutor, name='review-tutor'),
    path('my-requests/', views.my_tutoring_requests, name='my-tutoring-requests'),
    path('received-requests/', views.received_tutoring_requests, name='received-tutoring-requests'),
    path('my-created-announcements/', views.my_created_announcements, name='my-created-announcements'),
    path('request/<int:request_id>/respond/', views.respond_to_request, name='respond-to-request'),
]