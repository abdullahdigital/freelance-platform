from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

class MyUserManager(BaseUserManager):
    def create_user(self, email, username, phone_number, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, username=username, phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, username, phone_number, password, **extra_fields)

class MyUser(AbstractBaseUser, PermissionsMixin):
    USER_TYPE_CHOICES = [
        ('freelancer', 'Freelancer'),
        ('employer', 'Employer'),
    ]
    
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True)
    phone_number = models.CharField(max_length=15)
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='freelancer')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    
    objects = MyUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'phone_number']



#category
from django.db import models
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='category_images/', blank=True, null=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    details = models.TextField(blank=True, null=True)

    def save(self, *args, **kwargs):
        # Check if the slug is empty or if the name has changed
        if not self.slug or Category.objects.filter(pk=self.pk).exists() and Category.objects.get(pk=self.pk).name != self.name:
            base_slug = slugify(self.name)
            slug = base_slug
            num = 1
            while Category.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{num}"
                num += 1
            self.slug = slug

        self.name = self.name.lower()  # Ensure the name is always lowercase
        super(Category, self).save(*args, **kwargs)

    def __str__(self):
        return self.name
    



# Freelancer Profile Model
class FreelancerProfile(models.Model):
    user = models.OneToOneField(MyUser, on_delete=models.CASCADE)
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True)
    skills = models.CharField(max_length=255, blank=True)
    experience = models.CharField(max_length=255, blank=True)
    hourly_rate = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    services = models.TextField(blank=True, help_text="List of services offered")
    portfolio_link = models.URLField(blank=True, help_text="Link to portfolio or personal website")
    languages = models.CharField(max_length=255, blank=True, help_text="Languages spoken")
    certifications = models.TextField(blank=True, help_text="Relevant certifications")
    categories = models.ManyToManyField(Category, blank=True)

    def __str__(self):
        return self.user.username

    

    

# contact.py
from django.db import models

class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"

#faq/about
from django.db import models

class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()

    def __str__(self):
        return self.question


#hire me
from django.db import models
from django.conf import settings

class HireRequest(models.Model):
    freelancer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='hire_requests')
    employer_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Hire request from {self.employer_name} for {self.freelancer.username}'

# complaint.py
from django.db import models

class Complaint(models.Model):
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)
    email = models.EmailField()
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Complaint from {self.name}"
#rating
class Rating(models.Model):
    freelancer = models.ForeignKey(FreelancerProfile, on_delete=models.CASCADE, related_name='ratings')
    employer = models.ForeignKey(MyUser, on_delete=models.CASCADE)
    stars = models.IntegerField(choices=[(i, i) for i in range(1, 6)])  # 1 to 5 stars
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('freelancer', 'employer')  # Ensure one rating per employer per freelancer


