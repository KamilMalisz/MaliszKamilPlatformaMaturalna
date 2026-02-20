from django.urls import path
from . import views

urlpatterns = [
    path('quotes/', views.MotivationalQuoteListView.as_view(), name='quote-list'),
    path('quotes/random/', views.random_quote, name='random-quote'),
    path('stories/', views.SuccessStoryListView.as_view(), name='story-list'),
    path('stories/featured/', views.featured_stories, name='featured-stories'),
    path('stories/<int:pk>/', views.SuccessStoryDetailView.as_view(), name='story-detail'),
    path('tips/', views.StudyTipListView.as_view(), name='tip-list'),
    path('tips/popular/', views.popular_tips, name='popular-tips'),
    path('tips/<int:pk>/', views.StudyTipDetailView.as_view(), name='tip-detail'),
    path('tips/<int:tip_id>/like/', views.toggle_study_tip_like, name='toggle-tip-like'),
    path('daily/', views.daily_motivation, name='daily-motivation'),
    # TodoItem endpoints
    path('todos/', views.TodoItemListCreateView.as_view(), name='todo-list-create'),
    path('todos/<int:pk>/', views.TodoItemDetailView.as_view(), name='todo-detail'),
    path('todos/<int:pk>/toggle/', views.toggle_todo_completed, name='todo-toggle'),
    path('todos/clear-completed/', views.clear_completed_todos, name='todo-clear-completed'),
    # StudyPlanItem endpoints
    path('study-plan/', views.StudyPlanItemListCreateView.as_view(), name='study-plan-list-create'),
    path('study-plan/by-day/', views.study_plan_by_day, name='study-plan-by-day'),
    path('study-plan/<int:pk>/', views.StudyPlanItemDetailView.as_view(), name='study-plan-detail'),
    # Checklist endpoints
    path('checklist/', views.get_user_checklist, name='checklist-list'),
    path('checklist/<int:item_id>/toggle/', views.toggle_checklist_item, name='checklist-toggle'),
]