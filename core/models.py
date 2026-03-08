from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class CustomUser(AbstractUser):
    """
    Custom User Model with role-based authentication
    """
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('client', 'Client'),
        ('engineer', 'Engineer'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='client')
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.username} - {self.role}"
    
    def is_admin_user(self):
        return self.role == 'admin'
    
    def is_client_user(self):
        return self.role == 'client'
    
    def is_engineer_user(self):
        return self.role == 'engineer'


class ClientProfile(models.Model):
    """
    Additional profile information for clients
    """
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='client_profile')
    company_name = models.CharField(max_length=200, blank=True)
    company_registration = models.CharField(max_length=50, blank=True)
    gst_number = models.CharField(max_length=20, blank=True)
    preferred_contact_method = models.CharField(
        max_length=20,
        choices=[('email', 'Email'), ('phone', 'Phone'), ('both', 'Both')],
        default='email'
    )
    
    def __str__(self):
        return f"Profile for {self.user.username}"


class Project(models.Model):
    """
    Project model for construction projects
    """
    STATUS_CHOICES = (
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('on_hold', 'On Hold'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    
    name = models.CharField(max_length=200)
    description = models.TextField()
    client = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='projects', limit_choices_to={'role': 'client'})
    assigned_engineer = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_projects', limit_choices_to={'role': 'engineer'})
    
    # Project details
    location = models.CharField(max_length=500)
    start_date = models.DateField()
    expected_end_date = models.DateField()
    actual_end_date = models.DateField(null=True, blank=True)
    
    # Progress tracking
    progress_percentage = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    
    # Budget
    estimated_budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    actual_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_updated_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='updated_projects')
    
    def __str__(self):
        return self.name
    
    @property
    def is_overdue(self):
        if self.actual_end_date:
            return False
        return timezone.now().date() > self.expected_end_date
    
    @property
    def days_remaining(self):
        if self.actual_end_date or self.status == 'completed':
            return 0
        delta = self.expected_end_date - timezone.now().date()
        return max(delta.days, 0)


class ProjectImage(models.Model):
    """
    Images for projects
    """
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='projects/')
    caption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_primary = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-is_primary', '-uploaded_at']
    
    def __str__(self):
        return f"Image for {self.project.name}"


class Quotation(models.Model):
    """
    Quotation requests from clients
    """
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('revised', 'Revised'),
    )
    
    client = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='quotations')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='quotations', null=True, blank=True)
    
    # Quotation details
    title = models.CharField(max_length=200)
    description = models.TextField()
    estimated_amount = models.DecimalField(max_digits=12, decimal_places=2)
    valid_until = models.DateField()
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_remarks = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Quotation #{self.id} - {self.client.username}"


class Inquiry(models.Model):
    """
    Contact form inquiries from public users
    """
    STATUS_CHOICES = (
        ('new', 'New'),
        ('read', 'Read'),
        ('replied', 'Replied'),
        ('closed', 'Closed'),
    )
    
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    
    # Status tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    assigned_to = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_inquiries', limit_choices_to={'role': 'admin'})
    admin_notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Inquiries"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Inquiry from {self.name} - {self.subject}"


class ProjectUpdate(models.Model):
    """
    Track project updates and send emails
    """
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='updates')
    updated_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    
    # Update details
    old_status = models.CharField(max_length=20, choices=Project.STATUS_CHOICES)
    new_status = models.CharField(max_length=20, choices=Project.STATUS_CHOICES)
    old_progress = models.IntegerField()
    new_progress = models.IntegerField()
    remarks = models.TextField()
    
    # Email tracking
    email_sent = models.BooleanField(default=False)
    email_sent_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Update for {self.project.name} at {self.created_at}"