# AdventureWorks Sales Analytics

A Django web application for exploring AdventureWorks sales, revenue and loss, cost, and customer profile reports. It connects to Microsoft SQL Server and includes account roles, saved reports, and an audit log.

## Application bundle contents

The repository includes this README, the Python source folders (`accounts`, `aw_project`, `core`, and `reporting`), `manage.py`, `requirements.txt`, `Dockerfile`, `docs/`, `screenshots/`, `LICENSE`, and the required `AdventureWorks2025.bak` database backup (about 48 MB). The backup is Microsoft's official AdventureWorks OLTP sample database, downloaded from the [Microsoft SQL Server Samples release](https://github.com/Microsoft/sql-server-samples/releases/download/adventureworks/AdventureWorks2025.bak).

## Run locally on Windows

These instructions assume Windows 10/11, PowerShell, Python 3.12, and a local SQL Server instance.

1. Install [Python 3.12.10 for Windows (64-bit)](https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe). During setup, select **Add python.exe to PATH**. Python 3.12.10 is the last Python 3.12 release with a Windows installer. Install [Microsoft ODBC Driver 18 for SQL Server (x64)](https://go.microsoft.com/fwlink/?linkid=2378279) and [SQL Server 2025 Developer or Express](https://www.microsoft.com/sql-server/sql-server-downloads). Use SQL Server 2025 because the included 2025 backup cannot be restored to an older SQL Server version. In SQL Server setup, install the **Database Engine Services**, choose **Windows Authentication** (the default used by this guide), and add your Windows account as a SQL Server administrator. The app requests the ODBC driver by the name `ODBC Driver 18 for SQL Server`.
2. Install [SQL Server Management Studio (SSMS)](https://learn.microsoft.com/en-us/ssms/install/install), Microsoft's graphical tool for managing SQL Server and restoring the database backup. SSMS is a separate download from the SQL Server database engine.
3. Open SSMS and connect using **Windows Authentication**. For SQL Server Developer's default instance, enter `.` (a dot) as the **Server name**; `localhost` means the same thing. For SQL Server Express's default named instance, enter `localhost\SQLEXPRESS`. In Object Explorer, right-click **Databases** > **Restore Database...**, choose **Device** as the source, select the repository's `AdventureWorks2025.bak`, and restore it with the database name `AdventureWorks2025`. If restore reports that the SQL Server service cannot access the backup file, copy the `.bak` into the SQL Server instance's Backup folder and select it there. Check the **Files** page if SSMS reports that the backup's original data-file paths do not exist.
4. Open PowerShell in the extracted project folder (the folder containing `manage.py`). Create and activate a virtual environment, then install packages:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

   If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that PowerShell window, then activate again.
5. In the project folder, make a local settings file by copying `.env.example` to `.env`:

   ```powershell
   Copy-Item .env.example .env
   ```

   Open `.env` in a text editor. The default `DB_AUTH=windows` uses your Windows account and needs no SQL username or password. The app tries `localhost` first, then the common SQL Server Express instance `localhost\SQLEXPRESS`. Set `DB_HOST=localhost\MYINSTANCE` if you chose a different instance name. Keep `DB_NAME=AdventureWorks2025` to use the database restored above.

   If your SQL Server is configured for SQL Server Authentication, first enable **SQL Server and Windows Authentication mode** (Mixed Mode) in SSMS under the server's **Properties** > **Security**, then restart the SQL Server service. Change `DB_AUTH=windows` to `DB_AUTH=sql` and enter your SQL login in `DB_USER` and `DB_PASSWORD`. Do not include quote marks unless they are part of the password. The real `.env` file is ignored by Git; never commit it or share it with your password in it. Values set in PowerShell or by the hosting service take priority over `.env` values.
6. Create the application's own tables and permissions:

   ```powershell
   python manage.py migrate
   ```

7. Create the demo roles and users:

   ```powershell
   python manage.py seed_users --if-empty
   ```

8. Start the web server:

   ```powershell
   python manage.py runserver
   ```

9. In a browser, open `http://127.0.0.1:8000/`. Sign in with any account in [Demo accounts](#demo-accounts). The global administrator is **Email:** `admin@example.com`; **Password:** `admin`.

If sign-in fails, confirm the seed command completed. If pages show a database error, confirm the backup restored successfully as `AdventureWorks2025` and that the SQL Server service and ODBC Driver 18 are installed.

## Demo accounts

`seed_users` creates one account per department role. For department accounts, the email local part and the password are the same. The global administrator uses `admin@example.com` / `admin`. The department `Admin` role manages users for its own department; it is not the global Administrator.

| Department | Role | Email | Password |
| --- | --- | --- | --- |
| Global | Administrator | `admin@example.com` | `admin` |
| Sales | Manager | `sales.manager@example.com` | `sales.manager` |
| Sales | Supervisor | `sales.supervisor@example.com` | `sales.supervisor` |
| Sales | Employee | `sales.employee@example.com` | `sales.employee` |
| Sales | Department Admin | `sales.admin@example.com` | `sales.admin` |
| Marketing | Manager | `marketing.manager@example.com` | `marketing.manager` |
| Marketing | Supervisor | `marketing.supervisor@example.com` | `marketing.supervisor` |
| Marketing | Employee | `marketing.employee@example.com` | `marketing.employee` |
| Marketing | Department Admin | `marketing.admin@example.com` | `marketing.admin` |
| Finance | Manager | `finance.manager@example.com` | `finance.manager` |
| Finance | Supervisor | `finance.supervisor@example.com` | `finance.supervisor` |
| Finance | Employee | `finance.employee@example.com` | `finance.employee` |
| Finance | Department Admin | `finance.admin@example.com` | `finance.admin` |
| Production | Manager | `production.manager@example.com` | `production.manager` |
| Production | Supervisor | `production.supervisor@example.com` | `production.supervisor` |
| Production | Employee | `production.employee@example.com` | `production.employee` |
| Production | Department Admin | `production.admin@example.com` | `production.admin` |

Department access: Sales opens Sales, Marketing opens Customer Profile, Finance opens Revenue and Loss, and Production opens Cost. These are demo credentials; do not reuse them in a production deployment. If a department demo password no longer works, run `python manage.py seed_users --reset`.

## Published application

The project is configured for Google Cloud Run. Public inspection URL: [https://adventureworks-684706088653.us-central1.run.app/](https://adventureworks-684706088653.us-central1.run.app/).

Use any account from [Demo accounts](#demo-accounts). The global administrator is **Email:** `admin@example.com`; **Password:** `admin`.

## Live Cloud Run

1. Import the `.bak` into Cloud SQL as `AdventureWorks2025`.
2. Wait for the import operation to finish.
3. Open Cloud Run > `adventureworks` > **Redeploy**.
4. Wait for the revision to become healthy.
5. Check logs for migration and seeding completion.
6. Open the Cloud Run URL and log in.

## End-to-end tests

The browser suite covers the dashboard, four report modules, combined filters, invalid inputs and RBAC.

```
pip install -r requirements.txt
python -m playwright install chromium
python -m pytest tests -q
```

The suite starts a temporary server on a free localhost port. Set `E2E_BASE_URL` to reuse an existing server instead. Each run overwrites `docs/test-case-results.md` with the populated test-case table and actual pass/fail results.

The browser is **visible by default** so you can watch the tests interact with the page. To run headless instead, set `E2E_HEADLESS=1` (PowerShell: `$env:E2E_HEADLESS = "1"; python -m pytest tests -q`).
