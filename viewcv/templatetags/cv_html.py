import nh3
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

ALLOWED_TAGS = {'a', 'b', 'br', 'code', 'em', 'i', 'li', 'ol', 'p', 'strong', 'ul'}
ALLOWED_ATTRIBUTES = {'a': {'href', 'title'}}
ALLOWED_SCHEMES = {'http', 'https', 'mailto'}


@register.filter
def clean_html(value):
    """ Use instead of 'safe' for texts written by users: keeps simple formatting and links, removes the rest """
    return mark_safe(nh3.clean(str(value), tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRIBUTES,
                               url_schemes=ALLOWED_SCHEMES))


@register.filter
def web_url(value):
    """ Returns URL only if it is safe to use as a link """
    url = str(value or '').strip()
    return url if url.lower().startswith(('http://', 'https://')) else ''
