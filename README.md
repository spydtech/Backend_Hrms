# Backend_Hrms
Use Python 3.11 or newer. From the backend project directory, create a virtual
environment and install the dependencies before starting the server:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

On Linux, use the virtual environment's `bin/python` in place of
`.\.venv\Scripts\python.exe`. Use the same environment for installation and
running the application.

Set `SECRET_KEY`, `MYSQL_PASSWORD`, and `SUPER_ADMIN_PASSWORD` in the
environment or an untracked `.env` file before starting the backend.

## HRMS features

- Super admins can test Social Hub without credentials by setting
  `SOCIAL_HUB_DEMO_MODE=true` in the backend environment and restarting it.
  Manual, scheduled and automatic posts are recorded as `demo`, not published;
  no social-network request is made. Demo mode overrides live posting even
  when real credentials are configured. To publish for real, disable demo mode,
  enable `ENABLE_SOCIAL_POSTING` and configure the appropriate provider
  credentials. Review pending scheduled posts and auto-promotion settings first:
  they use the mode active when they run and may publish after demo mode is
  disabled. Completed demo posts can then be retried explicitly.
  Configured social credentials are not automatically validated. For LinkedIn,
  use a member access token. For a company page, set `LINKEDIN_AUTHOR_URN` to
  `urn:li:organization:<numeric company ID>`; the legacy `urn:li:company:<numeric ID>`
  is normalized to `organization` automatically. Authorize `w_organization_social`
  through the LinkedIn Community Management product, and ensure the connected
  member has an appropriate company-page role. For personal posts use
  `urn:li:person:<member ID>` and `w_member_social`. The Social Hub verification
  action checks the token and personal identity, but cannot confirm organization
  posting access; test a single manual post before enabling automation. Company
  posts use the versioned `/rest/posts` API; set `LINKEDIN_API_VERSION` if
  LinkedIn requires a different supported `YYYYMM` version (default `202611`).
  The example URN in LinkedIn's documentation is not an account identifier.
  Review posting results before enabling automatic
  promotion. A LinkedIn HTTP 401 during an automatic promotion pauses further
  auto-promotion: renew the token, restart the backend, test manually, then
  re-enable it. The scheduler requires a running backend; failed posts are
  not automatically retried. Webhooks are not needed to publish posts.

  To publish LinkedIn through n8n, import
  `docs/n8n/social-publishing-workflow.json` into n8n, activate it, and set
  `N8N_SOCIAL_WEBHOOK_URL` to its production HTTPS webhook URL and
  `N8N_SOCIAL_WEBHOOK_TOKEN` to a random secret. Configure that same secret
  as `RUBICHR_N8N_SOCIAL_TOKEN` in n8n, along with `LINKEDIN_ACCESS_TOKEN`,
  `LINKEDIN_AUTHOR_URN` (`urn:li:organization:<numeric ID>`) and optionally
  `LINKEDIN_API_VERSION`. The workflow must be allowed to access those environment
  variables; do not use the n8n test webhook URL. The backend scheduler still
  selects due posts, while n8n performs LinkedIn publishing and returns its
  result. Other selected channels keep their direct/Buffer integration. The
  backend does not fall back to direct LinkedIn publishing when n8n is
  configured but fails. If an execution is uncertain, inspect n8n and LinkedIn
  before manually retrying, to avoid duplicate posts. Keep auto-promotion off
  until a single manual post succeeds.
  The existing SpydTech LinkedIn workflow accepts signed Social Hub posts at
  `https://spydtechnology.app.n8n.cloud/webhook/rubichr-social`. Set that value
  as `N8N_SOCIAL_WEBHOOK_URL`. The backend signs requests and n8n verifies them
  through `/api/v1/platform/social/automation/validate`; deploy the backend
  before enabling the integration. The workflow immediately queues a post for
  email approval and calls back when it is published or rejected. Pending
  posts cannot be retried from Social Hub while approval is in progress.
  The composer supports titles, CTA links, hashtags, image uploads (JPEG/PNG/WebP,
  up to 5 MB), image alt text and a live preview. LinkedIn images are published
  through n8n after approval; direct LinkedIn company posting also supports
  images. X direct publishing is text-only; Buffer can receive image URLs.
  Set `SOCIAL_HUB_PUBLIC_URL=https://api.rubichr.com` in production if the
  backend is behind a proxy; uploaded images must be reachable by n8n over HTTPS.
  To let n8n own scheduling too, import `docs/n8n/social-scheduler-workflow.json`,
  set `RUBICHR_API_URL` in n8n to the backend origin (no trailing slash), set
  `N8N_SOCIAL_SCHEDULER_ONLY=true` in the backend, and activate the workflow.
  It calls the authenticated scheduler endpoint every minute. The backend
  scheduler remains enabled by default; disable it only after n8n is active.

