from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.validators import validate_slug
from django.utils.translation import gettext_lazy


class UniqueEmailMixin:
    """ Password reset mails every account with matching address, so do not allow sharing addresses """
    def clean_email(self):
        email = self.cleaned_data['email']
        if get_user_model().objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(gettext_lazy('A user with that email address already exists.'))
        return email


class SignupForm(UniqueEmailMixin, UserCreationForm):
    email = forms.EmailField(label=gettext_lazy('Email'))

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ['username', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Usernames are used in URLs which only accept slugs
        self.fields['username'].validators.append(validate_slug)
        self.fields['username'].help_text = gettext_lazy('Letters, numbers, underscores and hyphens only.')


class UserUpdateForm(UniqueEmailMixin, forms.ModelForm):
    email = forms.EmailField(label=gettext_lazy('Email'))

    class Meta:
        model = get_user_model()
        fields = ['email', 'first_name', 'last_name']
