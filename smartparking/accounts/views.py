from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.core.validators import validate_email
from django.contrib import messages



from .models import User


def home(request):
    return render(request, 'smartparking/core/user_dashboard.html')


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

        # Check for duplicate email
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
            errors['phone_number'] = (
                'Phone number must contain exactly 10 digits'
            )

        # Create the user if there are no errors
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
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            email=email,
            password=password
        )

        if user is not None:
            login(request, user)

            if user.email.lower().endswith('@admin.com'):
                return redirect('admin_dashboard')

            return redirect('user_dashboard')

        messages.error(request, 'Invalid email or password.')

    return render(request, 'accounts/login.html')



@login_required(login_url='login')
def profile(request):
    user = request.user

    if request.method == 'POST':
        fullname = request.POST.get('fullname', '').strip()
        phone = request.POST.get('phone', '').strip()

        if fullname and phone.isdigit() and len(phone) == 10:
            user.full_name = fullname
            user.phone_number = phone
            user.save()

            return redirect('profile')

        context = {
            'fullname': fullname,
            'email': user.email,
            'phone': phone,
            'error': 'Enter a name and a valid 10-digit phone number.'
        }

        return render(request, 'core/profile.html', context)

    context = {
        'fullname': user.full_name,
        'email': user.email,
        'phone': user.phone_number,
    }

    return render(request, 'core/profile.html', context)
