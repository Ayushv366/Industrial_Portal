from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (
    ApprovalAndComplianceForm,
    IndustryProfileForm,
    RegistrationForm,
    SupportServiceRequestForm,
)
from .models import ApprovalAndCompliance, IndustryProfile, SupportServiceRequest


# Show a public overview and portal-wide record counts.
def home(request):
    context = {
        'industry_count': IndustryProfile.objects.count(),
        'approval_count': ApprovalAndCompliance.objects.count(),
        'support_count': SupportServiceRequest.objects.count(),
    }
    return render(request, 'core/home.html', context)


# Register a user and sign them in.
def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('dashboard')
    return render(request, 'core/register.html', {'form': form})


# Sign in an industry user.
def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('dashboard')
    return render(request, 'core/login.html', {'form': form})


# Sign out after a CSRF-protected POST request.
def user_logout(request):
    if request.method == 'POST':
        logout(request)
        return redirect('home')
    return redirect('dashboard')


# Show the signed-in user's profiles and requests.
@login_required
def dashboard(request):
    request.session['last_visited_section'] = 'dashboard'
    context = {
        'industries': IndustryProfile.objects.filter(owner=request.user),
        'approval_items': ApprovalAndCompliance.objects.filter(
            industry__owner=request.user
        ),
        'support_requests': SupportServiceRequest.objects.filter(
            industry__owner=request.user
        ),
        'last_section': request.session['last_visited_section'],
        'previous_cookie': request.COOKIES.get('portal_last_section', 'Not set yet'),
    }
    response = render(request, 'core/dashboard.html', context)
    response.set_cookie('portal_last_section', 'dashboard', max_age=60 * 60 * 24 * 30)
    return response


# Save a new industry profile for the signed-in user.
@login_required
def add_industry(request):
    form = IndustryProfileForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        industry = form.save(commit=False)
        industry.owner = request.user
        industry.save()
        return redirect('dashboard')
    return render(
        request,
        'core/form_page.html',
        {'form': form, 'title': 'Register an industry', 'button_text': 'Save profile'},
    )


