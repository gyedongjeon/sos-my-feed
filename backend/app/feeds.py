"""Read public RSS and Atom feeds for the local reader."""
import http.client
import ipaddress
import re
import socket
import ssl
from pathlib import Path
import xml.etree.ElementTree as ET
from html import unescape
from html.parser import HTMLParser
from urllib.parse import quote, urljoin, urlsplit

LIMIT = 4 * 1024 * 1024

# How the app names itself to the sites it reads. Some sites refuse a bare client name but take
# the form feed readers use, which still says which app is asking and where it comes from.
USER_AGENT = 'Mozilla/5.0 (compatible; SOS-My-Feed/0.1; +https://github.com/sosmyapp/sos-my-feed)'

# What reading a feed or an article raises when the address, the network, or the content is at fault.
UNREADABLE = (ValueError, OSError, http.client.HTTPException, ET.ParseError)


# The types of the feeds a page names in its <link rel="alternate"> elements.
FEED_TYPES = {'application/rss+xml', 'application/atom+xml'}


class FeedLinks(HTMLParser):
    """Collects the addresses of the feeds a page names, as browsers and feed readers find them."""

    def __init__(self, base):
        super().__init__()
        self.base = base
        self.found = []

    def handle_starttag(self, tag, attrs):
        attrs = {name: value or '' for name, value in attrs}
        rel = attrs.get('rel', '').lower().split()
        if tag == 'link' and 'alternate' in rel and attrs.get('type', '').lower().strip() in FEED_TYPES and attrs.get('href'):
            address = urljoin(self.base, attrs['href'].strip())
            if urlsplit(address).scheme in ('https', 'http') and address not in self.found:
                self.found.append(address)


def feed_links(data, base):
    """The addresses of the feeds an HTML page names, in its order."""
    parser = FeedLinks(base)
    parser.feed(data.decode('utf-8', errors='replace'))
    parser.close()
    return parser.found


def feed_address(url):
    """The address of the first feed the page at an address names; None when it is not a page,
    or names none."""
    data, address, headers = fetch_public(url)
    if headers.get_content_type() not in ('text/html', 'application/xhtml+xml'):
        return None
    found = feed_links(data, address)
    return found[0] if found else None


def download(url):
    data, final_url, _ = fetch_public(url)
    return parse_feed(data, final_url)


def tls_context():
    context = ssl.create_default_context()
    system_bundle = Path('/etc/ssl/cert.pem')
    if not context.get_ca_certs() and system_bundle.is_file():
        context.load_verify_locations(str(system_bundle))
    return context


# What an address may hold as it is; anything else, such as letters of another language or a space,
# is escaped as browsers do, and an escape already there (%) is kept.
ADDRESS_CHARACTERS = "/?#[]@!$&'()*+,;=:%-._~"


def escaped(part):
    """A part of an address as HTTP takes it: in ASCII, with no spaces or control characters."""
    return quote(part, safe=ADDRESS_CHARACTERS)


def fetch_public(url):
    for _ in range(5):
        parts = urlsplit(url)
        if parts.scheme not in ('https', 'http') or not parts.hostname or parts.username is not None:
            raise ValueError('Expected a public HTTP or HTTPS URL')
        secure = parts.scheme == 'https'
        port = parts.port or (443 if secure else 80)
        addresses = socket.getaddrinfo(parts.hostname, port, type=socket.SOCK_STREAM)
        address = addresses[0][4][0]
        if not ipaddress.ip_address(address).is_global or ipaddress.ip_address(address).is_multicast:
            raise ValueError('Expected a public host')
        if secure:
            connection = http.client.HTTPSConnection(parts.hostname, port, timeout=8, context=tls_context())
        else:
            connection = http.client.HTTPConnection(parts.hostname, port, timeout=8)
        # Connect to the checked address, preserving the hostname for TLS and Host.
        connection._create_connection = lambda _, timeout, source: socket.create_connection((address, port), timeout)
        try:
            path = escaped(parts.path) or '/'
            if parts.query:
                path += '?' + escaped(parts.query)
            connection.request('GET', path, headers={'User-Agent': USER_AGENT})
            response = connection.getresponse()
            if response.status in (301, 302, 303, 307, 308) and response.getheader('Location'):
                url = urljoin(url, response.getheader('Location'))
                continue
            if response.status != 200:
                raise ValueError('Feed unavailable')
            data = response.read(LIMIT + 1)
            if len(data) > LIMIT:
                raise ValueError('Feed too large')
            return data, url, response.headers
        finally:
            connection.close()
    raise ValueError('Too many redirects')


def parse_feed(data, url):
    root = ET.fromstring(data)
    atom = root.tag == '{http://www.w3.org/2005/Atom}feed'
    channel = root if atom else root.find('{*}channel')
    if channel is None:
        raise ValueError('Expected RSS or Atom')

    def field(node, *names):
        for name in names:
            child = node.find('{*}' + name)
            if child is not None:
                return ''.join(child.itertext()).strip()
        return ''

    entries = root.findall('{*}entry') if atom else channel.findall('{*}item') or root.findall('{*}item')
    articles = []
    seen = set()
    for entry in entries:
        link = field(entry, 'link')
        if atom:
            link = next((el.get('href') for el in entry.findall('{*}link') if el.get('rel', 'alternate') == 'alternate'), '')
        if not link:
            continue
        base = '{http://www.w3.org/XML/1998/namespace}base'
        href = urljoin(urljoin(urljoin(url, root.get(base, '')), entry.get(base, '')), link)
        if urlsplit(href).scheme not in ('https', 'http') or href in seen:
            continue
        seen.add(href)
        summary = unescape(re.sub('<[^>]*>', ' ', field(entry, 'summary', 'description', 'content', 'encoded')))
        articles.append(dict(title=field(entry, 'title')[:500] or href, url=href,
                             summary=' '.join(summary.split())[:300],
                             date=field(entry, 'published', 'pubDate', 'updated', 'date')))
        if len(articles) == 100:
            break
    return dict(title=field(channel, 'title')[:500] or urlsplit(url).hostname, articles=articles)
