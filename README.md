FastAPI Multi-Tenant Backend (MongoDB + JWT + Docker)

This project implements a scalable multi-tenant backend architecture using FastAPI and MongoDB.
A master database stores global metadata, while each organization receives its own dynamically created MongoDB collection.
The backend includes CRUD operations for organizations, authentication, and containerized deployment.

<img width="656" height="996" alt="FastAPI Multi-Tenant Backend (MongoDB + JWT + Docker) - visual selection" src="https://github.com/user-attachments/assets/df2cbbc3-1063-41ae-b38b-ee63b3ae864f" />

Features

Multi-tenant backend architecture

Dynamic MongoDB collection creation (org_<organization_name>)

Admin creation during organization registration

Secure JWT authentication

Password hashing using bcrypt

Master database for metadata

Fully Dockerized infrastructure




Running With Docker

Build and start containers:

docker compose up --build

FastAPI will run on:

http://localhost:8000

http://localhost:8000/docs

MongoDB will run inside Docker on:

Host: mongo_master
Port: 27017

Running Without Docker

Install dependencies:

pip install -r requirements.txt

Start FastAPI:

uvicorn app.main:app --reload

Authentication Flow

When an organization is created, an admin user is registered automatically.

Admin login returns a JWT containing admin_id and org_slug.

JWT is required for updating or deleting organizations.

API Endpoints
Organization Routes

POST /org/create
Description: Create a new organization and dynamic collection.

GET /org/get
Description: Retrieve organization metadata.

PUT /org/update
Description: Update organization name and migrate data.

DELETE /org/delete
Description: Delete organization (authentication required).

Sample JSON request:

{
"organization_name": "example_org",
"email": "admin@example.com
",
"password": "securepassword"
}

Admin Authentication Route

POST /admin/login
Description: Authenticate admin and return JWT token.

Sample JSON request:

{
"email": "admin@example.com
",
"password": "securepassword"
}

Database Architecture
Master Database (master_db)

Stores global metadata:

organizations

admin_users

Example organization document:

{
"org_name": "example",
"org_slug": "example",
"collection": "org_example",
"admin_id": "...",
"created_at": "..."
}

Dynamic Tenant Collections

Each organization creates its own collection for isolated data storage:

org_<organization_name>

Examples:

org_alpha

org_beta

Architecture Diagram

(Insert diagram image here)

Design Choices and Scalability Notes

Advantages:

Strong isolation between tenant data

Fast provisioning: new tenant = new collection

Lightweight design compared to per-database architecture

Backend scales horizontally easily

Trade-offs:

Large number of collections may increase overhead

Cross-tenant analytics is harder

Large-scale tenants may require dedicated databases

Requires careful indexing strategy

Possible Improvements:

Use separate database per tenant for high-scale systems

Implement sharding for distributed tenant data

Add background worker for data migration

Introduce role-based access control

Conclusion

This backend fulfills all required specifications:

Multi-tenant design

Dynamic collection creation

Master database handling

JWT authentication

CRUD operations for organizations

Docker support



