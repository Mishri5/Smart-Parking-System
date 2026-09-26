from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login


def register(request):
    return render(request, 'accounts/register.html')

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

            return redirect('home')

        else:
            print("Invalid username or password")

    return render(request, 'accounts/login.html')

def home(request):
    return render(request, 'smartparking/core/home.html')