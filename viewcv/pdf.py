import ipaddress
import socket
from urllib.parse import urlsplit
import weasyprint
from weasyprint.urls import URLFetcher


class PublicURLFetcher(URLFetcher):
    """
    CVs can refer to images and stylesheets. Only fetch them from public web sites,
    never from files on this server or from internal network.
    """
    def __init__(self):
        super().__init__(timeout=5, allowed_protocols=['http', 'https', 'data'])

    # Redirects also end up here
    def fetch(self, url, headers=None):
        parts = urlsplit(url)
        if parts.scheme.lower() != 'data':
            addresses = socket.getaddrinfo(parts.hostname, parts.port or 80, type=socket.SOCK_STREAM)
            for address in addresses:
                ip = ipaddress.ip_address(address[4][0].split('%')[0])
                ip = getattr(ip, 'ipv4_mapped', None) or ip
                if not ip.is_global or ip.is_multicast:
                    raise ValueError('Not a public address: {}'.format(url))
        return super().fetch(url, headers)


def html_to_pdf(html_string):
    return weasyprint.HTML(string=html_string, url_fetcher=PublicURLFetcher()).write_pdf()
