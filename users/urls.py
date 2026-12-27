from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.urls import path, reverse_lazy
from .views import CvLoginView, SignupView
from .views import CvUserList, CvUserDetail, CvUserUpdate, CvUserDelete


urlpatterns = [
    path("user/<slug:slug>/edit/", login_required(CvUserUpdate.as_view()), name='user_update'),
    path("user/<slug:slug>/delete/", login_required(CvUserDelete.as_view()), name='user_delete'),
    path("user/<slug:slug>/", CvUserDetail.as_view(), name='user_detail'),
    path("users/", login_required(CvUserList.as_view()), name='user_list'),
    path("accounts/profile/", login_required(CvUserDetail.as_view()), name='profile'),
    path("accounts/signup/", SignupView.as_view(), name='signup'),
    path("accounts/login/", CvLoginView.as_view(), name='login'),
    path("accounts/logout/", auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path("accounts/password/change/", auth_views.PasswordChangeView.as_view(
        template_name='account/password_change.html', success_url=reverse_lazy('profile')), name='password_change'),
    path("accounts/password/reset/", auth_views.PasswordResetView.as_view(
        template_name='account/password_reset.html',
        email_template_name='account/password_reset_email.txt',
        subject_template_name='account/password_reset_subject.txt'), name='password_reset'),
    path("accounts/password/reset/done/", auth_views.PasswordResetDoneView.as_view(
        template_name='account/password_reset_done.html'), name='password_reset_done'),
    path("accounts/password/reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(
        template_name='account/password_reset_confirm.html'), name='password_reset_confirm'),
    path("accounts/password/reset/complete/", auth_views.PasswordResetCompleteView.as_view(
        template_name='account/password_reset_complete.html'), name='password_reset_complete'),
]
