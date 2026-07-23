from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Complaint


class ComplaintForm(forms.Form):
    complaint_text = forms.CharField(
        label='Describe your complaint',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 6,
            'placeholder': 'Type your complaint here, or use the microphone button to speak it...',
            'id': 'complaint-textarea',
        }),
        min_length=10,
        error_messages={
            'min_length': 'Please provide a bit more detail (at least 10 characters).',
        },
    )


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )


class AdminNoteForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['admin_notes']
        widgets = {
            'admin_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Optional internal notes...',
            }),
        }
