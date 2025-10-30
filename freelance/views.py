# freelance/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from .forms import SignUpForm, EmailLoginForm

#home
from django.core.paginator import Paginator
from django.shortcuts import render
from .models import Category

def home(request):
    categories = Category.objects.all().order_by('name')  # Retrieve all categories
    paginator = Paginator(categories, 12)  # Show 12 categories per page
    
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)  # Get the categories for the current page

    return render(request, 'freelance/home.html', {'page_obj': page_obj})


#gigs.py
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404
from .models import Category, FreelancerProfile

def view_gigs(request, category_slug):
    # Get the category by slug
    category = get_object_or_404(Category, slug=category_slug)
    
    # Get profiles that have this category
    profiles = FreelancerProfile.objects.filter(categories=category).order_by('user__username')
    
    # Paginate the profiles, showing 6 per page (adjust as needed)
    paginator = Paginator(profiles, 12)  # 6 profiles per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'page_obj': page_obj,  # Pass the page_obj to the template
    }
    return render(request, 'freelance/view_gigs.html', context)

# hire me
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import HireRequestForm
from .models import HireRequest

def hire_me(request):
    if request.method == 'POST':
        form = HireRequestForm(request.POST)
        if form.is_valid():
            freelancer_id = request.POST.get('freelancer_id')
            form.instance.freelancer_id = freelancer_id
            form.save()
            messages.success(request, 'Your request has been sent successfully!')
            return redirect('profile_detail', user_id=freelancer_id)
        else:
            messages.error(request, 'There was an error with your submission. Please try again.')
    return redirect('home')  # Redirect to a different page if not POST request

#csv
from django.http import HttpResponse
import csv
from .models import HireRequest

def export_to_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=hire_requests.csv'
    writer = csv.writer(response)
    writer.writerow(['Employer Name', 'Freelancer', 'Phone Number', 'Message', 'Created At'])
    for request in HireRequest.objects.all():
        writer.writerow([request.employer_name, request.freelancer.username, request.phone_number, request.message, request.created_at])
    return response



from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404, render
from django.db.models import Avg
from .models import FreelancerProfile, Rating

@csrf_exempt
def rate_freelancer(request):
    if request.method == 'POST':
        freelancer_id = request.POST.get('freelancer_id')
        stars = request.POST.get('stars')
        freelancer = get_object_or_404(FreelancerProfile, id=freelancer_id)

        # Check if employer has already rated this freelancer
        if Rating.objects.filter(freelancer=freelancer, employer=request.user).exists():
            return JsonResponse({'status': 'error', 'message': 'You have already rated this freelancer.'}, status=400)

        # Create a new rating
        Rating.objects.create(freelancer=freelancer, employer=request.user, stars=stars)

        # Calculate the average rating
        average_rating = freelancer.ratings.aggregate(Avg('stars'))['stars__avg'] or 0

        return JsonResponse({'status': 'success', 'average_rating': average_rating})

    return JsonResponse({'status': 'error', 'message': 'Invalid request method.'}, status=400)

def profile_detail(request, user_id):
    profile = get_object_or_404(FreelancerProfile, user__id=user_id)
    average_rating = profile.ratings.aggregate(Avg('stars'))['stars__avg'] or 0

    context = {
        'profile': profile,
        'average_rating': average_rating,
        'rating_range': range(1, 6),  # Pass the range for stars (1-5)
    }
    return render(request, 'freelance/profile_detail.html', context)



#auth
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login
from .forms import SignUpForm

