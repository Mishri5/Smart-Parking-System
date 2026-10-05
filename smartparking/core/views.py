from django.shortcuts import render
from django.contrib.auth.decorators import login_required


def home(request):
    return render(request, 'core/user_dashboard.html')


@login_required
def user_dashboard(request):

    user = request.user
    return render(request, 'core/user_dashboard.html', {'current_user': user})

@login_required
def profile(request):
    return render(request, 'core/profile.html')

