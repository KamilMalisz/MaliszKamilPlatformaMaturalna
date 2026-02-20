from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import F
from .models import MotivationalQuote, SuccessStory, StudyTip, StudyTipLike, DailyMotivation, TodoItem, StudyPlanItem, UserChecklistItem
from .serializers import (MotivationalQuoteSerializer, SuccessStorySerializer,
                         StudyTipSerializer, DailyMotivationSerializer, TodoItemSerializer, StudyPlanItemSerializer, UserChecklistItemSerializer)
import random

class MotivationalQuoteListView(generics.ListAPIView):
    serializer_class = MotivationalQuoteSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        queryset = MotivationalQuote.objects.filter(is_active=True)
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        return queryset

class SuccessStoryListView(generics.ListAPIView):
    serializer_class = SuccessStorySerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        queryset = SuccessStory.objects.filter(is_active=True)
        featured = self.request.query_params.get('featured')
        if featured == 'true':
            queryset = queryset.filter(is_featured=True)
        return queryset

class SuccessStoryDetailView(generics.RetrieveAPIView):
    queryset = SuccessStory.objects.filter(is_active=True)
    serializer_class = SuccessStorySerializer
    permission_classes = [AllowAny]

class StudyTipListView(generics.ListAPIView):
    serializer_class = StudyTipSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        queryset = StudyTip.objects.filter(is_active=True)
        difficulty = self.request.query_params.get('difficulty')
        tags = self.request.query_params.get('tags')
        
        if difficulty:
            queryset = queryset.filter(difficulty_level=difficulty)
        if tags:
            tag_list = [tag.strip() for tag in tags.split(',')]
            for tag in tag_list:
                queryset = queryset.filter(tags__icontains=tag)
                
        return queryset.order_by('-likes_count', '-created_at')

class StudyTipDetailView(generics.RetrieveAPIView):
    queryset = StudyTip.objects.filter(is_active=True)
    serializer_class = StudyTipSerializer
    permission_classes = [AllowAny]

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_study_tip_like(request, tip_id):
    study_tip = get_object_or_404(StudyTip, id=tip_id)
    like, created = StudyTipLike.objects.get_or_create(
        user=request.user,
        study_tip=study_tip
    )
    
    if not created:
        like.delete()
        StudyTip.objects.filter(id=tip_id).update(likes_count=F('likes_count') - 1)
        return Response({'message': 'Usunięto polubienie', 'is_liked': False})
    else:
        StudyTip.objects.filter(id=tip_id).update(likes_count=F('likes_count') + 1)
        return Response({'message': 'Dodano polubienie', 'is_liked': True})

