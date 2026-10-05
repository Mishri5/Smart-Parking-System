from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.core.validators import validate_email
from .models import User
from django.db import connection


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
            
        #email validation
        if email:
            try:
                validate_email(email)
            except:
                errors['email'] = 'Enter a valid email address'
        if email and User.objects.filter(email__iexact=email).exists():
            errors['email'] = 'Email is already registered'
        
        # password validation
        if password and  len(password) < 8:
           errors['password'] = 'Password must be atleast 8 characters'
           
        # confirm_password validation
        if password and confirm_password and password != confirm_password:
            errors['confirm_password'] = 'Passwords do not match'
        
        # phone number validation
        if phone_number and (len(phone_number) != 10 or not phone_number.isdigit()):
            errors['phone_number'] = 'Phone number must contain exactly 10 digits'
            
     # save user
        if not errors:
           User.objects.create_user(
            email=email,
            password=password,
            full_name=fullname,
            phone_number=phone_number
        )
           return render(request,'accounts/registration_success.html')
       
    return render(request, 'accounts/register.html', {
        'errors':errors,
        'fullname':fullname,
        'email':email,
        'phone_number':phone_number
    })


def user_login(request):

    if request.method == 'POST':

        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            if username.endswith('@admin.com'):

                return redirect('admin_dashboard')

            else:

                return redirect('user_dashboard')


        else:
            error = "Invalid email or password."
            return render(request, 'accounts/login.html', {'error': error})

    return render(request, 'accounts/login.html')


def profile(request):

    # Check if user is logged in
    email = request.session.get('email')

    if not email:
        return redirect('login')

    # If user submits the profile form
    if request.method == 'POST':

        fullname = request.POST.get('fullname')
        phone = request.POST.get('phone')

        with connection.cursor() as cursor:

            cursor.execute("""
                UPDATE register
                SET fullname = %s,
                    phone = %s,
                WHERE email = %s
            """, [
                fullname,
                phone,
                email
            ])

        return redirect('profile')

    # Get current user's data
    with connection.cursor() as cursor:

        cursor.execute("""
            SELECT fullname, email, phone
            FROM register
            WHERE email = %s
        """, [email])

        user_data = cursor.fetchone()

    # If user record does not exist
    if not user_data:
        return redirect('login')

    fullname = user_data[0]
    user_email = user_data[1]
    phone = user_data[2]

    context = {
        'fullname': fullname,
        'email': user_email,
        'phone': phone      
    }

    return render(request, 'core/profile.html', context)

