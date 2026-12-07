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

- Theme preferences are stored per authenticated user and theme scope.
- Attendance records are created at punch-in and completed at punch-out. Payroll uses attendance and approved leave data; review the configured company work schedule and holiday data before enabling deductions.
- Employee payslips include the employee identity, actual payroll component breakdown, current salary-bank details, and company branding returned by the company settings API. Employees manage their own bank account details; HR can view the company-scoped bank account directory, including employees who have not provided details yet.
- Employee location sharing is opt-in. The browser samples location immediately and hourly only while the employee is punched in and the attendance page is open. Punch-out or opting out removes the current location and any unpublished location events. HR sees locations updated within 75 minutes; older samples are deleted and no location history is exposed by the app.
- Payroll uses the newer component, employee-salary, adjustment, preview and finalize APIs. The older allowance, deduction, form, settlement and run-completion endpoints are not available.
- To publish opted-in location events, configure `KAFKA_BOOTSTRAP_SERVERS` in the backend environment (for example `localhost:9092`). `KAFKA_LOCATION_TOPIC` defaults to `hrms.employee-locations`. Without a broker setting, the live map can still use the current-position database record, but Kafka event delivery is disabled. Configure broker ACLs and short topic retention for the location topic; the application does not create Kafka topics.
- HR can create draft performance reviews and publish them for employees to view. Complaint management reuses company-scoped tickets with the `Complaint` category.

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
