import json
import os
import tempfile
from unittest import mock
from urllib.request import Request
from django.contrib import auth
from django.test import SimpleTestCase
from django.urls import reverse
from users.tests.ext_test_case import ExtTestCase
from viewcv.models import Cv, Education, Personal, Project, Volunteer
from viewcv.pdf import PublicURLFetcher, html_to_pdf
from viewcv.templatetags.cv_html import clean_html, web_url


class CvAccessTest(ExtTestCase):
    def setUp(self):
        self.owner = auth.get_user_model().objects.create(username='owner')
        self.cv = Cv.objects.create(name='cv', title='Owners CV', user=self.owner, public=False)

    def test_other_users_cant_see_private_cv(self):
        self.create_and_log_in_user()
        for query in ('', '?format=html', '?format=pdf'):
            self.assertEqual(self.client.get(reverse('cv', args=[self.cv.id]) + query).status_code, 404)

    def test_owner_can_see_private_cv(self):
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(reverse('cv', args=[self.cv.id])), 'Owners CV')

    def test_other_users_can_see_public_cv(self):
        self.cv.public = True
        self.cv.save()
        self.create_and_log_in_user()
        self.assertContains(self.client.get(reverse('cv', args=[self.cv.id])), 'Owners CV')


class CvHtmlTest(ExtTestCase):
    def test_every_text_is_cleaned(self):
        user = self.create_and_log_in_user()
        cv = Cv.objects.create(name='cv', title='CV', user=user)
        bad = '<b>fine</b><script>alert(1)</script><img src=x onerror=alert(1)><a rel="attachment" href="file:///x">x</a>'
        dates = {'start_date': '2020-01-01', 'end_date': '2021-01-01'}
        profiles = json.dumps([{'network': 'n', 'username': 'u', 'url': 'javascript:alert(1)'}])
        Personal.objects.create(cv=cv, summary=bad, profiles=profiles)
        Education.objects.create(cv=cv, summary=bad, **dates)
        Volunteer.objects.create(cv=cv, summary=bad, **dates)
        Project.objects.create(cv=cv, description=bad, **dates)
        for query in ('', '?format=html'):
            response = self.client.get(reverse('cv', args=[cv.id]) + query)
            self.assertContains(response, '<b>fine</b>', count=4)
            for text in ('<script>alert', 'onerror', 'attachment', 'file:', 'javascript:'):
                self.assertNotContains(response, text)

    def test_links_and_formatting_are_kept(self):
        html = clean_html('<a href="https://example.com/">Link</a> <em>text</em>')
        self.assertIn('href="https://example.com/"', html)
        self.assertIn('<em>text</em>', html)
        self.assertNotIn('href', clean_html('<a href="javascript:alert(1)">Link</a>'))

    def test_web_url(self):
        self.assertEqual(web_url('https://example.com/'), 'https://example.com/')
        for url in ('javascript:alert(1)', ' JavaScript:alert(1)', 'data:text/html,x', '//example.com', None, 1):
            self.assertEqual(web_url(url), '')


class PdfFetcherTest(SimpleTestCase):
    def fetch(self, url, address):
        """ Fetch with given address as DNS result. Returns True if would have been allowed. """
        with mock.patch('viewcv.pdf.socket.getaddrinfo', return_value=[(None, None, None, '', (address, 80))]), \
                mock.patch('viewcv.pdf.URLFetcher.fetch') as real_fetch:
            try:
                PublicURLFetcher().fetch(url)
            except ValueError:
                pass
            return real_fetch.called

    def test_only_public_addresses(self):
        self.assertTrue(self.fetch('https://example.com/a.png', '93.184.215.14'))
        for address in ('127.0.0.1', '10.1.31.88', '192.168.1.1', '169.254.169.254', '0.0.0.0', '::1', 'fe80::1',
                        '::ffff:127.0.0.1'):
            self.assertFalse(self.fetch('http://example.com/a.png', address), address)

    def test_redirect_to_internal_address_is_blocked(self):
        with mock.patch('viewcv.pdf.socket.getaddrinfo', return_value=[(None, None, None, '', ('127.0.0.1', 80))]):
            with self.assertRaisesMessage(ValueError, 'Not a public address'):
                PublicURLFetcher().open(Request('http://localhost/'))  # Redirect handler calls this

    def test_local_files_do_not_end_up_in_pdf(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, 'secret.txt')
            with open(path, 'w') as secret:
                secret.write('secret')
            for html in ('<a rel="attachment" href="file://{}">x</a>', '<link rel="attachment" href="file://{}">'):
                self.assertNotIn(b'EmbeddedFile', html_to_pdf(html.format(path)))
