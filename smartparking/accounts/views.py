from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.core.validators import validate_email
from django.contrib.auth.decorators import login_required

from .models import User


def home(request):
    return render(request, 'smartparking/core/user_dashboard.html')



def register(request):

    errors = {}

    fullname = ''
    email = ''
    phone_number = ''

    if request.method == 'POST':

        fullname = request.POST.get('fullname')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        phone_number = request.POST.get('phone_number')

        # Required field validation
        if not fullname:
            errors['fullname'] = 'Full name is required'

        if not email:
            errors['email'] = 'Email is required'

        if not password:
            errors['password'] = 'Password is required'

        if not confirm_password:
            errors['confirm_password'] = 'Confirm password is required'

        if not phone_number:
            errors['phone_number'] = 'Phone number is required'

        # Email validation
        if email:
            try:
                validate_email(email)
            except:
                errors['email'] = 'Enter a valid email address'

        if email and User.objects.filter(email__iexact=email).exists():
            errors['email'] = 'Email is already registered'

        # Password validation
        if password and len(password) < 8:
            errors['password'] = 'Password must be at least 8 characters'

        # Confirm password validation
        if password and confirm_password:
            if password != confirm_password:
                errors['confirm_password'] = 'Passwords do not match'

        # Phone number validation
        if phone_number:
            if len(phone_number) != 10 or not phone_number.isdigit():
                errors['phone_number'] = (
                    'Phone number must contain exactly 10 digits'
                )

        # Create user if there are no errors
        if not errors:

            User.objects.create_user(
                email=email,
                password=password,
                full_name=fullname,
                phone_number=phone_number
            )

            return render(
                request,
                'accounts/registration_success.html'
            )

    return render(
        request,
        'accounts/register.html',
        {
            'errors': errors,
            'fullname': fullname,
            'email': email,
            'phone_number': phone_number
        }
    )



def user_login(request):

    if request.method == 'POST':

        email = request.POST.get('email')
        password = request.POST.get('password')

        # Check required fields
        if not email or not password:

            return render(
                request,
                'accounts/login.html',
                {
                    'error': 'Please enter both email and password.'
                }
            )

        # Authenticate user
        user = authenticate(
            username=email,
            password=password
        )

        if user is not None:

            # Create login session
            login(request, user)

            # Admin login
            if email.lower().endswith('@admin.com'):
                return redirect('admin_dashboard')

            # Normal user login
            return redirect('user_dashboard')

        # Invalid login
        return render(
            request,
            'accounts/login.html',
            {
                'error': 'Invalid email or password.'
            }
        )

    return render(request, 'accounts/login.html')



@login_required(login_url='login')
def profile(request):

    user = request.user

    # Update profile
    if request.method == 'POST':

        fullname = request.POST.get('fullname')
        phone = request.POST.get('phone')

        user.full_name = fullname
        user.phone_number = phone

        user.save()

        return redirect('profile')

    # Display profile
    context = {
        'fullname': user.full_name,
        'email': user.email,
        'phone': user.phone_number
    }

    return render(
        request,
        'core/profile.html',
        context
    )

