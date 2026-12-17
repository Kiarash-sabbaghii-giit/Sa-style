from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label="نام", max_length=50)
    last_name = forms.CharField(label="نام خانوادگی", max_length=50)
    national_code = forms.CharField(label="کد ملی", max_length=10)
    phone = forms.CharField(label="شماره تماس", max_length=15)
    postal_code = forms.CharField(label="کد پستی", max_length=10)
    address = forms.CharField(label="آدرس", widget=forms.Textarea(attrs={"rows": 3}))

    class Meta:
        model = CustomUser
        fields = [
            "username", "first_name", "last_name",
            "email", "phone", "national_code",
            "postal_code", "address",
            "password1", "password2",
        ]
        labels = {"username": "نام کاربری", "email": "ایمیل"}

    def clean_national_code(self):
        code = self.cleaned_data["national_code"]
        if not code.isdigit() or len(code) != 10:
            raise forms.ValidationError("کد ملی باید ۱۰ رقم عددی باشد.")
        if CustomUser.objects.filter(national_code=code).exists():
            raise forms.ValidationError("این کد ملی قبلاً ثبت شده است.")
        return code

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        if not phone.isdigit() or len(phone) < 10:
            raise forms.ValidationError("شماره تماس معتبر نیست.")
        if CustomUser.objects.filter(phone=phone).exists():
            raise forms.ValidationError("این شماره قبلاً ثبت شده است.")
        return phone


class LoginForm(AuthenticationForm):
    username = forms.CharField(label="نام کاربری یا شماره تماس", max_length=150)
    password = forms.CharField(label="رمز عبور", widget=forms.PasswordInput)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = [
            "first_name", "last_name", "email",
            "phone", "national_code", "postal_code", "address",
        ]
        labels = {
            "first_name": "نام", "last_name": "نام خانوادگی",
            "email": "ایمیل", "phone": "شماره تماس",
            "national_code": "کد ملی", "postal_code": "کد پستی",
            "address": "آدرس",
        }
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}