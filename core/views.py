from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q, Sum, Avg
from django.utils import timezone
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView
from datetime import timedelta

from .models import (
    CustomUser, ClientProfile, Project, ProjectImage,
    Quotation, Inquiry, ProjectUpdate
)
from .forms import (
    CustomAuthenticationForm, UserProfileForm, ClientProfileForm,
    ProjectForm, ProjectUpdateForm, ProjectImageForm,
    QuotationForm, QuotationReviewForm, InquiryForm,
    CustomUserCreationForm
)
from .decorators import admin_required, client_required, engineer_required
from .permissions import user_can_access_project

import logging

logger = logging.getLogger(__name__)


# ==================== PUBLIC VIEWS ====================

def home(request):
    """Home page view"""
    projects = Project.objects.filter(status='completed')[:6]
    context = {
        'featured_projects': projects,
    }
    return render(request, 'core/index.html', context)


def about(request):
    """About page view"""
    return render(request, 'core/about.html')


def services(request):
    """Services page view"""
    return render(request, 'core/services.html')


def public_projects(request):
    """Public projects listing page"""
    projects = Project.objects.all().order_by('-created_at')
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        projects = projects.filter(status=status)
    
    paginator = Paginator(projects, 9)
    page = request.GET.get('page')
    projects = paginator.get_page(page)
    
    context = {
        'projects': projects,
        'status_choices': Project.STATUS_CHOICES,
        'current_status': status,
    }
    return render(request, 'core/projects.html', context)


def contact(request):
    """Contact page with inquiry form"""
    if request.method == 'POST':
        form = InquiryForm(request.POST)
        if form.is_valid():
            inquiry = form.save()
            messages.success(request, 'Thank you for contacting us! We will get back to you soon.')
            return redirect('contact')
    else:
        form = InquiryForm()
    
    return render(request, 'core/contact.html', {'form': form})


# ==================== AUTH VIEWS ====================

class CustomLoginView(LoginView):
    """Custom login view with role-based redirect"""
    template_name = 'core/login.html'
    authentication_form = CustomAuthenticationForm
    
    def get_success_url(self):
        user = self.request.user
        if user.role == 'admin' or user.is_superuser:
            return reverse_lazy('dashboard')
        elif user.role == 'client':
            return reverse_lazy('dashboard')
        elif user.role == 'engineer':
            return reverse_lazy('dashboard')
        return reverse_lazy('home')


