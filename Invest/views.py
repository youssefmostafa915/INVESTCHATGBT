from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django import forms
from django.forms import ModelForm, ValidationError
from django.contrib.auth import authenticate, get_user_model
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from django.core.exceptions import ObjectDoesNotExist
import logging
from django.utils.html import escape

from .forms import UserRegisterForm, LoginForm, ProfilePicForm
from .models import Profile
from .chat import bot_answer

# Set up logging
logger = logging.getLogger(__name__)


def log_user_action(action, user, details=""):
    """
    Log user actions for monitoring
    """
    username = user.username if user.is_authenticated else "Anonymous"
    logger.info(f"USER ACTION: {action} | User: {username} | {details}")


def log_error(error_type, error_msg, user, request_path):
    """
    Log errors with context
    """
    username = user.username if user.is_authenticated else "Anonymous"
    logger.error(
        f"ERROR: {error_type} | Message: {error_msg} | User: {username} | Path: {request_path}",
        exc_info=True
    )


@require_http_methods(["GET"])
def home(request):
    """Home page - welcome"""
    logger.info("User visited home page")
    return render(request, 'Invest/welcomepage.html')


@require_http_methods(["GET", "POST"])
@csrf_protect
def join(request):
    """User registration with comprehensive error handling"""
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        
        if form.is_valid():
            try:
                user = form.save()
                username = form.cleaned_data.get('username')
                
                # Log successful registration
                logger.info(f"✓ New user registered: {username}")
                
                # Success message
                messages.success(
                    request,
                    f"✓ Welcome {username}! Your account has been created successfully. Please login to continue."
                )
                return redirect('login_page')
            
            except Exception as e:
                error_msg = str(e)
                log_error("REGISTRATION_ERROR", error_msg, request.user, request.path)
                
                messages.error(
                    request,
                    "❌ An error occurred during registration. Please try again."
                )
                return render(request, 'Invest/signup.html', {'form': form})
        
        else:
            # Form validation errors
            logger.warning(f"Registration form validation failed: {form.errors}")
            
            # Clear existing messages
            storage = messages.get_messages(request)
            storage.used = True
            
            # Add specific error messages
            error_messages = {
                'username': "❌ Username error: ",
                'email': "❌ Email error: ",
                'password1': "❌ Password error: ",
                'password2': "❌ Password confirmation error: ",
            }
            
            for field, errors in form.errors.items():
                prefix = error_messages.get(field, "❌ Error: ")
                for error in errors:
                    messages.error(request, f"{prefix}{error}")
            
            return render(request, 'Invest/signup.html', {'form': form})
    
    else:
        form = UserRegisterForm()
    
    return render(request, 'Invest/signup.html', {'form': form})


@require_http_methods(["GET", "POST"])
@csrf_protect
def login_page(request):
    """User login with security logging"""
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        
        # Input validation
        if not username or not password:
            logger.warning(f"Login attempt with empty credentials from IP: {request.META.get('REMOTE_ADDR')}")
            messages.error(request, '❌ Please enter both username and password')
            return render(request, 'Invest/login.html')
        
        # Sanitize input
        username = escape(username)
        
        # Authentication attempt
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            log_user_action("LOGIN_SUCCESS", user)
            messages.success(request, f"✓ Welcome back, {user.username}!")
            return redirect('dashboard')
        
        else:
            # Failed login - log for security
            log_user_action("LOGIN_FAILED", request.user, f"Username: {username}")
            messages.error(request, '❌ Invalid username or password. Please try again.')
            logger.warning(f"Failed login attempt for username: {username}")
            return render(request, 'Invest/login.html')
    
    else:
        return render(request, 'Invest/login.html')


@require_http_methods(["GET", "POST"])
@csrf_protect
def reset_page(request):
    """Password reset with validation"""
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password1 = request.POST.get('password1', '').strip()
        password2 = request.POST.get('password2', '').strip()
        
        # Input validation
        if not all([username, password1, password2]):
            messages.error(request, '❌ Please fill in all fields')
            return render(request, 'Invest/reset.html')
        
        # Sanitize input
        username = escape(username)
        
        # Password strength validation
        if len(password1) < 8:
            messages.error(request, '❌ Password must be at least 8 characters long')
            return render(request, 'Invest/reset.html')
        
        if not any(char.isupper() for char in password1):
            messages.error(request, '❌ Password must contain at least one uppercase letter')
            return render(request, 'Invest/reset.html')
        
        if not any(char.isdigit() for char in password1):
            messages.error(request, '❌ Password must contain at least one number')
            return render(request, 'Invest/reset.html')
        
        if password1 != password2:
            messages.error(request, '❌ Passwords do not match')
            return render(request, 'Invest/reset.html')
        
        try:
            user = get_object_or_404(User, username=username)
            user.set_password(password1)
            user.save()
            
            log_user_action("PASSWORD_RESET", user)
            messages.success(request, '✓ Password updated successfully! Please login with your new password.')
            return redirect('login_page')
        
        except User.DoesNotExist:
            log_error("PASSWORD_RESET", f"User not found: {username}", request.user, request.path)
            messages.error(request, '❌ User not found. Please check the username.')
            return render(request, 'Invest/reset.html')
        
        except Exception as e:
            log_error("PASSWORD_RESET_ERROR", str(e), request.user, request.path)
            messages.error(request, '❌ An error occurred. Please try again.')
            return render(request, 'Invest/reset.html')
    
    return render(request, 'Invest/reset.html')