def sign_up(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Log in the user after signup
            messages.success(request, 'Sign up successful! You are now logged in.')
            return redirect('home')  # Redirect to a success page
        else:
            error_messages = set()  # Use a set to avoid duplicate messages
            for field, errors in form.errors.items():
                for error in errors:
                    if field == 'password2' and error in error_messages:
                        # Skip duplicate error for password2
                        continue
                    if field == 'non_field_errors':
                        messages.error(request, f"Error: {error}")
                    else:
                        messages.error(request, f"{form.fields[field].label}: {error}")
                    error_messages.add(error)  # Add to set to track duplicates
    else:
        form = SignUpForm()
    
    return render(request, 'freelance/signup.html', {'form': form})
#logout
from django.contrib.auth import logout
def logut(request):
    logout(request)  # Logs out the user
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')  # Redirect to home or another page after logout

#login
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from .forms import EmailLoginForm

def email_login(request):
    if request.method == 'POST':
        form = EmailLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            
            # Authenticate the user
            user = authenticate(request, username=email, password=password)
            if user is not None:
                # Log in the user
                login(request, user)
                
                # Add success message
                messages.success(request, 'Login successful!')
                
                return redirect('home')  # Redirect to a named URL
            else:
                # Invalid login
                form.add_error(None, 'Invalid email or password.')
    else:
        form = EmailLoginForm()
    return render(request, 'freelance/login.html', {'form': form})


#profile
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import FreelancerProfile, Category
from .forms import FreelancerProfileForm
from django.contrib import messages

@login_required
def profile(request):
    user = request.user
    profile, created = FreelancerProfile.objects.get_or_create(user=user)
    categories = Category.objects.all()

    if request.method == 'POST':
        form = FreelancerProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = FreelancerProfileForm(instance=profile)

    context = {
        'form': form,
        'profile': profile,
        'categories': categories,
    }
    return render(request, 'freelance/profile.html', context)

#search
from django.shortcuts import render
from .models import FreelancerProfile, Category
from django.db.models import Q

def search_results(request):
    query = request.GET.get('q', '').strip()

    profiles = []
    categories = []

    if query:
        # Filter by the `user_type` in the `FreelancerProfile` model
        profiles = FreelancerProfile.objects.filter(
            Q(user__username__icontains=query) |
            Q(bio__icontains=query) |
            Q(skills__icontains=query) |
            Q(services__icontains=query),
            user__user_type='freelancer'  # Ensure only freelancer profiles are fetched
        )

        # Filter categories based on the search query
        categories = Category.objects.filter(name__icontains=query)

    context = {
        'query': query,
        'categories': categories,
        'profiles': profiles,
    }
    
    return render(request, 'freelance/search_results.html', context)



# Contact.py
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ContactForm

def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()  # Save the contact form to the database
            messages.success(request, 'Your message has been sent successfully!')
            return redirect('contact')
    else:
        form = ContactForm()
    
    return render(request, 'freelance/contact.html', {'form': form})

#faq and about
from django.shortcuts import render
from .models import FAQ

def about(request):
    faqs = FAQ.objects.all()
    return render(request, 'freelance/about.html', {'faqs': faqs})

#complaint
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect  # CSRF protection
from .models import Complaint
import logging

logger = logging.getLogger(__name__)  # Set up logging to capture errors

@csrf_protect  # Enforce CSRF protection in production
def complaint_submit(request):
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            name = request.POST.get('name')
            phone_number = request.POST.get('phone_number')
            email = request.POST.get('email')
            message = request.POST.get('message')

            # Validate the input data (optional but recommended)
            if not all([name, phone_number, email, message]):
                return JsonResponse({'error': 'All fields are required.'}, status=400)

            # Save the complaint in the database
            complaint = Complaint(name=name, phone_number=phone_number, email=email, message=message)
            complaint.save()

            # Send a JSON response back to the AJAX call
            return JsonResponse({'success': 'Complaint submitted successfully!'})

        except Exception as e:
            logger.error(f"Error submitting complaint: {e}")  # Log the error for debugging
            return JsonResponse({'error': 'An internal error occurred. Please try again later.'}, status=500)

    return JsonResponse({'error': 'Invalid request'}, status=400)


#csv for complaint
from django.http import HttpResponse
import csv
from .models import Complaint

# View to export all complaints
def export_all_complaints_to_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=all_complaints.csv'
    writer = csv.writer(response)
    writer.writerow(['Name', 'Phone Number', 'Email', 'Message', 'Submitted At'])
    for complaint in Complaint.objects.all():
        writer.writerow([complaint.name, complaint.phone_number, complaint.email, complaint.message, complaint.submitted_at])
    return response