def logout_view(request):
    """Logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


# ==================== DASHBOARD VIEWS ====================

@login_required
def dashboard(request):
    """Main dashboard view - role-based redirect"""
    user = request.user
    
    if user.role == 'admin' or user.is_superuser:
        return redirect('admin_dashboard')
    elif user.role == 'client':
        return redirect('client_dashboard')
    elif user.role == 'engineer':
        return redirect('engineer_dashboard')
    
    return redirect('home')


@login_required
@admin_required
def admin_dashboard(request):
    """Admin dashboard"""
    # Statistics
    total_clients = CustomUser.objects.filter(role='client').count()
    total_projects = Project.objects.count()
    active_projects = Project.objects.filter(status='in_progress').count()
    pending_quotations = Quotation.objects.filter(status='pending').count()
    new_inquiries = Inquiry.objects.filter(status='new').count()
    
    # Recent projects
    recent_projects = Project.objects.all().order_by('-created_at')[:5]
    
    # Recent quotations
    recent_quotations = Quotation.objects.all().order_by('-created_at')[:5]
    
    # Recent inquiries
    recent_inquiries = Inquiry.objects.all().order_by('-created_at')[:5]
    
    # Project status distribution
    project_status = Project.objects.values('status').annotate(count=Count('id'))
    
    context = {
        'total_clients': total_clients,
        'total_projects': total_projects,
        'active_projects': active_projects,
        'pending_quotations': pending_quotations,
        'new_inquiries': new_inquiries,
        'recent_projects': recent_projects,
        'recent_quotations': recent_quotations,
        'recent_inquiries': recent_inquiries,
        'project_status': project_status,
    }
    return render(request, 'core/dashboard/admin_dashboard.html', context)


@login_required
def client_dashboard(request):
    """Client dashboard"""
    if request.user.role != 'client':
        return redirect('dashboard')
    
    # Get client's projects
    projects = Project.objects.filter(client=request.user).order_by('-created_at')
    
    # Statistics
    total_projects = projects.count()
    active_projects = projects.filter(status='in_progress').count()
    completed_projects = projects.filter(status='completed').count()
    
    # Recent projects
    recent_projects = projects[:3]
    
    # Pending quotations
    pending_quotations = Quotation.objects.filter(
        client=request.user,
        status='pending'
    ).count()
    
    context = {
        'projects': projects,
        'total_projects': total_projects,
        'active_projects': active_projects,
        'completed_projects': completed_projects,
        'recent_projects': recent_projects,
        'pending_quotations': pending_quotations,
    }
    return render(request, 'core/dashboard/client_dashboard.html', context)


@login_required
def engineer_dashboard(request):
    """Engineer dashboard"""
    if request.user.role != 'engineer':
        return redirect('dashboard')
    
    # Get assigned projects
    projects = Project.objects.filter(assigned_engineer=request.user).order_by('-created_at')
    
    # Statistics
    total_projects = projects.count()
    in_progress = projects.filter(status='in_progress').count()
    completed = projects.filter(status='completed').count()
    
    # Recent updates
    recent_updates = ProjectUpdate.objects.filter(
        project__in=projects
    ).order_by('-created_at')[:5]
    
    context = {
        'projects': projects,
        'total_projects': total_projects,
        'in_progress': in_progress,
        'completed': completed,
        'recent_updates': recent_updates,
    }
    return render(request, 'core/dashboard/engineer_dashboard.html', context)


# ==================== PROFILE VIEWS ====================

@login_required
def profile(request):
    """User profile view and edit"""
    user = request.user
    
    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, request.FILES, instance=user)
        
        if user.role == 'client':
            client_profile, created = ClientProfile.objects.get_or_create(user=user)
            profile_form = ClientProfileForm(request.POST, instance=client_profile)
        else:
            profile_form = None
        
        if user_form.is_valid() and (profile_form is None or profile_form.is_valid()):
            user_form.save()
            if profile_form:
                profile_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        user_form = UserProfileForm(instance=user)
        
        if user.role == 'client':
            client_profile, created = ClientProfile.objects.get_or_create(user=user)
            profile_form = ClientProfileForm(instance=client_profile)
        else:
            profile_form = None
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'core/dashboard/profile.html', context)


# ==================== ADMIN VIEWS ====================

@login_required
@admin_required
def admin_clients(request):
    """Admin client management"""
    clients = CustomUser.objects.filter(role='client').order_by('-date_joined')
    
    # Search
    search = request.GET.get('search')
    if search:
        clients = clients.filter(
            Q(username__icontains=search) |
            Q(email__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search)
        )
    
    paginator = Paginator(clients, 10)
    page = request.GET.get('page')
    clients = paginator.get_page(page)
    
    context = {
        'clients': clients,
    }
    return render(request, 'core/dashboard/admin_clients.html', context)


@login_required
@admin_required
def admin_add_client(request):
    """Add new client"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'client'
            user.save()
            
            # Create client profile
            ClientProfile.objects.create(user=user)
            
            messages.success(request, f'Client {user.username} created successfully!')
            return redirect('admin_clients')
    else:
        form = CustomUserCreationForm()
    
    context = {
        'form': form,
        'title': 'Add New Client',
    }
    return render(request, 'core/dashboard/add_edit_client.html', context)


@login_required
@admin_required
def admin_edit_client(request, user_id):
    """Edit client"""
    user = get_object_or_404(CustomUser, id=user_id, role='client')
    profile, created = ClientProfile.objects.get_or_create(user=user)
    
    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, request.FILES, instance=user)
        profile_form = ClientProfileForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Client updated successfully!')
            return redirect('admin_clients')
    else:
        user_form = UserProfileForm(instance=user)
        profile_form = ClientProfileForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'title': f'Edit Client: {user.username}',
    }
    return render(request, 'core/dashboard/add_edit_client.html', context)


@login_required
@admin_required
def admin_delete_client(request, user_id):
    """Delete client"""
    user = get_object_or_404(CustomUser, id=user_id, role='client')
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'Client {username} deleted successfully!')
        return redirect('admin_clients')
    
    context = {
        'user': user,
    }
    return render(request, 'core/dashboard/delete_client.html', context)


@login_required
@admin_required
def admin_projects(request):
    """Admin project management"""
    projects = Project.objects.all().order_by('-created_at')
    
    # Filters
    status = request.GET.get('status')
    client = request.GET.get('client')
    
    if status:
        projects = projects.filter(status=status)
    if client:
        projects = projects.filter(client_id=client)
    
    paginator = Paginator(projects, 10)
    page = request.GET.get('page')
    projects = paginator.get_page(page)
    
    context = {
        'projects': projects,
        'clients': CustomUser.objects.filter(role='client'),
        'status_choices': Project.STATUS_CHOICES,
    }
    return render(request, 'core/dashboard/admin_projects.html', context)


@login_required
@admin_required
def admin_add_project(request):
    """Add new project"""
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.last_updated_by = request.user
            project.save()
            
            messages.success(request, 'Project created successfully!')
            return redirect('admin_projects')
    else:
        form = ProjectForm()
    
    context = {
        'form': form,
        'title': 'Add New Project',
    }
    return render(request, 'core/dashboard/add_edit_project.html', context)


