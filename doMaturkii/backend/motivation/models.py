from django.db import models
from accounts.models import User

class MotivationalQuote(models.Model):
    CATEGORY_CHOICES = (
        ('general', 'Ogólne'),
        ('study', 'Nauka'),
        ('exam', 'Egzaminy'),
        ('success', 'Sukces'),
        ('perseverance', 'Wytrwałość'),
    )
    
    text = models.TextField()
    author = models.CharField(max_length=100, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='general')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.text[:50]}... - {self.author}"

class SuccessStory(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    author_name = models.CharField(max_length=100)
    author_photo = models.ImageField(upload_to='success_stories/', blank=True, null=True)
    graduation_year = models.PositiveIntegerField()
    current_occupation = models.CharField(max_length=150)
    university = models.CharField(max_length=150, blank=True)
    subjects_studied = models.CharField(max_length=200, help_text="Przedmioty na maturze")
    tips = models.TextField(help_text="Rady dla innych maturzystów")
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.author_name}"

    class Meta:
        ordering = ['-created_at']

class StudyTip(models.Model):
    DIFFICULTY_CHOICES = (
        ('beginner', 'Początkujący'),
        ('intermediate', 'Średniozaawansowany'),
        ('advanced', 'Zaawansowany'),
    )
    
    title = models.CharField(max_length=200)
    content = models.TextField()
    difficulty_level = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='beginner')
    estimated_time = models.CharField(max_length=50, help_text="Szacowany czas implementacji")
    tags = models.CharField(max_length=200, help_text="Tagi rozdzielone przecinkami")
    likes_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']

class StudyTipLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    study_tip = models.ForeignKey(StudyTip, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'study_tip']

class DailyMotivation(models.Model):
    date = models.DateField(unique=True)
    quote = models.ForeignKey(MotivationalQuote, on_delete=models.CASCADE)
    tip_of_the_day = models.ForeignKey(StudyTip, on_delete=models.CASCADE, null=True, blank=True)
    featured_story = models.ForeignKey(SuccessStory, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Motywacja na {self.date}"

    class Meta:
        ordering = ['-date']


class TodoItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='todo_items')
    text = models.CharField(max_length=500)
    completed = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email}: {self.text[:50]}"

    class Meta:
        ordering = ['order', '-created_at']


class StudyPlanItem(models.Model):
    DAY_CHOICES = (
        (0, 'Poniedziałek'),
        (1, 'Wtorek'),
        (2, 'Środa'),
        (3, 'Czwartek'),
        (4, 'Piątek'),
        (5, 'Sobota'),
        (6, 'Niedziela'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='study_plan_items')
    day_of_week = models.IntegerField(choices=DAY_CHOICES)
    subject = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email}: {self.get_day_of_week_display()} - {self.subject}"

    class Meta:
        ordering = ['day_of_week', 'order', 'created_at']


class UserChecklistItem(models.Model):
    """Stores user's checklist progress for predefined checklist items"""
    CHECKLIST_ITEMS = {
        1: 'Przejrzyj wymagania egzaminacyjne CKE',
        2: 'Zrób plan nauki na najbliższy miesiąc',
        3: 'Rozwiąż przynajmniej jeden arkusz maturalny',
        4: 'Powtórz najważniejsze wzory i definicje',
        5: 'Przygotuj miejsce do nauki',
        6: 'Zbierz wszystkie potrzebne materiały',
    }

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='checklist_items')
    item_id = models.PositiveIntegerField()
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'item_id']
        ordering = ['item_id']

    def __str__(self):
        item_text = self.CHECKLIST_ITEMS.get(self.item_id, f'Item {self.item_id}')
        return f"{self.user.email}: {item_text} - {'✓' if self.completed else '✗'}"

    @property
    def text(self):
        return self.CHECKLIST_ITEMS.get(self.item_id, '')
