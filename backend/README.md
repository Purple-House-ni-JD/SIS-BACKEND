# SIS Backend Documentation

## Overview

The backend is a Django REST Framework application serving the Student Information System (SIS) API. It is organized as a Django project with several reusable apps supporting users, courses, enrollments, grades, and announcements.

Key features:

- Custom user model with email-based authentication
- JWT authentication using `djangorestframework-simplejwt`
- Djoser for RESTful auth endpoints and account activation
- Role-based access control with admin / instructor / student roles
- Resource-based APIs for courses, enrollments, grades, and announcements

## Directory structure

- `manage.py` - Django management script.
- `config/` - Django project configuration:
  - `urls.py` - root URL routing
  - `settings/` - application settings
  - `wsgi.py` - WSGI entrypoint
  - `asgi.py` - ASGI entrypoint
- `apps/` - Django apps:
  - `users/` - custom user model, profiles, auth views, serializers, permissions
  - `courses/` - course data, instructor ownership, course API
  - `enrollments/` - student enrollments for courses
  - `grades/` - grade records for enrollments
  - `announcements/` - announcements created by staff
- `requirements.txt` - Python dependencies

## Configuration

### Settings

The backend uses `config/settings/base.py` for core configuration.

Important configuration values:

- `AUTH_USER_MODEL = "users.User"`
- `REST_FRAMEWORK.DEFAULT_AUTHENTICATION_CLASSES` uses JWT auth
- `REST_FRAMEWORK.DEFAULT_PERMISSION_CLASSES` defaults to `IsAuthenticated`
- `SIMPLE_JWT` configures token lifetimes
- `DJOSER` customizes account behavior and uses `email` as login field

### Database

The app is configured for PostgreSQL in `DATABASES.default`.
The following environment variables are required:

- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`

The DB connection includes `sslmode: require`.

### Email

Email is configured to use Gmail SMTP with environment variables:

- `EMAIL_HOST_USER`
- `EMAIL_HOST_PASSWORD`

It is used for account activation and invitation emails.

## Authentication and user flow

### Custom user model

The `apps.users.models.User` model extends Django's `AbstractUser`.

Notable fields:

- `email` - unique, required, used as login field
- `role` - one of `admin`, `instructor`, `student`
- `is_verified` - indicates whether the account has been activated

The `User` model also includes one-to-one relations for:

- `StudentProfile`
- `InstructorProfile`

### Djoser and JWT

Auth endpoints are mounted at `/auth/` in `config/urls.py`.

Enabled authentication paths include:

- `/auth/jwt/create/` - obtain access/refresh tokens
- `/auth/jwt/refresh/` - refresh tokens
- `/auth/users/me/` - current user info

Djoser is configured to use email login via `LOGIN_FIELD = "email"`.
User registration is disabled in favor of admin-created users.

### Account activation

A custom activation endpoint exists at `/auth/users/activation/`.

Flow:

1. Admin creates a user via the API.
2. The user is created inactive with an unusable password.
3. An activation email is sent via `send_activation_email()`.
4. The user activates via `UserActivationView`, sets a password, and becomes active.

### User API

The `UserViewSet` at `/api/users/` supports:

- `GET /api/users/` - list users
- `POST /api/users/` - create users (admin only)
- `GET /api/users/{id}/` - retrieve user
- `PATCH /api/users/{id}/` - update user

Permissions:

- `admin` can manage all users
- `instructor` can list student users
- users may retrieve/update their own profile

Special actions:

- `GET /api/users/next_reference_id/` - admin-only next user ID generator
- `POST /api/users/{id}/resend_activation/` - admin-only resend activation email

## App behaviors

### Courses

Models:

- `Course` contains `code`, `title`, `description`, `instructor`, and `created_at`
- `instructor` is limited to users with role `instructor`

Course API:

- `GET /api/courses/`
- `POST /api/courses/`
- `PUT/PATCH /api/courses/{id}/`
- `DELETE /api/courses/{id}/`

Rules:

- Instructors can see only their own courses
- Students see only courses they are enrolled in
- Admins see all courses
- Instructors can only create/update courses for themselves

### Enrollments

Models:

- `Enrollment` connects a `student` to a `course`
- `enrolled_at` records when the enrollment was created

API:

- `GET /api/enrollments/`
- `POST /api/enrollments/`
- `GET /api/enrollments/{id}/`
- `PUT/PATCH /api/enrollments/{id}/`
- `DELETE /api/enrollments/{id}/`

Rules:

- Students see their own enrollments
- Instructors see enrollments for their courses
- Admins see all enrollments
- Instructors may enroll students only in their own courses

### Grades

Models:

- `Grade` attaches to an `Enrollment`
- `score` and `remarks` capture the grade result
- `updated_at` updates automatically

API:

- `GET /api/grades/`
- `POST /api/grades/`
- `PUT/PATCH /api/grades/{id}/`

Rules:

- Students see their own grades
- Instructors see grades for their course enrollments
- Admins see all grades
- Instructors may only grade enrollments for their own courses

### Announcements

Models:

- `Announcement` contains `title`, `content`, `created_by`, and `created_at`

API:

- `GET /api/announcements/`
- `POST /api/announcements/`
- `PUT/PATCH /api/announcements/{id}/`
- `DELETE /api/announcements/{id}/`

Rules:

- Admins and instructors can create announcements
- Admins can delete announcements
- Announcements can be updated by their author or an admin

## Permissions design

Custom permission classes are defined in `apps.users.permissions`.

Role-based classes include:

- `IsAdmin`
- `IsInstructor`
- `IsStudent`
- `IsAdminOrInstructor`
- `IsAdminOrSelf`
- `IsAdminOrInstructorOwnCourse`
- `IsAdminOrInstructorOwnEnrollment`
- `IsAdminOrInstructorOwnGrade`
- `IsAdminOrAnnouncementAuthor`

These are used by each viewset to enforce access control on list, create, update, and delete operations.

## How the backend works with the frontend

The frontend should:

- Authenticate via `/auth/jwt/create/` with `email` and `password`
- Store `access` and `refresh` tokens
- Include `Authorization: Bearer <access>` for protected requests
- Refresh tokens via `/auth/jwt/refresh/` when needed
- Call `/auth/users/me/` to get profile data after login

The API is namespaced under `/api/` for app resources and `/auth/` for authentication.

## Development notes

Dependencies are listed in `requirements.txt` and include:

- Django
- Django REST Framework
- djangorestframework-simplejwt
- djoser
- django-cors-headers
- psycopg2-binary
- python-decouple

The backend is designed for PostgreSQL and requires environment variables for security and mail delivery.

---

This document summarizes the current backend architecture and how its main pieces work together. If you want, I can also add a request/response example section for each API endpoint.
