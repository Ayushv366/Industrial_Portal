from django.db import models
from django.contrib.auth.models import User


class IndustryProfile(models.Model):
    """A company profile owned by one built-in Django user."""

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='industries')
    company_name = models.CharField(max_length=150)
    sector = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name


class ApprovalAndCompliance(models.Model):
    """An approval or compliance item that belongs to an industry profile."""

    APPROVAL = 'APPROVAL'
    COMPLIANCE = 'COMPLIANCE'
    REQUEST_TYPES = [
        (APPROVAL, 'Approval'),
        (COMPLIANCE, 'Compliance'),
    ]
    PENDING = 'PENDING'
    APPROVED = 'APPROVED'
    ACTION_REQUIRED = 'ACTION_REQUIRED'
    STATUSES = [
        (PENDING, 'Pending'),
        (APPROVED, 'Approved'),
        (ACTION_REQUIRED, 'Action required'),
    ]
    SERVICE_CATEGORY_CHOICES = (
        ('Fire Safety NOC', 'Fire Safety NOC'),
        ('Pollution Control Board (PCB) Consent', 'Pollution Control Board (PCB) Consent'),
        ('Factory License & Registration', 'Factory License & Registration'),
        ('Building Plan & Structural Approval', 'Building Plan & Structural Approval'),
        ('Electrical Safety Clearance', 'Electrical Safety Clearance'),
        ('Boiler & Pressure Vessel Inspection', 'Boiler & Pressure Vessel Inspection'),
        ('Trade & Municipal License', 'Trade & Municipal License'),
        ('Land Use / Zoning Clearance', 'Land Use / Zoning Clearance'),
        ('Other Government Approval', 'Other Government Approval'),
    )
    PENDING_VERIFICATION = 'PENDING'
    VERIFIED_AUTHENTIC = 'VERIFIED'
    FLAGGED_DISCREPANCY = 'FLAGGED'
    DOC_VERIFICATION_STATUSES = (
        (PENDING_VERIFICATION, 'Pending Verification'),
        (VERIFIED_AUTHENTIC, 'Verified Authentic'),
        (FLAGGED_DISCREPANCY, 'Flagged / Discrepancy'),
    )

    industry = models.ForeignKey(
        IndustryProfile, on_delete=models.CASCADE, related_name='approval_items'
    )
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPES)
    service_category = models.CharField(
        max_length=100,
        choices=SERVICE_CATEGORY_CHOICES,
        default='Other Government Approval',
    )
    title = models.CharField(max_length=150)
    document_number = models.CharField(max_length=100, blank=True)
    supporting_document = models.FileField(
        upload_to='approval_docs/', blank=True, null=True
    )
    is_doc_verified = models.BooleanField(default=False)
    doc_verification_status = models.CharField(
        max_length=30,
        choices=DOC_VERIFICATION_STATUSES,
        default=PENDING_VERIFICATION,
    )
    verified_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='verified_approvals',
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUSES, default=PENDING)
    remarks = models.TextField(blank=True)

    def __str__(self):
        return self.title


class SupportServiceRequest(models.Model):
    """A government support service request for an industry profile."""

    APPLIED = 'APPLIED'
    UNDER_REVIEW = 'UNDER_REVIEW'
    SANCTIONED = 'SANCTIONED'
    ACTION_REQUIRED = 'ACTION_REQUIRED'
    STATUSES = [
        (APPLIED, 'Applied'),
        (UNDER_REVIEW, 'Under review'),
        (SANCTIONED, 'Sanctioned'),
        (ACTION_REQUIRED, 'Action required'),
    ]
    SCHEME_CHOICES = (
        ('MSME Capital Investment Subsidy', 'MSME Capital Investment Subsidy'),
        ('Industrial Power Tariff Concession', 'Industrial Power Tariff Concession'),
        ('Export Promotion & Logistics Grant', 'Export Promotion & Logistics Grant'),
        ('Single-Window Fast-Track Clearance', 'Single-Window Fast-Track Clearance'),
        ('Green Energy & Solar Adoption Incentive', 'Green Energy & Solar Adoption Incentive'),
        ('Workforce Skill Development Grant', 'Workforce Skill Development Grant'),
        ('Other Support Scheme', 'Other Support Scheme'),
    )

    industry = models.ForeignKey(
        IndustryProfile, on_delete=models.CASCADE, related_name='support_requests'
    )
    scheme_name = models.CharField(max_length=150, choices=SCHEME_CHOICES)
    applied_on = models.DateField()
    supporting_document = models.FileField(
        upload_to='support_docs/', blank=True, null=True
    )
    is_doc_verified = models.BooleanField(default=False)
    doc_verification_status = models.CharField(
        max_length=30,
        choices=ApprovalAndCompliance.DOC_VERIFICATION_STATUSES,
        default=ApprovalAndCompliance.PENDING_VERIFICATION,
    )
    verified_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='verified_support_requests',
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default=APPLIED)
    notes = models.TextField(blank=True)

    def __str__(self):
        return self.scheme_name
