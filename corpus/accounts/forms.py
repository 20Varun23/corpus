from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserChangeForm
from django.contrib.auth.forms import UserCreationForm
from django.forms.widgets import ClearableFileInput
from allauth.socialaccount.forms import SignupForm as SocialSignUpForm
from .models import ExecutiveMember
from .models import User
from .validators import validate_phone_number
from corpus.forms import CorpusModelForm

from accounts import validators


class CorpusCreationForm(UserCreationForm):
    phone_no = forms.CharField(required=True, max_length=10)
    gender = forms.ChoiceField(choices=User.GENDERS, required=True)
    first_name = forms.CharField(max_length=30, required=True, help_text="Required.")

    error_css_class = "text-sm text-error"

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "phone_no",
            "gender",
            "email",
            "password1",
            "password2",
        ]

    def __init__(self, *args, **kwargs):
        super(CorpusCreationForm, self).__init__(*args, **kwargs)
        for visible in self.visible_fields():
            visible.field.widget.attrs[
                "class"
            ] = "mt-1 block w-full rounded-md border-base-800 text-black shadow-sm focus:border-primary focus:ring focus:ring-primary-200 focus:ring-opacity-50"  # noqa: E501


class CorpusChangeForm(UserChangeForm):
    phone_no = forms.CharField(required=True)
    gender = forms.ChoiceField(choices=User.GENDERS, required=True)

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "phone_no",
            "gender",
            "email",
        ]


class CorpusLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super(CorpusLoginForm, self).__init__(*args, **kwargs)
        for visible in self.visible_fields():
            visible.field.widget.attrs[
                "class"
            ] = "mt-1 block w-full rounded-md border-base-800 text-black shadow-sm focus:border-primary focus:ring focus:ring-primary-200 focus:ring-opacity-50"  # noqa: E501

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if username:
            username = username.lower()
        return username

class CorpusAllauthSocialSignUpForm(SocialSignUpForm):
    first_name = forms.CharField(max_length=30, required=True, help_text="Required.")
    last_name = forms.CharField(max_length=150, required=False)
    gender = forms.ChoiceField(choices=User.GENDERS, required=True)
    phone_no = forms.CharField(required=True, max_length=10, validators=[validate_phone_number])
    error_css_class = "text-sm text-error" 

    # AllAuth form is a normal form, therefore uniqueuness of phone number is not checked
    def clean_phone_no(self):
        phone = self.cleaned_data["phone_no"]
        if User.objects.filter(phone_no=phone).exists():
            raise forms.ValidationError("This phone number is already registered.")
        return phone

    def save(self, request):
        user = self.sociallogin.user
        # Setting the phone_no and gender from the form
        user.phone_no = self.cleaned_data["phone_no"]
        user.gender = self.cleaned_data["gender"]
        return super().save(request)

    def __init__(self, *args, **kwargs):
        super(CorpusAllauthSocialSignUpForm, self).__init__(*args, **kwargs)
        for visible in self.visible_fields():
            visible.field.widget.attrs[
                "class"
            ] = "mt-1 block w-full rounded-md border-base-800 text-black shadow-sm focus:border-primary focus:ring focus:ring-primary-200 focus:ring-opacity-50"  # noqa: E501



class CustomClearableFileInput(ClearableFileInput):
    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context["widget"]["attrs"]["style"] = "color: oklch(var(--bc)/1);"
        context["widget"]["initial_text"] = "Clear"
        context["widget"]["clear_checkbox_label"] = ""
        if context["widget"]["is_initial"]:
            context["widget"]["value"] = ""
        return context


class UserForm(CorpusModelForm):
    class Meta:
        model = User
        fields = ["phone_no", "gender", "email", "profile_pic"]
        widgets = {
            "profile_pic": CustomClearableFileInput(attrs={"multiple": False}),
        }


class ExecutiveMemberForm(CorpusModelForm):
    class Meta:
        model = ExecutiveMember
        fields = [
            "edu_email",
            "roll_number",
            "reg_number",
            "minor_branch",
            "ieee_number",
            "ieee_email",
            "linkedin",
            "github",
            "is_nep",
            "hide_github",
            "hide_linkedin",
        ]
