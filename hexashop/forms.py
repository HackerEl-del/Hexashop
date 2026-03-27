from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, ContactMessage

class SignUpForm(UserCreationForm):
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Password',
    }))
    password2 = forms.CharField(label='Password confirmation', widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 're-Password',
    }))
    class Meta:
        model = User
        fields = ('email', 'full_name', 'phone_number')
        widgets = {
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'example@gmail.com',
            }),
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'full name',
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'phone number',
            })
        }

class SignInForm(forms.ModelForm):
    email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'email',
    }))
    password = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'password',
    }))
    class Meta:
        model = User
        fields = ('email', 'password')

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'id': 'name', 'placeholder': 'Your name', 'required': True}),
            'email': forms.EmailInput(attrs={'id': 'email', 'placeholder': 'Your email', 'required': True}),
            'message': forms.Textarea(attrs={'id': 'message', 'placeholder': 'Your message', 'rows': 6, 'required': True}),
        }