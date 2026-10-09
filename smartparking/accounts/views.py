
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.core.validators import validate_email
from .models import User


def register(request):
    errors = {}
    fullname = ''
    email = ''
    phone_number = ''

    if request.method == 'POST':
        fullname = request.POST.get('fullname', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        phone_number = request.POST.get('phone_number', '').strip()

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
            except Exception:
                errors['email'] = 'Enter a valid email address'

        if email and User.objects.filter(email__iexact=email).exists():
            errors['email'] = 'Email is already registered'

        # Password validation
        if password and len(password) < 8:
            errors['password'] = 'Password must be at least 8 characters'

        # Confirm password validation
        if password and confirm_password and password != confirm_password:
            errors['confirm_password'] = 'Passwords do not match'

        # Phone number validation
        if phone_number and (
            len(phone_number) != 10 or not phone_number.isdigit()
        ):
            errors['phone_number'] = 'Phone number must contain exactly 10 digits'

        # Save user if there are no validation errors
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
            'phone_number': phone_number,
        }
    )


def user_login(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            username=email,
            password=password
        )

        if user is not None:
            login(request, user)

            # Redirect according to the user's role
            if user.is_superuser:
              return redirect('admin_dashboard')
            else:
              return redirect('user_dashboard')

        return render(
            request,
            'accounts/login.html',
            {
                'error': 'Invalid email or password'
            }
        )

    return render(request, 'accounts/login.html')
