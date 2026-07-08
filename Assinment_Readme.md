# Laravel Local Setup, Selenium Automation & Calendar Integration

This repository contains the completed deliverables for a 3-part technical assignment: standing up a provided Laravel application locally, automating its login form with Selenium, and integrating a static HTML calendar template into the app as a new route.

## Table of Contents

- [Overview](#overview)
- [Tech Stack](#tech-stack)
- [Task 1 — Local Laravel Setup](#task-1--local-laravel-setup)
- [Task 2 — Selenium Login Automation](#task-2--selenium-login-automation)
- [Task 3 — Calendar Template Integration](#task-3--calendar-template-integration)
- [Setup Instructions (Run This Yourself)](#setup-instructions-run-this-yourself)
- [Notes & Technical Decisions](#notes--technical-decisions)
- [Screenshots](#screenshots)

---

## Overview

The assignment required:

1. Downloading and running a pre-built Laravel application locally, including its MySQL database, and capturing the login page.
2. Writing a Python Selenium script to open that login page and auto-fill the email/password fields with random values.
3. Downloading an HTML admin template, extracting a specific calendar page from it, and wiring it into the Laravel app as a new `/html-page` route.

All three tasks are completed and verified working end-to-end.

---

## Tech Stack

- **Laravel 10** (PHP 8.4, via Docker)
- **Laravel Sail** — Docker-based local development environment
- **MySQL 8.0** (Dockerized)
- **Python 3 + Selenium** — browser automation
- **Vuexy (Bootstrap Admin Template)** — source of the calendar UI

---

## Task 1 — Local Laravel Setup

**Goal:** Get the provided Laravel project running locally with its database, and screenshot the login page.

### What was done

- Extracted the provided Laravel project.
- Discovered a PHP version conflict: the host system had **PHP 8.5**, but the project's dependencies (Laravel 10, `nette/schema`, etc.) require **PHP 8.1–8.4**.
- Rather than modifying the host's PHP installation, used **Laravel Sail** (Docker) to run the app in a containerized environment with the correct PHP version (8.4), fully isolated from the host system.
- Generated `docker-compose.yml` via `php artisan sail:install`, selecting MySQL as the required service.
- Resolved a couple of environment-specific issues along the way:
  - Two files expected by `composer.json`'s autoloader (`app/helpers.php`, `app/helpers2.php`) were missing from the extracted zip — created as empty placeholders to unblock autoloading.
  - Port conflicts (3306 and 80 were already in use on the host) — resolved by remapping Sail's containers to alternate ports via `.env` (`FORWARD_DB_PORT=3307`, `APP_PORT=8080`).
- The app's routes were scoped to a specific domain (`Route::domain('da.adlynk.in')`), so a local hosts-file entry was added to map that domain to `127.0.0.1`.
- Imported the provided `db.sql` into the MySQL container.
- Fixed a broken asset-loading issue: the Blade templates build asset URLs by directly concatenating `config('app.url')` with `assets/...` (no separating slash), so `APP_URL` in `.env` needed a trailing slash to generate valid URLs.
- Since the provided `db.sql` only contained table structure (no seed rows) for the `users` table, a test user was created directly via Laravel's `tinker` shell to demonstrate a full working login.

### Result

The login page (branded "Swift Desk") loads fully styled at the local domain, and the login flow authenticates successfully against the local database.

---

## Task 2 — Selenium Login Automation

**Goal:** Write a Python Selenium script that opens the Task 1 login page, fills the email and password fields with random values, and exits.

### What was done

- Identified the actual form field selectors from the rendered login page (`id="email"`, `id="password"`).
- Wrote `login_automation.py`, which:
  - Launches Chrome via Selenium (using `webdriver-manager` to handle the driver automatically — no manual ChromeDriver setup needed).
  - Navigates to the local login page.
  - Generates a random email (`{8 random lowercase letters}@example.com`) and a random alphanumeric password.
  - Fills both fields.
  - Waits briefly so the fill is visible, then closes the browser.

### How to run it

```bash
pip install selenium webdriver-manager
python3 login_automation.py
```

---

## Task 3 — Calendar Template Integration

**Goal:** Take `app-calendar.html` from the provided HTML template (Vuexy vertical-menu-template) and make it viewable inside the Laravel app at `/html-page`.

### What was done

- Located `html/vertical-menu-template/app-calendar.html` in the provided template zip.
- Confirmed the Laravel project's `public/assets/vendor/libs/` folder already contained all the libraries the calendar page depends on (FullCalendar, Flatpickr, Select2, Quill) — since both the login page and this template are from the same Vuexy UI kit family.
- Copied the two page-specific asset files not already present:
  - `assets/vendor/css/pages/app-calendar.css`
  - `assets/js/app-calendar.js` and `assets/js/app-calendar-events.js`
- Converted the static HTML into a Blade view (`resources/views/html-page.blade.php`), rewriting all relative asset paths (`../../assets/...`) to use Laravel's `asset()` helper.
- Added a new route in `routes/web.php`:
  ```php
  Route::get('/html-page', function () {
      return view('html-page');
  });
  ```
- Debugged and fixed a subtle Blade compilation issue: a handful of `data-avatar="X.png"` attributes had accidentally picked up a stray `') }}` during the bulk path-conversion process, which unbalanced the file's `{{ }}` pairs and silently broke Blade's parser for everything above those lines. Fixed by correcting the malformed attributes.

### Result

`/html-page` renders the full FullCalendar-powered calendar UI — sidebar navigation, mini calendar, event filters, and populated sample events — fully styled and functional.

---

## Setup Instructions (Run This Yourself)

### Prerequisites

- Docker + Docker Compose installed
- Python 3 + pip installed

### 1. Clone this repository

```bash
git clone <your-repo-url>
cd <repo-folder>
```

### 2. Environment setup

```bash
cp .env.example .env
```

Ensure the following are set in `.env` (adjust ports if they conflict with services already running on your machine):

```
APP_URL=http://da.adlynk.in:8080/
DB_CONNECTION=mysql
DB_HOST=mysql
DB_PORT=3306
DB_DATABASE=myad
DB_USERNAME=sail
DB_PASSWORD=password
FORWARD_DB_PORT=3307
APP_PORT=8080
```

### 3. Map the local domain

Add this line to your hosts file (`/etc/hosts` on Mac/Linux, `C:\Windows\System32\drivers\etc\hosts` on Windows):

```
127.0.0.1   da.adlynk.in
```

### 4. Install dependencies and start containers

```bash
composer install
php artisan key:generate
./vendor/bin/sail up -d
```

### 5. Import the database

```bash
docker exec -i <mysql-container-name> mysql -u sail -ppassword myad < db/db.sql
```

### 6. Create a test user (since the provided dump has no seed rows for `users`)

```bash
./vendor/bin/sail artisan tinker
```

```php
DB::table('users')->insert([
    'agency_id' => 1,
    'name' => 'Test User',
    'email' => 'test@example.com',
    'password' => Hash::make('Test@1234'),
    'is_active' => 1,
    'created_at' => now(),
    'last_login' => now(),
    'logged_in_as' => '',
    'social_auth_id' => '',
    'role' => 'admin',
    'status' => 'Active',
    'caller_active' => 1,
    'dsp' => 'hunt', // NOTE: requires ALTER TABLE — see Notes section below
]);
```

### 7. Visit the app

- Login page: `http://da.adlynk.in:8080/login`
- Calendar page: `http://da.adlynk.in:8080/html-page`

### 8. Run the Selenium script

```bash
pip install selenium webdriver-manager
python3 login_automation.py
```

---

## Notes & Technical Decisions

- **Why Docker/Sail instead of installing PHP 8.3 natively?** The host system's Linux distribution didn't have PHP 8.1–8.4 packages available via its package manager at the time of setup. Docker sidesteps this entirely by running the exact PHP version the project needs in an isolated container, without touching the host's PHP installation.
- **`dsp` enum column:** The `LoginController`'s authentication check requires `dsp = 'hunt'` as part of the credential match, but the database schema's `dsp` column is defined as `ENUM('main')` — meaning `'hunt'` isn't a valid value out of the box. This was resolved with:
  ```sql
  ALTER TABLE users MODIFY dsp ENUM('main','hunt') NOT NULL DEFAULT 'main';
  ```
  This appears to be a leftover artifact from the original codebase (internal project naming), not something intentionally configurable — flagged here for transparency rather than silently working around it.
- **No seed data for `users`:** The provided `db.sql` only defines the `users` table structure, not any rows. A test user was created manually via `tinker` to demonstrate the full login flow works end-to-end.

---

## Screenshots

| Task | Description | File |
|------|-------------|------|
| 1 | Login page (styled, working) | `screenshots/login-page.png` |
| 3 | Calendar page at `/html-page` | `screenshots/calendar-page.png` |

*(Add your actual screenshot files to a `screenshots/` folder in this repo and update the paths above accordingly.)*