def done(request):
    """Success page"""
    return render(request, 'Invest/done.html')


@require_http_methods(["GET", "POST"])
@csrf_protect
def edit(request):
    """Edit user profile with validation"""
    if not request.user.is_authenticated:
        messages.error(request, '❌ Please login first')
        return redirect('login_page')
    
    try:
        user = request.user
        profile = get_object_or_404(Profile, user=user)
        
        if request.method == 'POST':
            profile_form = ProfilePicForm(
                request.POST,
                request.FILES,
                instance=profile
            )
            
            if profile_form.is_valid():
                try:
                    profile_form.save()
                    log_user_action("PROFILE_UPDATE", user)
                    messages.success(request, '✓ Profile updated successfully!')
                    return redirect('dashboard')
                
                except Exception as e:
                    log_error("PROFILE_SAVE_ERROR", str(e), user, request.path)
                    messages.error(request, '❌ Error saving profile. Please try again.')
            
            else:
                # Show specific validation errors
                for field, errors in profile_form.errors.items():
                    for error in errors:
                        messages.error(request, f"❌ {field}: {error}")
        
        else:
            profile_form = ProfilePicForm(instance=profile)
        
        return render(request, 'Invest/edit.html', {'form': profile_form})
    
    except Profile.DoesNotExist:
        log_error("PROFILE_NOT_FOUND", "Profile doesn't exist", request.user, request.path)
        messages.error(request, '❌ Profile not found')
        return redirect('dashboard')
    
    except Exception as e:
        log_error("EDIT_PROFILE_ERROR", str(e), request.user, request.path)
        messages.error(request, '❌ An error occurred')
        return redirect('dashboard')


@require_http_methods(["GET", "POST"])
@csrf_protect
def delete(request):
    """Delete user account with confirmation"""
    if not request.user.is_authenticated:
        messages.error(request, '❌ Please login first')
        return redirect('login_page')
    
    if request.method == "POST":
        try:
            user = request.user
            username = user.username
            user.delete()
            
            log_user_action("ACCOUNT_DELETED", request.user)
            messages.success(request, '✓ Account deleted successfully')
            return redirect('invest-home')
        
        except Exception as e:
            log_error("DELETE_ACCOUNT_ERROR", str(e), request.user, request.path)
            messages.error(request, '❌ Error deleting account. Please try again.')
            return render(request, 'Invest/delete.html')
    
    return render(request, 'Invest/delete.html')


def learn(request):
    """Learning resources page"""
    logger.info("User visited learning resources")
    return render(request, 'Invest/learnmore.html')


@require_http_methods(["GET", "POST"])
def chat(request):
    """Chat with bot with error handling"""
    if not request.user.is_authenticated:
        messages.error(request, '❌ Please login to use the chat')
        return redirect('login_page')
    
    message = None
    response = None
    
    if request.method == "POST":
        message = request.POST.get("message", "").strip()
        
        if not message:
            messages.error(request, '❌ Please enter a message')
            return render(request, 'Invest/chat.html', {
                'message': message,
                'response': response
            })
        
        if len(message) > 500:
            messages.error(request, '❌ Message too long (max 500 characters)')
            return render(request, 'Invest/chat.html', {
                'message': message,
                'response': response
            })
        
        try:
            # Sanitize input
            message = escape(message)
            response = bot_answer(message)
            log_user_action("CHAT_MESSAGE", request.user, f"Message length: {len(message)}")
        
        except Exception as e:
            log_error("CHAT_ERROR", str(e), request.user, request.path)
            response = "❌ Sorry, I encountered an error processing your message. Please try again."
            messages.error(request, response)
    
    return render(
        request,
        'Invest/chat.html',
        {
            'message': message,
            'response': response
        }
    )


@require_http_methods(["GET"])
def homePage(request):
    """Dashboard - user home"""
    if request.user.is_authenticated:
        try:
            profile = get_object_or_404(Profile, user=request.user)
            log_user_action("DASHBOARD_VIEW", request.user)
            return render(request, "Invest/home.html", {"profile": profile})
        
        except Profile.DoesNotExist:
            log_error("PROFILE_NOT_FOUND", "Dashboard profile missing", request.user, request.path)
            messages.error(request, '❌ Profile not found')
            return redirect('login_page')
    
    else:
        messages.error(request, '❌ Please login first')
        return redirect('login_page')


@require_http_methods(["GET"])
def logout_user(request):
    """Logout user with logging"""
    username = request.user.username if request.user.is_authenticated else "Anonymous"
    logout(request)
    log_user_action("LOGOUT", request.user)
    messages.success(request, '✓ You have been logged out successfully')
    return redirect('join')