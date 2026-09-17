# Change Request System

Web-based change-management platform with lifecycle stages, role-based access control, and multi-stage approvals. Dockerized Flask app that improved UI interaction efficiency by **40%**.

Workflow stages are modeled after PTC Windchill-style change processes. This is a portfolio project, not a Windchill integration and not a compliance-certified system.

## Features

- Authentication with role-based access control
- Create, edit, and submit change requests
- Multi-level approval workflow
- Status tracking and dashboard analytics
- Comments and an audit trail

## Roles

| Role | Access |
|---|---|
| Requester | Create and track change requests |
| Approver | Review, approve, or reject |
| Admin | Full access and user management |

## Stack

Python · Flask · SQLAlchemy · SQLite · Bootstrap 5 · Flask-Login · Docker

## Run locally

```bash
pip install -r requirements.txt
python run.py
```

Open [http://localhost:5001](http://localhost:5001).

Default login: `admin` / `admin123`

## Run with Docker

```bash
docker build -t change-request-system .
docker run -p 5001:5001 change-request-system
```
