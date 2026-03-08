# context processors 
from django.conf import settings


def site_info(request):
    """
    Add site information to all templates
    """
    return {
        'SITE_NAME': getattr(settings, 'SITE_NAME', 'BuildNest Pro'),
        'SITE_TAGLINE': getattr(settings, 'SITE_TAGLINE', 'From Blueprint to Reality'),
    }