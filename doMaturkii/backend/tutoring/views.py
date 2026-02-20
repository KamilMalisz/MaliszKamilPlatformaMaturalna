from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404
from .models import TutoringAnnouncement, TutoringRequest, TutoringReview
from .serializers import TutoringAnnouncementSerializer, TutoringRequestSerializer, TutoringReviewSerializer
from .permissions import IsTutorOrAdminOrReadOnly

class TutoringAnnouncementListView(generics.ListCreateAPIView):
    serializer_class = TutoringAnnouncementSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        queryset = TutoringAnnouncement.objects.filter(is_active=True)
        subject = self.request.query_params.get('subject')
        availability = self.request.query_params.get('availability')
        location = self.request.query_params.get('location')
        max_rate = self.request.query_params.get('max_rate')
        
        if subject:
            queryset = queryset.filter(subject_id=subject)
        if availability:
            queryset = queryset.filter(availability=availability)
        if location:
            queryset = queryset.filter(location__icontains=location)
        if max_rate:
            queryset = queryset.filter(hourly_rate__lte=max_rate)
            
        return queryset

    def perform_create(self, serializer):
        # Tylko nauczyciele mogą tworzyć ogłoszenia
        if not (self.request.user.is_authenticated and 
                hasattr(self.request.user, 'user_type') and 
                self.request.user.user_type == 'teacher'):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Tylko nauczyciele mogą dodawać ogłoszenia korepetycji")
        serializer.save(tutor=self.request.user)

class TutoringAnnouncementDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = TutoringAnnouncement.objects.all()
    serializer_class = TutoringAnnouncementSerializer
    permission_classes = [IsTutorOrAdminOrReadOnly]

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_tutoring_request(request, announcement_id):
    announcement = get_object_or_404(TutoringAnnouncement, id=announcement_id)
    
    # Sprawdź czy student nie wysyła prośby do samego siebie
    if announcement.tutor == request.user:
        return Response({'error': 'Nie możesz wysłać prośby do samego siebie'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    # Sprawdź czy już nie ma aktywnej prośby
    existing_request = TutoringRequest.objects.filter(
        student=request.user, 
        announcement=announcement,
        status__in=['pending', 'accepted']
    ).first()
    
    if existing_request:
        return Response({'error': 'Masz już aktywną prośbę dla tego ogłoszenia'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    request_data = {
        'student': request.user.id,
        'announcement': announcement.id,
        'message': request.data.get('message'),
        'preferred_schedule': request.data.get('preferred_schedule')
    }
    
    tutoring_request = TutoringRequest.objects.create(
        student=request.user,
        announcement=announcement,
        message=request.data.get('message'),
        preferred_schedule=request.data.get('preferred_schedule')
    )
    
    serializer = TutoringRequestSerializer(tutoring_request)
    return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_tutoring_requests(request):
    requests = TutoringRequest.objects.filter(student=request.user)
    serializer = TutoringRequestSerializer(requests, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def received_tutoring_requests(request):
    requests = TutoringRequest.objects.filter(announcement__tutor=request.user)
    serializer = TutoringRequestSerializer(requests, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_created_announcements(request):
    """Get tutoring announcements created by the authenticated teacher"""
    if request.user.user_type != 'teacher':
        return Response({'error': 'Only teachers can access this endpoint'},
                       status=status.HTTP_403_FORBIDDEN)

    announcements = TutoringAnnouncement.objects.filter(tutor=request.user)
    serializer = TutoringAnnouncementSerializer(announcements, many=True)
    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def respond_to_request(request, request_id):
    tutoring_request = get_object_or_404(TutoringRequest, id=request_id, announcement__tutor=request.user)
    
    new_status = request.data.get('status')
    tutor_response = request.data.get('tutor_response', '')
    
    if new_status not in ['accepted', 'rejected']:
        return Response({'error': 'Status musi być "accepted" lub "rejected"'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    tutoring_request.status = new_status
    tutoring_request.tutor_response = tutor_response
    tutoring_request.save()
    
    serializer = TutoringRequestSerializer(tutoring_request)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def review_tutor(request, announcement_id):
    announcement = get_object_or_404(TutoringAnnouncement, id=announcement_id)
    
    rating = request.data.get('rating')
    review_text = request.data.get('review_text')
    
    if not rating or not (1 <= int(rating) <= 5):
        return Response({'error': 'Ocena musi być między 1 a 5'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    review, created = TutoringReview.objects.update_or_create(
        student=request.user,
        announcement=announcement,
        defaults={'rating': rating, 'review_text': review_text}
    )
    
    serializer = TutoringReviewSerializer(review)
    return Response(serializer.data)
