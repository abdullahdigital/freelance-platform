from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.sign_up, name='signup'),
    path('login/', views.email_login, name='login'),
    path('logout/', views.logut, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('gigs/<slug:category_slug>/', views.view_gigs, name='view_gigs'),
    path('profile/<int:user_id>/', views.profile_detail, name='profile_detail'),
    path('rate_freelancer/', views.rate_freelancer, name='rate_freelancer'),
    path('search/', views.search_results, name='search_results'),
    path('contact/', views.contact, name='contact'),
    path('about/', views.about, name='about'),
    path('hire-me/', views.hire_me, name='hire_me'),
    path('export/csv/', views.export_to_csv, name='export_to_csv'),
    path('submit-complaint/', views.complaint_submit, name='complaint_submit'),
    path('export_all_complaints/', views.export_all_complaints_to_csv, name='export_all_complaints'),
]