@login_required
@admin_required
def admin_edit_project(request, project_id):
    """Edit project"""
    project = get_object_or_404(Project, id=project_id)
    
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            project = form.save(commit=False)
            project.last_updated_by = request.user
            project.save()
            
            messages.success(request, 'Project updated successfully!')
            return redirect('admin_projects')
    else:
        form = ProjectForm(instance=project)
    
    context = {
        'form': form,
        'project': project,
        'title': f'Edit Project: {project.name}',
    }
    return render(request, 'core/dashboard/add_edit_project.html', context)


@login_required
@admin_required
def admin_delete_project(request, project_id):
    """Delete project"""
    project = get_object_or_404(Project, id=project_id)
    
    if request.method == 'POST':
        name = project.name
        project.delete()
        messages.success(request, f'Project {name} deleted successfully!')
        return redirect('admin_projects')
    
    context = {
        'project': project,
    }
    return render(request, 'core/dashboard/delete_project.html', context)


@login_required
@admin_required
def admin_update_progress(request, project_id):
    """Update project progress"""
    project = get_object_or_404(Project, id=project_id)
    
    if request.method == 'POST':
        form = ProjectUpdateForm(request.POST, instance=project)
        if form.is_valid():
            # Save with tracking
            project = form.save(commit=False)
            project.last_updated_by = request.user
            project.save()
            
            messages.success(request, 'Project progress updated successfully!')
            return redirect('admin_projects')
    else:
        form = ProjectUpdateForm(instance=project)
    
    context = {
        'form': form,
        'project': project,
    }
    return render(request, 'core/dashboard/update_progress.html', context)


@login_required
@admin_required
def admin_upload_image(request, project_id):
    """Upload image for a project"""
    project = get_object_or_404(Project, id=project_id)
    
    if request.method == 'POST' and request.FILES.get('image'):
        try:
            image = ProjectImage.objects.create(
                project=project,
                image=request.FILES['image'],
                caption=request.POST.get('caption', ''),
                is_primary=request.POST.get('is_primary') == 'on'
            )
            
            # If this is set as primary, unset other primary images
            if image.is_primary:
                ProjectImage.objects.filter(project=project).exclude(id=image.id).update(is_primary=False)
            
            messages.success(request, 'Image uploaded successfully!')
        except Exception as e:
            messages.error(request, f'Error uploading image: {str(e)}')
    else:
        messages.error(request, 'No image file provided.')
    
    return redirect('client_project_detail', project_id=project.id)


@login_required
@admin_required
def admin_quotations(request):
    """Admin quotation management"""
    quotations = Quotation.objects.all().order_by('-created_at')
    
    # Filters
    status = request.GET.get('status')
    if status:
        quotations = quotations.filter(status=status)
    
    paginator = Paginator(quotations, 10)
    page = request.GET.get('page')
    quotations = paginator.get_page(page)
    
    today = timezone.now().date()
    
    context = {
        'quotations': quotations,
        'status_choices': Quotation.STATUS_CHOICES,
        'today': today,
    }
    return render(request, 'core/dashboard/admin_quotations.html', context)


@login_required
@admin_required
def admin_quotation_detail(request, quotation_id):
    """View quotation details"""
    quotation = get_object_or_404(Quotation, id=quotation_id)
    
    context = {
        'quotation': quotation,
    }
    return render(request, 'core/dashboard/quotation_detail.html', context)


@login_required
@admin_required
def admin_review_quotation(request, quotation_id):
    """Review and approve/reject quotation"""
    quotation = get_object_or_404(Quotation, id=quotation_id)
    
    if request.method == 'POST':
        form = QuotationReviewForm(request.POST, instance=quotation)
        if form.is_valid():
            quotation = form.save()
            messages.success(request, f'Quotation {quotation.status} successfully!')
            return redirect('admin_quotations')
    else:
        form = QuotationReviewForm(instance=quotation)
    
    context = {
        'form': form,
        'quotation': quotation,
    }
    return render(request, 'core/dashboard/review_quotation.html', context)


@login_required
@admin_required
def admin_inquiries(request):
    """Admin inquiry management"""
    inquiries = Inquiry.objects.all().order_by('-created_at')
    
    # Filters
    status = request.GET.get('status')
    if status:
        inquiries = inquiries.filter(status=status)
    
    paginator = Paginator(inquiries, 10)
    page = request.GET.get('page')
    inquiries = paginator.get_page(page)
    
    context = {
        'inquiries': inquiries,
        'status_choices': Inquiry.STATUS_CHOICES,
    }
    return render(request, 'core/dashboard/admin_inquiries.html', context)


