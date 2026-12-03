# Industry Services Portal

The Industry Services Portal is a Django application for managing industrial registrations, government approvals and compliance records, and support-scheme applications in one place. It demonstrates how businesses can submit information and follow its status while officers review requests through a separate staff portal.

## Project Highlights

- **Document authenticity gate:** An officer must verify a supporting document before approving its request. The record stores the verification status, officer, and verification time (`verified_by` and `verified_at`).
- **Separate user and officer portals:** Industry users see records belonging to their own accounts. Staff officers can review portal-wide company records, filter them, view summary counts, and update request statuses.
- **Small Django architecture:** The project uses Django, SQLite, server-rendered templates, and lightweight vanilla CSS and JavaScript. It has no frontend framework or external CSS/JavaScript library.
- **Session and cookie continuity:** The dashboard records the visited section in a Django session and a `portal_last_section` cookie.

## Core Features

### Public home

- Introduces the portal and its available services.
- Displays counts of registered industries, approval/compliance items, and support requests.

### Industry user portal

- Register an account and sign in.
- Create an industry profile and submit approval, compliance, and support-scheme requests.
- Upload supporting documents and track request statuses from the dashboard.
- View only the profiles and requests associated with the signed-in user.

### Officer and admin panel

- Review companies and their approval, compliance, and support records.
- See summary counts and filter records by status, district, document verification status, and approval category.
- Open submitted documents, verify them or flag discrepancies, and request changes.
- Approve requests only after document verification.

## Database Overview

The application has three core models, plus Django's built-in `User` model:

1. `User` → `IndustryProfile`: each industry profile belongs to its owner.
2. `IndustryProfile` → `ApprovalAndCompliance`: an industry can have multiple approval or compliance records.
3. `IndustryProfile` → `SupportServiceRequest`: an industry can have multiple support-scheme applications.

## Technology

- Python
- Django
- SQLite
- HTML and CSS
- Vanilla JavaScript

## Installation and Setup

Clone the repository and move into its directory:

```shell
git clone https://github.com/Ayushv366/Industrial_Portal.git
cd Industrial_Portal
```

Create and activate a virtual environment. On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux, activate it with:

```shell
python -m venv .venv
source .venv/bin/activate
```

Install Django, create the database tables, and add local demo data:

```shell
python -m pip install Django
python manage.py migrate
python manage.py seed_demo_data
```

Start the local development server:

```shell
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in a browser. The demo-data command is intended for local development with `DEBUG=True`, not production. Uploaded documents are stored under `media/` during local development.

## Using the Demo Accounts

Sign in as an industry user to register a profile, submit a request, and follow its status. Sign in through the officer portal to review a company, open its submitted documents, and try the verification and approval workflow.

The demo usernames, passwords, roles, and login URLs are listed in [all_usernames_customer_and_admin.md](all_usernames_customer_and_admin.md). Run `python manage.py seed_demo_data` to create or update the local demo accounts and sample records.

## Project Structure

```text
core/
  management/commands/seed_demo_data.py
  migrations/
  templates/core/
  forms.py
  models.py
  urls.py
  views.py
indus_portal/
  settings.py
  urls.py
manage.py
all_usernames_customer_and_admin.md
```

## Future Scope

The existing choices and function-based views provide a straightforward starting point for adding approval categories, notification emails, or downloadable PDF certificates.
