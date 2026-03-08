from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models import Project, ProjectUpdate, CustomUser
import logging
from django.utils import timezone

logger = logging.getLogger(__name__)


@receiver(pre_save, sender=Project)
def track_project_changes(sender, instance, **kwargs):
    """
    Track changes to project status and progress before saving
    """
    if instance.pk:
        try:
            old_instance = Project.objects.get(pk=instance.pk)
            
            # Check if status or progress changed
            if (old_instance.status != instance.status or 
                old_instance.progress_percentage != instance.progress_percentage):
                
                # Store the old values to create update record after save
                instance._old_status = old_instance.status
                instance._old_progress = old_instance.progress_percentage
                instance._has_changes = True
            else:
                instance._has_changes = False
        except Project.DoesNotExist:
            instance._has_changes = False
    else:
        instance._has_changes = False


@receiver(post_save, sender=Project)
def handle_project_update(sender, instance, created, **kwargs):
    """
    After project save, create update record and send email if changes occurred
    """
    if created:
        return
    
    # Check if we have tracked changes
    if hasattr(instance, '_has_changes') and instance._has_changes:
        # Create project update record
        project_update = ProjectUpdate.objects.create(
            project=instance,
            updated_by=instance.last_updated_by,
            old_status=getattr(instance, '_old_status', instance.status),
            new_status=instance.status,
            old_progress=getattr(instance, '_old_progress', instance.progress_percentage),
            new_progress=instance.progress_percentage,
            remarks=f"Project updated by {instance.last_updated_by.username if instance.last_updated_by else 'System'}"
        )
        
        # Send email to client
        try:
            send_project_update_email(instance, project_update)
            project_update.email_sent = True
            project_update.email_sent_at = timezone.now()
            project_update.save()
        except Exception as e:
            logger.error(f"Failed to send project update email: {str(e)}")


def send_project_update_email(project, update):
    """
    Send email notification to client about project update
    """
    if not project.client.email:
        logger.warning(f"No email for client {project.client.username}")
        return
    
    subject = f"Project Update: {project.name} - BuildNest Pro"
    
    # Prepare email context
    context = {
        'client_name': project.client.get_full_name() or project.client.username,
        'project_name': project.name,
        'old_status': update.get_old_status_display(),
        'new_status': update.get_new_status_display(),
        'old_progress': update.old_progress,
        'new_progress': update.new_progress,
        'remarks': update.remarks,
        'updated_by': update.updated_by.get_full_name() or update.updated_by.username if update.updated_by else 'System',
        'project_url': f"{settings.SITE_URL}/dashboard/project/{project.id}/" if hasattr(settings, 'SITE_URL') else '#',
    }
    
    # Render email templates
    html_message = render_to_string('emails/project_update.html', context)
    plain_message = strip_tags(html_message)
    
    # Send email
    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[project.client.email],
        html_message=html_message,
        fail_silently=False,
    )