# Save an approval or compliance request and its optional file.
@login_required
def add_approval(request):
    form = ApprovalAndComplianceForm(
        request.POST or None,
        request.FILES or None,
        user=request.user,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('dashboard')
    return render(
        request,
        'core/form_page.html',
        {
            'form': form,
            'title': 'Submit approval or compliance item',
            'button_text': 'Submit item',
        },
    )


# Save a support scheme request and its optional file.
@login_required
def add_support_request(request):
    form = SupportServiceRequestForm(
        request.POST or None,
        request.FILES or None,
        user=request.user,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('dashboard')
    return render(
        request,
        'core/form_page.html',
        {
            'form': form,
            'title': 'Request a support service',
            'button_text': 'Submit request',
        },
    )


# Show an approval only when it belongs to the signed-in user.
@login_required
def approval_detail(request, pk):
    item = get_object_or_404(
        ApprovalAndCompliance, pk=pk, industry__owner=request.user
    )
    return render(request, 'core/request_detail.html', {'item': item})


# Sign in staff officers only.
def admin_login_view(request):
    if request.method == 'POST':
        user = authenticate(
            request,
            username=request.POST.get('username'),
            password=request.POST.get('password'),
        )
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        messages.error(request, 'Invalid credentials or this account is not an officer.')
    return render(request, 'core/admin_login.html')


# Show portal-wide records, filters, and officer work counts.
@login_required(login_url='admin_login')
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied. This page is for officers only.')
        return redirect('home')

    companies = IndustryProfile.objects.all().order_by('-created_at')
    status = request.GET.get('status', '').strip()
    district = request.GET.get('district', '').strip()
    doc_status = request.GET.get('doc_verification_status', '').strip()
    service_category = request.GET.get('service_category', '').strip()

    if status:
        companies = companies.filter(
            Q(approval_items__status=status) | Q(support_requests__status=status)
        ).distinct()
    if district:
        companies = companies.filter(district__icontains=district)
    if doc_status:
        companies = companies.filter(
            Q(approval_items__doc_verification_status=doc_status)
            | Q(support_requests__doc_verification_status=doc_status)
        ).distinct()
    if service_category:
        companies = companies.filter(
            approval_items__service_category=service_category
        ).distinct()

    context = {
        'companies': companies,
        'status_filter': status,
        'district_filter': district,
        'doc_verification_status_filter': doc_status,
        'service_category_filter': service_category,
        'doc_verification_statuses': ApprovalAndCompliance.DOC_VERIFICATION_STATUSES,
        'service_categories': ApprovalAndCompliance.SERVICE_CATEGORY_CHOICES,
        'total_industries': IndustryProfile.objects.count(),
        'pending_approvals': ApprovalAndCompliance.objects.filter(
            status=ApprovalAndCompliance.PENDING
        ).count(),
        'unverified_documents': (
            ApprovalAndCompliance.objects.filter(
                is_doc_verified=False,
                supporting_document__isnull=False,
            )
            .exclude(supporting_document='')
            .count()
            + SupportServiceRequest.objects.filter(
                is_doc_verified=False,
                supporting_document__isnull=False,
            )
            .exclude(supporting_document='')
            .count()
        ),
        'approved_requests': (
            ApprovalAndCompliance.objects.filter(
                status=ApprovalAndCompliance.APPROVED
            ).count()
            + SupportServiceRequest.objects.filter(
                status=SupportServiceRequest.SANCTIONED
            ).count()
        ),
        'pending_support_requests': SupportServiceRequest.objects.filter(
            status__in=[
                SupportServiceRequest.APPLIED,
                SupportServiceRequest.UNDER_REVIEW,
            ]
        ).count(),
    }
    return render(request, 'core/admin_dashboard.html', context)


# Verify documents or update a company's approval and support records.
@login_required(login_url='admin_login')
def admin_company_detail(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Access denied. This page is for officers only.')
        return redirect('home')

    company = get_object_or_404(IndustryProfile, pk=pk)
    if request.method == 'POST':
        item_type = request.POST.get('item_type')
        action = request.POST.get('action')
        remarks = request.POST.get('remarks', '').strip()

        if item_type == 'approval':
            record_model = ApprovalAndCompliance
            remarks_field = 'remarks'
            approved_status = ApprovalAndCompliance.APPROVED
            action_required_status = ApprovalAndCompliance.ACTION_REQUIRED
        elif item_type == 'support':
            record_model = SupportServiceRequest
            remarks_field = 'notes'
            approved_status = SupportServiceRequest.SANCTIONED
            action_required_status = SupportServiceRequest.ACTION_REQUIRED
        else:
            messages.error(request, 'Choose a valid record to update.')
            return redirect('admin_company_detail', pk=company.pk)

        record = get_object_or_404(
            record_model,
            pk=request.POST.get('item_id'),
            industry=company,
        )

        if action == 'verify':
            doc_status = request.POST.get('doc_verification_status')
            valid_doc_statuses = [
                choice[0] for choice in ApprovalAndCompliance.DOC_VERIFICATION_STATUSES
            ]
            if (
                doc_status not in valid_doc_statuses
                or doc_status == ApprovalAndCompliance.PENDING_VERIFICATION
            ):
                messages.error(request, 'Choose a valid document verification status.')
            else:
                record.doc_verification_status = doc_status
                record.is_doc_verified = (
                    doc_status == ApprovalAndCompliance.VERIFIED_AUTHENTIC
                )
                record.verified_by = request.user
                record.verified_at = timezone.now()
                setattr(record, remarks_field, remarks)
                record.save()
                messages.success(request, 'Document verification was saved.')
        elif action == 'approve':
            if not record.is_doc_verified:
                messages.warning(
                    request,
                    'Please verify the supporting document before approving this request.',
                )
            else:
                record.status = approved_status
                if remarks:
                    setattr(record, remarks_field, remarks)
                record.save()
                messages.success(request, 'Request approved.')
        elif action == 'request_action':
            record.status = action_required_status
            if remarks:
                setattr(record, remarks_field, remarks)
            record.save()
            messages.success(request, 'Action was requested for this record.')
        else:
            messages.error(request, 'Choose a valid action for this record.')
        return redirect('admin_company_detail', pk=company.pk)

    doc_statuses = [
        status
        for status in ApprovalAndCompliance.DOC_VERIFICATION_STATUSES
        if status[0] != ApprovalAndCompliance.PENDING_VERIFICATION
    ]
    context = {
        'company': company,
        'approval_items': company.approval_items.all(),
        'support_requests': company.support_requests.all(),
        'doc_verification_statuses': doc_statuses,
    }
    return render(request, 'core/admin_company_detail.html', context)
