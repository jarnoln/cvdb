import re
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from django.contrib import auth
from .ext_test_case import ExtTestCase


class SignupTest(TestCase):
    def test_reverse(self):
        self.assertEqual(reverse('signup'), '/accounts/signup/')

    def test_default_content(self):
        response = self.client.get(reverse('signup'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sign Up')
        html = response.content.decode('utf8')
        # print(html)
        self.assertTrue(html.startswith('<!DOCTYPE html>'))

    def test_uses_correct_template(self):
        response = self.client.get(reverse('signup'))
        self.assertTemplateUsed(response, 'account/signup.html')

    def test_signup(self):
        self.assertEqual(auth.models.User.objects.count(), 0)
        response = self.client.post(reverse('signup'), {
            'username': 'user',
            'email': 'user@iki.fi',
            'password1': 'password',
            'password2': 'password'}, follow=True)
        self.assertEqual(auth.models.User.objects.count(), 1)
        self.assertTrue(response.context['user'].is_authenticated)
        self.assertEqual(response.context['user'], auth.models.User.objects.first())
        html = response.content.decode('utf8')
        self.assertInHTML('Logout', html)

    def signup(self, **kwargs):
        data = {'username': 'user', 'email': 'user@iki.fi', 'password1': 'password', 'password2': 'password'}
        data.update(kwargs)
        return self.client.post(reverse('signup'), data)

    def test_redirects_to_profile_by_default(self):
        self.assertRedirects(self.signup(), reverse('profile'))

    def test_follows_next_parameter(self):
        response = self.client.get(reverse('signup'), {'next': reverse('upload')})
        self.assertContains(response, 'name="next" value="{}"'.format(reverse('upload')))
        self.assertRedirects(self.signup(next=reverse('upload')), reverse('upload'))

    def test_does_not_redirect_to_other_sites(self):
        self.assertRedirects(self.signup(next='https://evil.example.com/'), reverse('profile'))

    def test_cant_reuse_email(self):
        auth.models.User.objects.create(username='other', email='User@iki.fi')
        response = self.signup()
        self.assertContains(response, 'already exists')
        self.assertEqual(auth.models.User.objects.count(), 1)

    def test_email_is_required(self):
        self.assertContains(self.signup(email=''), 'This field is required')
        self.assertEqual(auth.models.User.objects.count(), 0)

    def test_username_must_work_in_urls(self):
        for username in ('user.name', 'user@iki.fi', 'user+1'):
            self.assertEqual(self.signup(username=username).status_code, 200)
        self.assertEqual(auth.models.User.objects.count(), 0)

    def test_short_password_is_rejected(self):
        self.assertContains(self.signup(password1='short', password2='short'), 'too short')
        self.assertEqual(auth.models.User.objects.count(), 0)


class LoginTest(TestCase):
    def test_reverse(self):
        self.assertEqual(reverse('login'), '/accounts/login/')

    def test_default_content(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sign In')
        html = response.content.decode('utf8')
        # print(html)
        self.assertTrue(html.startswith('<!DOCTYPE html>'))

    def test_uses_correct_template(self):
        response = self.client.get(reverse('login'))
        self.assertTemplateUsed(response, 'account/login.html')

    def test_login(self):
        user = auth.models.User.objects.create(username='user', email='user@iki.fi')
        user.set_password('password')
        user.save()
        response = self.client.post(reverse('login'), {
            'username': user.username,
            'password': 'password',
            'next': reverse('home')}, follow=True)
        self.assertTrue(response.context['user'].is_authenticated)
        self.assertEqual(response.context['user'], user)
        html = response.content.decode('utf8')
        self.assertInHTML('Logout', html)

    def test_wrong_password(self):
        auth.models.User.objects.create_user('user', 'user@iki.fi', 'password')
        response = self.client.post(reverse('login'), {'username': 'user', 'password': 'wrong'})
        self.assertFalse(response.context['user'].is_authenticated)

    def test_password_reset_link_only_if_emails_can_be_sent(self):
        with override_settings(EMAIL_HOST=''):
            self.assertNotContains(self.client.get(reverse('login')), reverse('password_reset'))
        with override_settings(EMAIL_HOST='smtp.example.com'):
            self.assertContains(self.client.get(reverse('login')), reverse('password_reset'))


class LogoutTest(ExtTestCase):
    def test_logout(self):
        self.create_and_log_in_user()
        response = self.client.post(reverse('logout'), follow=True)
        self.assertRedirects(response, reverse('home'))
        self.assertFalse(response.context['user'].is_authenticated)


class PasswordChangeTest(ExtTestCase):
    def test_change_password(self):
        user = self.create_and_log_in_user()
        self.assertTemplateUsed(self.client.get(reverse('password_change')), 'account/password_change.html')
        response = self.client.post(reverse('password_change'), {
            'old_password': 'password', 'new_password1': 'new_password', 'new_password2': 'new_password'})
        self.assertRedirects(response, reverse('profile'))
        user.refresh_from_db()
        self.assertTrue(user.check_password('new_password'))

    def test_redirect_to_login_if_not_logged_in(self):
        response = self.client.get(reverse('password_change'), follow=True)
        self.assertTemplateUsed(response, 'account/login.html')


class PasswordResetTest(TestCase):
    def test_reset_password(self):
        user = auth.models.User.objects.create_user('user', 'user@iki.fi', 'password')
        self.assertTemplateUsed(self.client.get(reverse('password_reset')), 'account/password_reset.html')
        response = self.client.post(reverse('password_reset'), {'email': user.email}, follow=True)
        self.assertTemplateUsed(response, 'account/password_reset_done.html')
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [user.email])
        path = re.search(r'https?://[^/]+(/\S+)', mail.outbox[0].body).group(1)
        response = self.client.get(path, follow=True)
        self.assertTemplateUsed(response, 'account/password_reset_confirm.html')
        response = self.client.post(response.redirect_chain[-1][0], {
            'new_password1': 'new_password', 'new_password2': 'new_password'}, follow=True)
        self.assertTemplateUsed(response, 'account/password_reset_complete.html')
        user.refresh_from_db()
        self.assertTrue(user.check_password('new_password'))
        # Same link does not work again
        self.assertContains(self.client.get(path, follow=True), 'not valid')

    def test_unknown_email_looks_the_same(self):
        response = self.client.post(reverse('password_reset'), {'email': 'nobody@iki.fi'}, follow=True)
        self.assertTemplateUsed(response, 'account/password_reset_done.html')
        self.assertEqual(len(mail.outbox), 0)
