from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import MyUser, FreelancerProfile, Category, Contact, FAQ, HireRequest, Complaint, Rating
import csv
from django.http import HttpResponse

class MyUserAdmin(UserAdmin):
    model = MyUser
    list_display = ('email', 'username', 'phone_number', 'user_type', 'is_staff', 'is_superuser')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('username', 'phone_number', 'user_type')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'phone_number', 'user_type', 'password1', 'password2'),
        }),
    )
    search_fields = ('email', 'username')
    ordering = ('email',)

admin.site.register(MyUser, MyUserAdmin)

@admin.register(FreelancerProfile)
class FreelancerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'bio', 'skills', 'hourly_rate', 'portfolio_link', 'languages')
    search_fields = ['user__username', 'skills', 'languages']
    list_filter = ['categories']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    list_filter = ('name',)
    fields = ('name', 'image', 'details')

@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'email', 'subject', 'message')
    ordering = ('-created_at',)

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question',)
    search_fields = ('question',)

def export_to_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=hire_requests.csv'
    writer = csv.writer(response)
    writer.writerow(['Employer Name', 'Freelancer', 'Phone Number', 'Message', 'Created At'])
    for request in queryset:
        writer.writerow([request.employer_name, request.freelancer.username, request.phone_number, request.message, request.created_at])
    return response

export_to_csv.short_description = 'Export Selected to CSV'

@admin.register(HireRequest)
class HireRequestAdmin(admin.ModelAdmin):
    list_display = ('employer_name', 'freelancer', 'phone_number', 'message', 'created_at')
    actions = [export_to_csv]
    change_list_template = 'admin/freelance/hire_request/change_list.html'

def export_complaints_to_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=complaints.csv'
    writer = csv.writer(response)
    writer.writerow(['Name', 'Phone Number', 'Email', 'Message', 'Submitted At'])
    for complaint in queryset:
        writer.writerow([complaint.name, complaint.phone_number, complaint.email, complaint.message, complaint.submitted_at])
    return response

export_complaints_to_csv.short_description = 'Export Selected Complaints to CSV'

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone_number', 'email', 'submitted_at')
    actions = [export_complaints_to_csv]
    change_list_template = 'admin/freelance/complaint/change_list.html'

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('freelancer', 'employer', 'stars', 'created_at')
    list_filter = ('freelancer', 'employer', 'stars')
