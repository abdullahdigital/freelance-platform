from .models import FreelancerProfile

def user_profile(request):
    if request.user.is_authenticated:
        profile = FreelancerProfile.objects.filter(user=request.user).first()
        return {'profile': profile}
    return {}
