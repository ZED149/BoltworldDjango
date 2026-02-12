
from django import forms
from .models import LoginCredentialsModel

class LoginForm(forms.ModelForm):
    class Meta:
        model = LoginCredentialsModel
        fields = '__all__'
        labels = {
            'username': 'Your Name:',
            'password': 'Pass Key'
        }