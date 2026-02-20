from django.db import models
from accounts.models import User
from courses.models import Subject

class TutoringAnnouncement(models.Model):
    AVAILABILITY_CHOICES = (
        ('online', 'Online'),
        ('in_person', 'Stacjonarne'),
        ('both', 'Online i stacjonarne'),
    )
    
    EXPERIENCE_LEVELS = (
        ('student', 'Student'),
        ('graduate', 'Absolwent'),
        ('teacher', 'Nauczyciel'),
        ('professor', 'Profesor'),
    )
    
    tutor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tutoring_announcements')
    title = models.CharField(max_length=200)
    description = models.TextField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    hourly_rate = models.DecimalField(max_digits=6, decimal_places=2)
    availability = models.CharField(max_length=20, choices=AVAILABILITY_CHOICES)
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_LEVELS)
    location = models.CharField(max_length=100, blank=True, help_text="Dla korepetycji stacjonarnych")
    contact_phone = models.CharField(max_length=15, blank=True)
    contact_email = models.EmailField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.tutor.first_name} {self.tutor.last_name}"

    class Meta:
        ordering = ['-created_at']

class TutoringRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Oczekujące'),
        ('accepted', 'Zaakceptowane'),
        ('rejected', 'Odrzucone'),
        ('completed', 'Zakończone'),
    )
    
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tutoring_requests')
    announcement = models.ForeignKey(TutoringAnnouncement, on_delete=models.CASCADE, related_name='requests')
    message = models.TextField(help_text="Wiadomość do korepetytora")
    preferred_schedule = models.TextField(help_text="Preferowany harmonogram")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    tutor_response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student.username} -> {self.announcement.title}"

class TutoringReview(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tutoring_reviews')
    announcement = models.ForeignKey(TutoringAnnouncement, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveIntegerField(choices=[(i, i) for i in range(1, 6)])
    review_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['student', 'announcement']

    def __str__(self):
        return f"{self.announcement.title} - {self.rating} stars"
