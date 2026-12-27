from django.conf import settings
from django.urls import reverse, reverse_lazy
from django.views.generic import DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.http import Http404, HttpResponseRedirect
from django.contrib import auth
from django.contrib.auth.views import LoginView, RedirectURLMixin
from django.shortcuts import get_object_or_404
from .forms import SignupForm, UserUpdateForm


def can_edit_user(logged_user, target_user):
    """ Is logged in user allowed to edit target user """
    if logged_user == target_user:
        return True
    if logged_user.is_staff:
        return True
    return False


class CvLoginView(LoginView):
    template_name = 'account/login.html'
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Password reset is useless if server can not send emails
        context['password_reset_enabled'] = bool(settings.EMAIL_HOST)
        return context


class SignupView(RedirectURLMixin, CreateView):
    """ Create new user account and log in. Follows 'next' parameter like LoginView. """
    template_name = 'account/signup.html'
    form_class = SignupForm
    next_page = 'profile'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return HttpResponseRedirect(self.get_success_url())
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save()
        auth.login(self.request, user)
        return HttpResponseRedirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['next'] = self.get_redirect_url()
        return context


class CvUserList(ListView):
    model = auth.get_user_model()

    def get_context_data(self, **kwargs):
        context = super(CvUserList, self).get_context_data(**kwargs)
        context['messages'] = self.request.GET.get('message', '')
        return context


class CvUserDetail(DetailView):
    template_name = 'auth/profile.html'
    context_object_name = 'target_user'

    def get_object(self, queryset=None):
        target_username = self.kwargs.get('slug', '')
        if target_username:
            target_user = get_object_or_404(auth.get_user_model(), username=target_username)
            return target_user
        return auth.get_user(self.request)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Email addresses are only for user themselves and admins
        context['can_see_email'] = can_edit_user(logged_user=self.request.user, target_user=self.object)
        return context


class CvUserUpdate(UpdateView):
    model = auth.get_user_model()
    slug_field = 'username'
    form_class = UserUpdateForm

    def get_object(self):
        target_user = super(CvUserUpdate, self).get_object()
        if can_edit_user(logged_user=self.request.user, target_user=target_user):
            return target_user

        # Todo: Smarter way to handle this
        raise Http404

    def get_context_data(self, **kwargs):
        context = super(CvUserUpdate, self).get_context_data(**kwargs)
        context['message'] = self.request.GET.get('message', '')
        return context

    def get_success_url(self):
        if self.object:
            return reverse_lazy('user_detail', args=[self.object.username])
        else:
            return reverse('user_list')


class CvUserDelete(DeleteView):
    slug_field = 'username'
    model = auth.models.User
    success_url = reverse_lazy('home')

    def get_object(self):
        target_user = super(CvUserDelete, self).get_object()
        if can_edit_user(logged_user=self.request.user, target_user=target_user):
            return target_user

        # Todo: Smarter way to handle this
        raise Http404

    def render_to_response(self, context, **response_kwargs):
        return super(CvUserDelete, self).render_to_response(context, **response_kwargs)