- HR and administrators can use Core HR → Pre-onboarding verification (or the
  application’s Document verification tab) to generate a seven-day upload
  link for a candidate. Share it securely; generating another link invalidates
  the old one. Candidates can upload PDF, PNG or JPEG files and replace
  rejected documents. Hiring now requires a verified identity document and
  every submitted document to be verified; hiring revokes the upload link.
  This is manual document review, not a third-party background check. Files
  are stored outside the public uploads directory, by default in the
  `hrms_private_preboarding` sibling directory; configure
  `PREBOARDING_PRIVATE_DIR` to a persistent, access-controlled location, and
  establish backup, retention, access and file-malware-scanning policies before
  deployment. The new `preboarding_invites` and `preboarding_documents` tables
  require a reviewed schema rollout and backup. Startup `create_all` creates
  missing tables when the database user has permission. This workflow applies
  to hiring applications, not the separate in-memory onboarding form.

- HR and company administrators can review uploaded employee ID documents
  under Core HR → Document verification. Employees see the verification
  status and any review note in their profile. Changing a document's ID number
  or replacing its file resets the review; employees cannot review their own
  documents. The `document_reviews` table requires a reviewed schema rollout
  and backup before deployment; startup `create_all` creates missing tables
  when the database user has permission. Existing uploaded files remain
  subject to the application's existing upload-serving configuration.

- Website customer (including Talk to us) and investor forms save new enquiries
  for super admins under Website enquiries. Existing messages sent by email are
  not imported. The public endpoint stores submissions but does not send email
  notifications. The `website_enquiries` table requires a reviewed schema
  rollout and backup before deployment; startup `create_all` creates missing
  tables where the database user has permission. Configure public endpoint
  rate limiting and an appropriate retention policy before production use.

- Super admins can create, schedule, pause and publish in-app promotions,
  benefits and advertisements for company administrators. Campaign times are
  stored in UTC; the publisher enters local time. Company responses are recorded
  once per company; super admins can view the responding company and billing
  email. An optional HTTPS link opens only when clicked; no external
  ad-network campaign, impression tracking or payment is provided. The nullable
  `platform_offers.destination_url` column requires a reviewed schema rollout
  before deployment.

- Reports & Accounts stores tenant-scoped client invoices, manually recorded
  invoice payments, and expenses separately from subscription invoices. Company
  admins, admins and HR admins can use these records. Payments do not initiate
  transfers; balances are calculated from recorded payments. Reports can be
  filtered by record date and exported as CSV. Invoice report balances include
  all recorded payments, not only those within the selected date range. These basic records
  are not a tax invoice, general ledger, approval workflow or bank reconciliation.
  The new `account_invoices`, `account_payments`, and `account_expenses` tables
  require a reviewed schema rollout and backup before deployment; startup
  `create_all` creates missing tables but does not repair the existing Alembic
  revision history.

- Company administrators can enable or disable the external mail Inbox link
  under Company Settings → Inbox. Existing companies retain the link by
  default; this controls navigation only, not mailbox provisioning or access
  at the external provider. The new `company_inbox_settings` table requires a
  reviewed schema rollout before deploying the feature.
- Leave balances use the calendar year. Annual allocation is displayed
  separately from credited leave; monthly, quarterly, half-yearly and yearly
  accrual is credited at the start of each period. Approved and pending
  requests reserve credited leave, while rejected and cancelled requests do
  not. Applications and balances use the same calculation, and company
  holidays are excluded when the policy requires it. Requests must be split
  by year, and by month when a monthly limit applies. Legacy requests crossing
  these boundaries require HR review. Carry-forward is **not calculated**:
  historical policy and opening-balance records are unavailable. Joining-date
  proration is also not applied; HR must account for it in policy.
