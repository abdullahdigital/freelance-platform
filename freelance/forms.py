from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import MyUser
from django.contrib.auth.password_validation import validate_password

class SignUpForm(UserCreationForm):
    user_type = forms.ChoiceField(choices=MyUser.USER_TYPE_CHOICES, required=True, help_text='Select the type of user.')

    class Meta:
        model = MyUser
        fields = ('email', 'username', 'phone_number', 'user_type', 'password1', 'password2')

    def clean_password1(self):
        password1 = self.cleaned_data.get('password1')
        if password1:
            # Apply basic validation for simplicity, or remove this if too strict
            validate_password(password1)  # You can customize or remove this line
        return password1



# Define EmailLoginForm if needed
class EmailLoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

#profile
from django import forms
from .models import FreelancerProfile, Category

class FreelancerProfileForm(forms.ModelForm):
    class Meta:
        model = FreelancerProfile
        fields = ['profile_image', 'bio', 'skills', 'experience', 'hourly_rate', 'services', 'portfolio_link', 'languages', 'certifications', 'categories']
        widgets = {
            'categories': forms.CheckboxSelectMultiple(),
        }


# Contact.py
from django import forms
from .models import Contact

class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['name', 'email', 'subject', 'message']
        
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Your Email'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Subject'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Your Message'}),
        }
#hire me
from django import forms
from .models import HireRequest

class HireRequestForm(forms.ModelForm):
    class Meta:
        model = HireRequest
        fields = ['employer_name', 'phone_number', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3}),
        }

# complaint.py
from django import forms
from .models import Complaint

class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['name', 'phone_number', 'email', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'message': forms.Textarea(attrs={'class': 'form-control'}),
        }

