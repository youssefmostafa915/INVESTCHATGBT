from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import Profile
import logging

logger = logging.getLogger(__name__)


class UserRegisterForm(UserCreationForm):
    """
    User registration form with validation
    """
    email = forms.EmailField(
        required=True,
        help_text='Required. Enter a valid email address.'
    )
    username = forms.CharField(
        max_length=30,
        required=True,
        help_text='Required. 30 characters or fewer.'
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
    
    def clean_username(self):
        """Validate username"""
        username = self.cleaned_data.get('username')
        
        if not username:
            raise ValidationError('Username is required')
        
        if len(username) < 3:
            raise ValidationError('Username must be at least 3 characters long')
        
        if User.objects.filter(username=username).exists():
            raise ValidationError('This username is already taken')
        
        return username
    
    def clean_email(self):
        """Validate email"""
        email = self.cleaned_data.get('email')
        
        if not email:
            raise ValidationError('Email is required')
        
        if User.objects.filter(email=email).exists():
            raise ValidationError('An account with this email already exists')
        
        return email
    
    def clean_password2(self):
        """Validate password"""
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        
        if password1 and password2:
            if password1 != password2:
                raise ValidationError('Passwords do not match')
            
            if len(password1) < 8:
                raise ValidationError('Password must be at least 8 characters long')
        
        return password2
    
    def save(self, commit=True):
        """Save user with email"""
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        
        if commit:
            user.save()
            logger.info(f"New user registered: {user.username}")
        
        return user


class LoginForm(forms.Form):
    """
    Login form
    """
    username = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )
    
    def clean(self):
        """Validate form"""
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')
        
        if not username or not password:
            raise ValidationError('Username and password are required')
        
        return cleaned_data


class ProfilePicForm(forms.ModelForm):
    """
    Profile picture upload form
    """
    profile_image = forms.ImageField(
        required=False,
        help_text='Upload a profile picture (JPG or PNG)'
    )
    
    class Meta:
        model = Profile
        fields = ('profile_image',)
    
    def clean_profile_image(self):
        """Validate image"""
        image = self.cleaned_data.get('profile_image')
        
        if image:
            # Check file size (max 5MB)
            if image.size > 5 * 1024 * 1024:
                raise ValidationError('Image size must not exceed 5MB')
            
            # Check file format
            allowed_formats = ['image/jpeg', 'image/png', 'image/gif']
            if image.content_type not in allowed_formats:
                raise ValidationError('Only JPG, PNG, and GIF formats are allowed')
        
        return image