@login_required
@admin_required
def admin_inquiry_detail(request, inquiry_id):
    """View inquiry details"""
    inquiry = get_object_or_404(Inquiry, id=inquiry_id)
    
    # Mark as read if new
    if inquiry.status == 'new':
        inquiry.status = 'read'
        inquiry.save()
    
    context = {
        'inquiry': inquiry,
        'status_choices': Inquiry.STATUS_CHOICES,
    }
    return render(request, 'core/dashboard/inquiry_detail.html', context)


@login_required
@admin_required
def admin_update_inquiry_status(request, inquiry_id):
    """Update inquiry status"""
    inquiry = get_object_or_404(Inquiry, id=inquiry_id)
    
    if request.method == 'POST':
        status = request.POST.get('status')
        admin_notes = request.POST.get('admin_notes')
        
        if status:
            inquiry.status = status
        if admin_notes is not None:
            inquiry.admin_notes = admin_notes
        
        inquiry.save()
        messages.success(request, 'Inquiry updated successfully.')
    
    return redirect('admin_inquiry_detail', inquiry_id=inquiry.id)


# ==================== CLIENT VIEWS ====================

@login_required
@client_required
def client_projects(request):
    """Client view their projects"""
    projects = Project.objects.filter(client=request.user).order_by('-created_at')
    
    context = {
        'projects': projects,
    }
    return render(request, 'core/dashboard/client_projects.html', context)


@login_required
def client_project_detail(request, project_id):
    """Client view project details"""
    project = get_object_or_404(Project, id=project_id)
    
    # Check permission
    if not user_can_access_project(request.user, project):
        messages.error(request, 'You do not have permission to view this project.')
        return redirect('client_dashboard')
    
    # Get project updates
    updates = ProjectUpdate.objects.filter(project=project).order_by('-created_at')
    
    context = {
        'project': project,
        'updates': updates,
    }
    return render(request, 'core/dashboard/project_detail.html', context)


@login_required
@client_required
def client_quotations(request):
    """Client view their quotations"""
    quotations = Quotation.objects.filter(client=request.user).order_by('-created_at')
    
    context = {
        'quotations': quotations,
    }
    return render(request, 'core/dashboard/client_quotations.html', context)


@login_required
@client_required
def client_request_quotation(request):
    """Client request a new quotation"""
    if request.method == 'POST':
        form = QuotationForm(request.POST)
        if form.is_valid():
            quotation = form.save(commit=False)
            quotation.client = request.user
            quotation.status = 'pending'
            quotation.save()
            
            messages.success(request, 'Quotation request submitted successfully!')
            return redirect('client_quotations')
    else:
        form = QuotationForm()
    
    context = {
        'form': form,
    }
    return render(request, 'core/dashboard/client_quotation_request.html', context)


@login_required
@client_required
def client_quotation_detail(request, quotation_id):
    """Client view quotation details"""
    quotation = get_object_or_404(Quotation, id=quotation_id, client=request.user)
    
    context = {
        'quotation': quotation,
    }
    return render(request, 'core/dashboard/quotation_detail.html', context)


# ==================== ENGINEER VIEWS ====================

@login_required
@engineer_required
def engineer_projects(request):
    """Engineer view assigned projects"""
    projects = Project.objects.filter(assigned_engineer=request.user).order_by('-created_at')
    
    context = {
        'projects': projects,
    }
    return render(request, 'core/dashboard/engineer_projects.html', context)


@login_required
@engineer_required
def engineer_project_detail(request, project_id):
    """Engineer view project details"""
    project = get_object_or_404(Project, id=project_id, assigned_engineer=request.user)
    
    # Get project updates
    updates = ProjectUpdate.objects.filter(project=project).order_by('-created_at')
    
    context = {
        'project': project,
        'updates': updates,
    }
    return render(request, 'core/dashboard/project_detail.html', context)


@login_required
@engineer_required
def engineer_update_project(request, project_id):
    """Engineer update project progress"""
    project = get_object_or_404(Project, id=project_id, assigned_engineer=request.user)
    
    if request.method == 'POST':
        form = ProjectUpdateForm(request.POST, instance=project)
        if form.is_valid():
            project = form.save(commit=False)
            project.last_updated_by = request.user
            project.save()
            
            messages.success(request, 'Project progress updated successfully!')
            return redirect('engineer_projects')
    else:
        form = ProjectUpdateForm(instance=project)
    
    context = {
        'form': form,
        'project': project,
    }
    return render(request, 'core/dashboard/update_progress.html', context)


# ==================== ERROR HANDLERS ====================

def custom_404(request, exception):
    """Custom 404 error page"""
    return render(request, 'core/404.html', status=404)

def custom_500(request):
    """Custom 500 error page"""
    return render(request, 'core/500.html', status=500)

def custom_403(request, exception):
    """Custom 403 error page"""
    return render(request, 'core/403.html', status=403)