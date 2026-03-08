from django.core.exceptions import PermissionDenied


def user_is_admin(user):
    """
    Check if user is admin
    """
    if not user.is_authenticated:
        return False
    return user.role == 'admin' or user.is_superuser


def user_is_client(user):
    """
    Check if user is client
    """
    if not user.is_authenticated:
        return False
    return user.role == 'client'


def user_is_engineer(user):
    """
    Check if user is engineer
    """
    if not user.is_authenticated:
        return False
    return user.role == 'engineer'


def user_is_admin_or_engineer(user):
    """
    Check if user is admin or engineer
    """
    if not user.is_authenticated:
        return False
    return user.role in ['admin', 'engineer'] or user.is_superuser


def user_can_access_project(user, project):
    """
    Check if user can access a specific project
    """
    if user.is_superuser or user.role == 'admin':
        return True
    if user.role == 'engineer' and project.assigned_engineer == user:
        return True
    if user.role == 'client' and project.client == user:
        return True
    return False