from datetime import date, datetime, timezone as datetime_timezone

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify
from django.contrib.auth.models import User

from core.models import ApprovalAndCompliance, IndustryProfile, SupportServiceRequest


class Command(BaseCommand):
    help = 'Create realistic sample users, industries, approvals, and support requests.'

    def handle(self, *args, **options):
        # Do not create the public demo accounts outside local development.
        if not settings.DEBUG:
            raise CommandError('Demo data can only be seeded when DEBUG=True.')

        # Create the officer and industry accounts used by the demo.
        account_details = [
            ('admin_chief', 'Admin@123', 'Chief Nodal Officer', True, True),
            ('officer_fire', 'Officer@123', 'Fire & Safety Officer', True, False),
            ('officer_env', 'Officer@123', 'Pollution & Compliance Officer', True, False),
            ('rajesh_steel', 'User@123', 'Industry Owner', False, False),
            ('priya_textiles', 'User@123', 'Industry Owner', False, False),
            ('vikram_pharma', 'User@123', 'Industry Owner', False, False),
            ('anita_solar', 'User@123', 'Industry Owner', False, False),
        ]
        users = {}
        for username, password, role, is_staff, is_superuser in account_details:
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    'is_staff': is_staff,
                    'is_superuser': is_superuser,
                },
            )
            user.is_staff = is_staff
            user.is_superuser = is_superuser
            user.set_password(password)
            user.save()
            users[username] = user

        # Create each sample industry and give it a realistic registration date.
        industry_details = [
            (
                'rajesh_steel',
                'Apex Steel Works',
                'Manufacturing',
                'Kanpur',
                datetime(2022, 4, 18, 9, 0, tzinfo=datetime_timezone.utc),
            ),
            (
                'priya_textiles',
                'Ganga Textiles Pvt Ltd',
                'Textiles',
                'Lucknow',
                datetime(2023, 2, 6, 9, 0, tzinfo=datetime_timezone.utc),
            ),
            (
                'vikram_pharma',
                'Nova MedTech Pharma',
                'Pharmaceuticals',
                'Noida',
                datetime(2024, 7, 22, 9, 0, tzinfo=datetime_timezone.utc),
            ),
            (
                'anita_solar',
                'Surya Green Energy',
                'Renewable Energy',
                'Varanasi',
                datetime(2025, 1, 13, 9, 0, tzinfo=datetime_timezone.utc),
            ),
        ]
        industries = {}
        for username, company_name, sector, district, registered_at in industry_details:
            industry, _ = IndustryProfile.objects.get_or_create(
                owner=users[username],
                company_name=company_name,
                defaults={
                    'sector': sector,
                    'district': district,
                },
            )
            industry.company_name = company_name
            industry.sector = sector
            industry.district = district
            industry.save()
            IndustryProfile.objects.filter(pk=industry.pk).update(
                created_at=registered_at
            )
            industry.refresh_from_db()
            industries[username] = industry

        # Add approval examples in approved, pending, and action-required states.
        approval_details = [
            {
                'owner': 'rajesh_steel',
                'title': 'Apex Steel Fire Safety NOC',
                'category': 'Fire Safety NOC',
                'number': 'FS-KNP-2024-0182',
                'due_date': date(2026, 10, 15),
                'status': ApprovalAndCompliance.APPROVED,
                'doc_status': ApprovalAndCompliance.VERIFIED_AUTHENTIC,
                'verified_by': 'officer_fire',
                'verified_at': datetime(2026, 8, 18, 11, 30, tzinfo=datetime_timezone.utc),
                'remarks': 'Fire safety layout and equipment list verified.',
            },
            {
                'owner': 'priya_textiles',
                'title': 'Ganga Textiles PCB Consent',
                'category': 'Pollution Control Board (PCB) Consent',
                'number': 'PCB-LKO-2024-0641',
                'due_date': date(2026, 11, 30),
                'status': ApprovalAndCompliance.APPROVED,
                'doc_status': ApprovalAndCompliance.VERIFIED_AUTHENTIC,
                'verified_by': 'officer_env',
                'verified_at': datetime(2026, 9, 2, 10, 15, tzinfo=datetime_timezone.utc),
                'remarks': 'Consent conditions reviewed and accepted.',
            },
            {
                'owner': 'vikram_pharma',
                'title': 'Nova Pharma Factory License',
                'category': 'Factory License & Registration',
                'number': 'FL-NOI-2026-1024',
                'due_date': date(2027, 3, 31),
                'status': ApprovalAndCompliance.PENDING,
                'doc_status': ApprovalAndCompliance.PENDING_VERIFICATION,
                'verified_by': None,
                'verified_at': None,
                'remarks': '',
            },
            {
                'owner': 'anita_solar',
                'title': 'Surya Electrical Safety Clearance',
                'category': 'Electrical Safety Clearance',
                'number': 'ESC-VNS-2026-0873',
                'due_date': date(2027, 2, 15),
                'status': ApprovalAndCompliance.PENDING,
                'doc_status': ApprovalAndCompliance.PENDING_VERIFICATION,
                'verified_by': None,
                'verified_at': None,
                'remarks': '',
            },
            {
                'owner': 'rajesh_steel',
                'title': 'Apex Steel Building Plan Review',
                'category': 'Building Plan & Structural Approval',
                'number': 'BPS-KNP-2026-0317',
                'due_date': date(2027, 4, 30),
                'status': ApprovalAndCompliance.PENDING,
                'doc_status': ApprovalAndCompliance.PENDING_VERIFICATION,
                'verified_by': None,
                'verified_at': None,
                'remarks': '',
            },
            {
                'owner': 'priya_textiles',
                'title': 'Ganga Textiles Fire Safety Review',
                'category': 'Fire Safety NOC',
                'number': 'FS-LKO-2026-0458',
                'due_date': date(2026, 12, 20),
                'status': ApprovalAndCompliance.ACTION_REQUIRED,
                'doc_status': ApprovalAndCompliance.FLAGGED_DISCREPANCY,
                'verified_by': 'officer_fire',
                'verified_at': datetime(2026, 10, 3, 14, 0, tzinfo=datetime_timezone.utc),
                'remarks': 'Fire extinguisher layout missing on page 2.',
            },
            {
                'owner': 'vikram_pharma',
                'title': 'Nova Pharma PCB Consent Update',
                'category': 'Pollution Control Board (PCB) Consent',
                'number': 'PCB-NOI-2026-1139',
                'due_date': date(2026, 12, 28),
                'status': ApprovalAndCompliance.ACTION_REQUIRED,
                'doc_status': ApprovalAndCompliance.FLAGGED_DISCREPANCY,
                'verified_by': 'officer_env',
                'verified_at': datetime(2026, 10, 12, 9, 45, tzinfo=datetime_timezone.utc),
                'remarks': 'Upload the missing emissions test certificate.',
            },
        ]
        for details in approval_details:
            industry = industries[details['owner']]
            approval, _ = ApprovalAndCompliance.objects.get_or_create(
                industry=industry,
                title=details['title'],
                defaults={
                    'request_type': ApprovalAndCompliance.APPROVAL,
                    'service_category': details['category'],
                    'document_number': details['number'],
                    'due_date': details['due_date'],
                },
            )
            approval.request_type = ApprovalAndCompliance.APPROVAL
            approval.service_category = details['category']
            approval.document_number = details['number']
            approval.due_date = details['due_date']
            approval.status = details['status']
            approval.doc_verification_status = details['doc_status']
            approval.is_doc_verified = (
                details['doc_status'] == ApprovalAndCompliance.VERIFIED_AUTHENTIC
            )
            approval.verified_by = (
                users[details['verified_by']] if details['verified_by'] else None
            )
            approval.verified_at = details['verified_at']
            approval.remarks = details['remarks']
            approval.save()

            # Attach a small text sample so officers can open the demo document.
            if (
                not approval.supporting_document
                or not approval.supporting_document.storage.exists(
                    approval.supporting_document.name
                )
            ):
                filename = (
                    f"{details['owner']}-{slugify(details['title'])}.txt"
                )
                document_text = (
                    'Industry Services Portal demonstration document\n'
                    f"Company: {industry.company_name}\n"
                    f"Service: {details['category']}\n"
                    f"Reference: {details['number']}\n"
                    'This file is sample data for a local presentation.\n'
                )
                approval.supporting_document.save(
                    filename,
                    ContentFile(document_text.encode('utf-8')),
                    save=True,
                )

        # Add support scheme examples in applied, under-review, and sanctioned states.
        support_details = [
            {
                'owner': 'rajesh_steel',
                'scheme': 'MSME Capital Investment Subsidy',
                'applied_on': date(2026, 7, 12),
                'status': SupportServiceRequest.APPLIED,
                'verified_by': None,
                'verified_at': None,
                'notes': 'Capital equipment invoice review is pending.',
            },
            {
                'owner': 'priya_textiles',
                'scheme': 'Export Promotion & Logistics Grant',
                'applied_on': date(2026, 6, 4),
                'status': SupportServiceRequest.UNDER_REVIEW,
                'verified_by': 'officer_env',
                'verified_at': datetime(2026, 8, 7, 12, 0, tzinfo=datetime_timezone.utc),
                'notes': 'Export shipment documents are under review.',
            },
            {
                'owner': 'anita_solar',
                'scheme': 'Green Energy & Solar Adoption Incentive',
                'applied_on': date(2026, 3, 20),
                'status': SupportServiceRequest.SANCTIONED,
                'verified_by': 'officer_env',
                'verified_at': datetime(2026, 5, 14, 10, 30, tzinfo=datetime_timezone.utc),
                'notes': 'Solar installation plan approved for the scheme.',
            },
            {
                'owner': 'vikram_pharma',
                'scheme': 'Industrial Power Tariff Concession',
                'applied_on': date(2026, 8, 2),
                'status': SupportServiceRequest.UNDER_REVIEW,
                'verified_by': None,
                'verified_at': None,
                'notes': 'Awaiting the latest electricity consumption statement.',
            },
            {
                'owner': 'rajesh_steel',
                'scheme': 'Green Energy & Solar Adoption Incentive',
                'applied_on': date(2026, 9, 5),
                'status': SupportServiceRequest.APPLIED,
                'verified_by': None,
                'verified_at': None,
                'notes': 'Application received and queued for review.',
            },
        ]
        for details in support_details:
            industry = industries[details['owner']]
            support_request, _ = SupportServiceRequest.objects.get_or_create(
                industry=industry,
                scheme_name=details['scheme'],
                defaults={'applied_on': details['applied_on']},
            )
            support_request.applied_on = details['applied_on']
            support_request.status = details['status']
            support_request.is_doc_verified = bool(details['verified_by'])
            support_request.doc_verification_status = (
                ApprovalAndCompliance.VERIFIED_AUTHENTIC
                if details['verified_by']
                else ApprovalAndCompliance.PENDING_VERIFICATION
            )
            support_request.verified_by = (
                users[details['verified_by']] if details['verified_by'] else None
            )
            support_request.verified_at = details['verified_at']
            support_request.notes = details['notes']
            support_request.save()

            # Attach a sample application file if this request has no working file.
            if (
                not support_request.supporting_document
                or not support_request.supporting_document.storage.exists(
                    support_request.supporting_document.name
                )
            ):
                filename = (
                    f"{details['owner']}-{slugify(details['scheme'])}.txt"
                )
                document_text = (
                    'Industry Services Portal support application\n'
                    f"Company: {industry.company_name}\n"
                    f"Scheme: {details['scheme']}\n"
                    f"Applied on: {details['applied_on']}\n"
                    'This file is sample data for a local presentation.\n'
                )
                support_request.supporting_document.save(
                    filename,
                    ContentFile(document_text.encode('utf-8')),
                    save=True,
                )

        # Print the demo sign-in details for the presentation.
        self.stdout.write(self.style.SUCCESS('Demo data is ready.'))
        self.stdout.write('')
        self.stdout.write('Demo accounts:')
        self.stdout.write('Username          Role                              Password')
        self.stdout.write('----------------  --------------------------------  ------------')
        for username, password, role, is_staff, is_superuser in account_details:
            self.stdout.write(f'{username:<17} {role:<33} {password}')
