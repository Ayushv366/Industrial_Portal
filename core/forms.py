from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import ApprovalAndCompliance, IndustryProfile, SupportServiceRequest


class RegistrationForm(UserCreationForm):
    """Collect a username and password for a new portal account."""

    class Meta:
        model = User
        fields = ('username',)


class IndustryProfileForm(forms.ModelForm):
    """Collect the company details needed to create an industry profile."""

    class Meta:
        model = IndustryProfile
        fields = ('company_name', 'sector', 'district')


class ApprovalAndComplianceForm(forms.ModelForm):
    """Collect an approval or compliance item for the signed-in user's industry."""

    class Meta:
        model = ApprovalAndCompliance
        fields = (
            'industry',
            'request_type',
            'service_category',
            'title',
            'document_number',
            'supporting_document',
            'due_date',
            'remarks',
        )
        widgets = {'due_date': forms.DateInput(attrs={'type': 'date'})}

    # Limit the industry choices to profiles owned by the signed-in user.
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['industry'].queryset = IndustryProfile.objects.filter(owner=user)


class SupportServiceRequestForm(forms.ModelForm):
    """Collect a scheme application for the signed-in user's industry."""

    class Meta:
        model = SupportServiceRequest
        fields = ('industry', 'scheme_name', 'supporting_document', 'applied_on', 'notes')
        widgets = {'applied_on': forms.DateInput(attrs={'type': 'date'})}

    # Limit the industry choices to profiles owned by the signed-in user.
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['industry'].queryset = IndustryProfile.objects.filter(owner=user)