- PF account estimates use an HR-entered opening balance and finalized or paid
  payroll contributions for periods ending after its as-of date. A nonzero
  opening balance requires a date, and an as-of date within a payroll period
  leaves the estimate unavailable until corrected. These are payroll figures,
  not EPFO-confirmed balances or proof of deposit. Employer contributions
  include any EPS allocation.
- By default, PF calculations use the current company settings, not
  effective-dated rules or employee-specific membership, and do not allocate
  employer contributions to EPS. Review calculations before finalizing. EPFO's
  [wage ceiling circular](https://www.epfo.gov.in/notices/wage-ceiling-circular-28-09-2026/)
  and FAQ describe the September 2026 transition; existing settings are not
  automatically updated.
- HR can call `POST /api/v1/payroll/pf-allocation/preview` to estimate an
  employee contribution and employer EPF/EPS allocation using explicitly
  supplied PF/EPS wages, rates, membership status, payroll period, and rule
  effective dates. A rule must cover the whole period; split transitional
  periods and determine wages and eligibility using applicable EPFO guidance.
  This two-decimal preview is not saved, does not alter payroll, and is not an
  ECR or a determination of statutory compliance.
- HR can register non-overlapping, append-only company PF rules and employee
  PF/EPS memberships. Payroll can opt in to these records for full calendar
  months when basic pay is the only PF-eligible wage. The run requires one
  rule and membership covering the period, a valid UAN for PF members, and a
  matching preview fingerprint. Mid-period pay-group joins, loss of pay,
  bonuses and arrears are rejected in this mode. Employee and employer
  EPF/EPS allocation snapshots are saved with the run. Amounts use two-decimal
  payroll rounding and are not ECR-ready; eligibility, wage basis and
  statutory rounding must be reviewed. The new `pf_statutory_rules`,
  `employee_pf_memberships` and `pf_run_allocations` tables require a reviewed
  schema rollout; startup `create_all` does not repair the existing Alembic
  history or migrate existing tables. Do not deploy before validating the
  production schema.
- HR can record EPFO challan payments and void an incorrect record before
  entering a correction. These manually entered records are not verified with
  EPFO, do not initiate payment, and are not matched to an ECR. The
  `epfo_payment_records` table also requires a reviewed schema rollout.
- To also exercise the PF balance query against the configured local MySQL
  server, run `$env:HRMS_RUN_LOCAL_MYSQL_TESTS='1'` followed by
  `.\.venv\Scripts\python.exe -m pytest tests\test_provident_fund.py -q`.
  This opt-in test refuses remote hosts and uses connection-local temporary
  tables with synthetic data; it does not validate the production schema.
- Theme preferences are stored per authenticated user and theme scope.
- Attendance records are created at punch-in and completed at punch-out. Payroll uses attendance and approved leave data; review the configured company work schedule and holiday data before enabling deductions.
- Employee payslips include the employee identity, actual payroll component breakdown, current salary-bank details, and company branding returned by the company settings API. Employees manage their own bank account details; HR can view the company-scoped bank account directory, including employees who have not provided details yet.
- Employee location sharing is opt-in. The browser samples location immediately and hourly only while the employee is punched in and the attendance page is open. Punch-out or opting out removes the current location and any unpublished location events. HR sees locations updated within 75 minutes; older samples are deleted and no location history is exposed by the app.
- Payroll uses the newer component, employee-salary, adjustment, preview and finalize APIs. The older allowance, deduction, form, settlement and run-completion endpoints are not available.
- To publish opted-in location events, configure `KAFKA_BOOTSTRAP_SERVERS` in the backend environment (for example `localhost:9092`). `KAFKA_LOCATION_TOPIC` defaults to `hrms.employee-locations`. Without a broker setting, the live map can still use the current-position database record, but Kafka event delivery is disabled. Configure broker ACLs and short topic retention for the location topic; the application does not create Kafka topics.
- HR can create draft performance reviews and publish them for employees to view. Complaint management reuses company-scoped tickets with the `Complaint` category.

## User registration

User registration requires an authenticated, active account with permission to
create the requested role. Company users are created in the registering user's
company; suspended companies cannot register users. Unauthenticated visitors
should contact their company administrator for an account.

## n8n onboarding (opt-in)

The backend can send `employee.created` events to one platform-managed n8n
webhook when a company user is registered or a candidate is converted to an
employee. It does not automate the other HR workflows or create an n8n
workflow. Payroll and approvals remain in HRMS.

1. Provision a trusted n8n instance and an HTTPS production Webhook node that
   accepts POST requests with header authentication. Configure the node to
   require `Authorization: Bearer <secret>`. Restrict access to the webhook
   and use a strong unique secret. Store neither the secret nor real employee
   data in source control.
2. Set `N8N_ONBOARDING_WEBHOOK_URL` to that production URL and
   `N8N_WEBHOOK_TOKEN` to the secret in the backend environment. Redirects are
   not followed. Each company administrator must explicitly enable onboarding
   in Automation settings or using `PUT /api/v1/automation/n8n/onboarding`
   with `{"enabled":true}`. This is separate from the hiring auto-mode switch.
3. Configure the workflow to validate the event and company ID, deduplicate
   `event_id` in persistent storage, then perform only authorized actions for
   that company. The request contains `event_id`, `event_type`, `company_id`,
   and an `employee` object with `id`, `name`, and `email`. It contains no
   password, payroll, or identity-document data. A successful 2xx response
   acknowledges receipt, not completion of downstream n8n actions.

Events are queued in the same transaction as user creation and retried with
backoff after transport or non-2xx errors. Delivery is at least once: n8n must
deduplicate before sending mail or performing other side effects. Pausing
onboarding or suspending the company holds queued events; resuming releases
them. Events are deleted after acceptance. Monitor backend warnings and n8n
executions for delivery or downstream failures; there is no execution-history
UI or dead-letter dashboard yet. Provision and review the new
`n8n_company_settings` and `n8n_onboarding_events` tables before deployment;
startup `create_all` is not a substitute for reviewing the broken migration
history or the production schema.

## HRMS assistant

Workspace mode provides read-only, predefined answers for the signed-in user's leave balance, recent leave requests, attendance, pending tasks, and finalized or paid payslip statuses, plus upcoming company holidays and guidance on common tasks. Leave balances use the same calculation as the leave module. It uses company- and user-scoped database queries, respects attendance/payroll module access, and does not send these records to an AI provider. Use the quick actions or the suggested question wording; unsupported questions show the available options. Workspace mode does not require Qdrant or Gemini.

Policy search is separate and answers questions from company policy PDFs. HR/admin users can upload and remove PDFs; uploads are indexed automatically. Retrieval is filtered by the authenticated company. Policy questions and retrieved excerpts are sent to the configured Gemini provider; do not enter private information or upload documents that must not be shared with that provider. The assistant does not submit requests, approve records, change data, or access another employee's records.

1. Install the backend dependencies from the project manifest:

   ```powershell
   pip install -e .
   ```

2. Start a persistent local Qdrant instance:

   ```powershell
   docker run -d --name hrms-qdrant --restart unless-stopped -p 6333:6333 -v hrms-qdrant-data:/qdrant/storage qdrant/qdrant
   ```

3. Configure the backend `.env` (keep the Gemini key private):

   ```dotenv
   GEMINI_API_KEY=your-gemini-api-key
   ENABLE_RAG_ASSISTANT=true
   QDRANT_URL=http://localhost:6333
   ```

   The remaining settings, including the embedding model and collection name, have defaults in `app/core/config.py`. The vector collection is created automatically when the first document is uploaded.

4. Start the backend and frontend in separate terminals:

   ```powershell
   uvicorn app.main:app --reload
   ```

   ```powershell
   # Run from the frontend project directory
   npm run dev
   ```

5. In HRMS, open **AI Assistant** and choose **Workspace** or **Policy search**. HR, HR Admin, Company Admin, and Admin can upload a policy PDF (10 MB maximum). Policy answers show document and page citations. Scanned PDFs are not supported until OCR is added.

The assistant endpoints are `POST /api/v1/ai/chat`, `GET/POST /api/v1/ai/documents`, and `DELETE /api/v1/ai/documents/{document_id}`. Policy document administration is role-restricted; all document reads are tenant-scoped. The assistant is read-only and does not execute HR actions.
