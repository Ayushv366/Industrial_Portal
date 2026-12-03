from datetime import date
import tempfile
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from .models import ApprovalAndCompliance, IndustryProfile, SupportServiceRequest


class PortalTests(TestCase):
    """Check the main public, authentication, and model behaviors."""

    def setUp(self):
        self.user = User.objects.create_user(username='owner', password='simple-pass-123')
        self.industry = IndustryProfile.objects.create(
            owner=self.user,
            company_name='Example Works',
            sector='Manufacturing',
            district='Central',
        )

    def test_home_page_returns_success(self):
        """The public home page should be available without signing in."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_industry_related_records_are_created(self):
        """Approval and support records should link to their industry."""
        approval = ApprovalAndCompliance.objects.create(
            industry=self.industry,
            request_type=ApprovalAndCompliance.APPROVAL,
            title='Factory permit',
            due_date=date(2027, 1, 15),
        )
        support = SupportServiceRequest.objects.create(
            industry=self.industry,
            scheme_name='Small Industry Assistance',
            applied_on=date(2026, 11, 30),
        )
        self.assertEqual(approval.industry, self.industry)
        self.assertEqual(support.industry, self.industry)

    def test_dashboard_redirects_when_user_is_logged_out(self):
        """A private dashboard request should redirect to the login page."""
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('dashboard')}"
        )

    def test_login_redirects_to_dashboard(self):
        """A valid login should redirect to the user's dashboard."""
        response = self.client.post(
            reverse('login'),
            {'username': 'owner', 'password': 'simple-pass-123'},
        )
        self.assertRedirects(response, reverse('dashboard'))

    def test_signed_in_pages_render(self):
        """The dashboard, entry forms, and approval detail should render for an owner."""
        approval = ApprovalAndCompliance.objects.create(
            industry=self.industry,
            request_type=ApprovalAndCompliance.APPROVAL,
            title='Factory permit',
            due_date=date(2027, 1, 15),
        )
        self.client.force_login(self.user)
        urls = [
            reverse('dashboard'),
            reverse('industry_add'),
            reverse('approval_add'),
            reverse('support_add'),
            reverse('approval_detail', args=[approval.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_non_staff_cannot_access_admin_dashboard(self):
        """A signed-in non-staff user should be sent back to the public home page."""
        self.client.force_login(self.user)
        response = self.client.get(reverse('admin_dashboard'))
        self.assertRedirects(response, reverse('home'))

    def test_staff_can_access_admin_dashboard(self):
        """A staff user should be able to view the officer dashboard."""
        staff_user = User.objects.create_user(
            username='officer', password='simple-pass-123', is_staff=True
        )
        self.client.force_login(staff_user)
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_officer_must_verify_approval_document_before_approving(self):
        """An approval cannot be approved until its document is verified."""
        officer = User.objects.create_user(
            username='officer', password='simple-pass-123', is_staff=True
        )
        approval = ApprovalAndCompliance.objects.create(
            industry=self.industry,
            request_type=ApprovalAndCompliance.APPROVAL,
            title='Fire safety permit',
            due_date=date(2027, 1, 15),
        )
        self.client.force_login(officer)

        self.client.post(
            reverse('admin_company_detail', args=[self.industry.pk]),
            {
                'item_type': 'approval',
                'item_id': approval.pk,
                'action': 'approve',
            },
        )
        approval.refresh_from_db()
        self.assertEqual(approval.status, ApprovalAndCompliance.PENDING)

        self.client.post(
            reverse('admin_company_detail', args=[self.industry.pk]),
            {
                'item_type': 'approval',
                'item_id': approval.pk,
                'action': 'verify',
                'doc_verification_status': ApprovalAndCompliance.VERIFIED_AUTHENTIC,
                'remarks': 'Document checked.',
            },
        )
        approval.refresh_from_db()
        self.assertTrue(approval.is_doc_verified)
        self.assertEqual(approval.verified_by, officer)
        self.assertIsNotNone(approval.verified_at)

        self.client.post(
            reverse('admin_company_detail', args=[self.industry.pk]),
            {
                'item_type': 'approval',
                'item_id': approval.pk,
                'action': 'approve',
            },
        )
        approval.refresh_from_db()
        self.assertEqual(approval.status, ApprovalAndCompliance.APPROVED)

    def test_officer_can_verify_and_approve_support_request(self):
        """Support requests use the same document verification requirement."""
        officer = User.objects.create_user(
            username='officer', password='simple-pass-123', is_staff=True
        )
        support = SupportServiceRequest.objects.create(
            industry=self.industry,
            scheme_name='MSME Capital Investment Subsidy',
            applied_on=date(2026, 11, 30),
        )
        self.client.force_login(officer)

        self.client.post(
            reverse('admin_company_detail', args=[self.industry.pk]),
            {
                'item_type': 'support',
                'item_id': support.pk,
                'action': 'verify',
                'doc_verification_status': ApprovalAndCompliance.VERIFIED_AUTHENTIC,
                'remarks': 'Document checked.',
            },
        )
        support.refresh_from_db()
        self.assertTrue(support.is_doc_verified)
        self.assertEqual(support.verified_by, officer)
        self.assertIsNotNone(support.verified_at)

        self.client.post(
            reverse('admin_company_detail', args=[self.industry.pk]),
            {
                'item_type': 'support',
                'item_id': support.pk,
                'action': 'approve',
            },
        )
        support.refresh_from_db()
        self.assertEqual(support.status, SupportServiceRequest.SANCTIONED)

    def test_approval_form_saves_uploaded_document(self):
        """A submitted approval form should store its uploaded supporting file."""
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as media_directory:
            with override_settings(MEDIA_ROOT=media_directory):
                response = self.client.post(
                    reverse('approval_add'),
                    {
                        'industry': self.industry.pk,
                        'request_type': ApprovalAndCompliance.APPROVAL,
                        'service_category': 'Fire Safety NOC',
                        'title': 'Fire safety permit',
                        'document_number': 'DOC-100',
                        'due_date': '2027-01-15',
                        'remarks': '',
                        'supporting_document': SimpleUploadedFile(
                            'permit.txt',
                            b'approval supporting document',
                            content_type='text/plain',
                        ),
                    },
                )
                self.assertRedirects(response, reverse('dashboard'))
                approval = ApprovalAndCompliance.objects.get(title='Fire safety permit')
                self.assertEqual(approval.document_number, 'DOC-100')
                self.assertEqual(
                    approval.supporting_document.name,
                    'approval_docs/permit.txt',
                )

    def test_officer_company_detail_shows_verification_controls(self):
        """The officer detail page should render controls for both record types."""
        officer = User.objects.create_user(
            username='officer', password='simple-pass-123', is_staff=True
        )
        ApprovalAndCompliance.objects.create(
            industry=self.industry,
            request_type=ApprovalAndCompliance.APPROVAL,
            title='Fire safety permit',
            due_date=date(2027, 1, 15),
        )
        SupportServiceRequest.objects.create(
            industry=self.industry,
            scheme_name='MSME Capital Investment Subsidy',
            applied_on=date(2026, 11, 30),
        )
        self.client.force_login(officer)

        response = self.client.get(
            reverse('admin_company_detail', args=[self.industry.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Approve Request')
        self.assertContains(response, 'No document uploaded')