@api_view(['GET'])
@permission_classes([AllowAny])
def random_quote(request):
    category = request.query_params.get('category')
    queryset = MotivationalQuote.objects.filter(is_active=True)
    
    if category:
        queryset = queryset.filter(category=category)
    
    quote = queryset.order_by('?').first()
    if quote:
        serializer = MotivationalQuoteSerializer(quote)
        return Response(serializer.data)
    else:
        return Response({'error': 'Brak cytatów w bazie danych'}, 
                       status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([AllowAny])
def daily_motivation(request):
    today = timezone.now().date()
    
    try:
        daily_motivation = DailyMotivation.objects.get(date=today)
        serializer = DailyMotivationSerializer(daily_motivation, context={'request': request})
        return Response(serializer.data)
    except DailyMotivation.DoesNotExist:
        # Utwórz motywację na dziś
        quote = MotivationalQuote.objects.filter(is_active=True).order_by('?').first()
        tip = StudyTip.objects.filter(is_active=True).order_by('?').first()
        story = SuccessStory.objects.filter(is_active=True, is_featured=True).order_by('?').first()
        
        if quote:
            daily_motivation = DailyMotivation.objects.create(
                date=today,
                quote=quote,
                tip_of_the_day=tip,
                featured_story=story
            )
            serializer = DailyMotivationSerializer(daily_motivation, context={'request': request})
            return Response(serializer.data)
        else:
            return Response({'error': 'Brak treści motywacyjnych w bazie danych'}, 
                           status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([AllowAny])
def featured_stories(request):
    stories = SuccessStory.objects.filter(is_active=True, is_featured=True)[:3]
    serializer = SuccessStorySerializer(stories, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def popular_tips(request):
    tips = StudyTip.objects.filter(is_active=True).order_by('-likes_count')[:5]
    serializer = StudyTipSerializer(tips, many=True, context={'request': request})
    return Response(serializer.data)


# TodoItem Views
class TodoItemListCreateView(generics.ListCreateAPIView):
    serializer_class = TodoItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return TodoItem.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        # Set order to be the last item
        last_item = TodoItem.objects.filter(user=self.request.user).order_by('-order').first()
        order = (last_item.order + 1) if last_item else 0
        serializer.save(user=self.request.user, order=order)


class TodoItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TodoItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return TodoItem.objects.filter(user=self.request.user)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def toggle_todo_completed(request, pk):
    todo = get_object_or_404(TodoItem, pk=pk, user=request.user)
    todo.completed = not todo.completed
    todo.save()
    serializer = TodoItemSerializer(todo)
    return Response(serializer.data)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def clear_completed_todos(request):
    deleted_count, _ = TodoItem.objects.filter(user=request.user, completed=True).delete()
    return Response({'message': f'Usunięto {deleted_count} ukończonych zadań'})


# StudyPlanItem Views
class StudyPlanItemListCreateView(generics.ListCreateAPIView):
    serializer_class = StudyPlanItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = StudyPlanItem.objects.filter(user=self.request.user)
        day = self.request.query_params.get('day')
        if day is not None:
            queryset = queryset.filter(day_of_week=day)
        return queryset

    def perform_create(self, serializer):
        day_of_week = serializer.validated_data.get('day_of_week')
        last_item = StudyPlanItem.objects.filter(
            user=self.request.user,
            day_of_week=day_of_week
        ).order_by('-order').first()
        order = (last_item.order + 1) if last_item else 0
        serializer.save(user=self.request.user, order=order)


class StudyPlanItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = StudyPlanItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return StudyPlanItem.objects.filter(user=self.request.user)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def study_plan_by_day(request):
    """Returns study plan items grouped by day of week"""
    items = StudyPlanItem.objects.filter(user=request.user)

    # Group by day
    days = {}
    day_names = ['Poniedziałek', 'Wtorek', 'Środa', 'Czwartek', 'Piątek', 'Sobota', 'Niedziela']

    for i in range(7):
        day_items = items.filter(day_of_week=i)
        serializer = StudyPlanItemSerializer(day_items, many=True)
        days[i] = {
            'day_name': day_names[i],
            'items': serializer.data,
            'hours': day_items.count()
        }

    return Response(days)


# UserChecklistItem Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_checklist(request):
    """Returns user's checklist with all items and their completion status"""
    # Get predefined checklist items
    checklist_items = UserChecklistItem.CHECKLIST_ITEMS

    # Get user's saved progress
    user_items = {item.item_id: item for item in UserChecklistItem.objects.filter(user=request.user)}

    result = []
    for item_id, text in checklist_items.items():
        if item_id in user_items:
            serializer = UserChecklistItemSerializer(user_items[item_id])
            result.append(serializer.data)
        else:
            # Item not yet in DB, return default uncompleted state
            result.append({
                'id': None,
                'item_id': item_id,
                'text': text,
                'completed': False,
                'completed_at': None,
                'created_at': None,
                'updated_at': None,
            })

    return Response(result)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_checklist_item(request, item_id):
    """Toggle completion status of a checklist item"""
    # Validate item_id
    if item_id not in UserChecklistItem.CHECKLIST_ITEMS:
        return Response({'error': 'Nieprawidłowy element checklisty'}, status=status.HTTP_400_BAD_REQUEST)

    # Get or create the checklist item for this user
    item, created = UserChecklistItem.objects.get_or_create(
        user=request.user,
        item_id=item_id,
        defaults={'completed': True, 'completed_at': timezone.now()}
    )

    if not created:
        # Toggle the completion status
        item.completed = not item.completed
        item.completed_at = timezone.now() if item.completed else None
        item.save()

    serializer = UserChecklistItemSerializer(item)
    return Response(serializer.data)
