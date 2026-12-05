# Bloom — Flower Shop (Django course project)

A web shop for flower bouquets built with **Django**, **MySQL**, **Bootstrap** and **Django REST Framework**.

## Features
- Bouquet catalogue with search, category filter and pagination
- Categories, orders and order lines (full CRUD)
- Registration, login, logout, password reset
- Staff manage bouquets and categories; customers manage only their own orders
- Customised Django Admin
- REST API with full CRUD and validation: `/api/bouquets/`, `/api/categories/`
- 14 automatic tests (`python manage.py test shop`)
- Demo data with real bouquet photos (`python manage.py seed_demo`)

## Models
| Model | Relations |
|---|---|
| Category | has many Bouquets |
| Bouquet | ForeignKey → Category |
| Order | ForeignKey → User |
| OrderItem | ForeignKey → Order, ForeignKey → Bouquet |

## Run on Windows
1. Install Python 3.13 and MySQL 8.4 (server must be running).
2. Double-click **setup.bat** — it creates `venv`, installs `requirements.txt`, asks for the MySQL password,
   creates the `flower_shop` database and `.env`, runs migrations, adds demo data and creates a superuser.
3. Double-click **run.bat** and open http://127.0.0.1:8000/

If the bouquets have no photos, double-click **add_photos.bat** (it runs `seed_demo`).

Manual commands:
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python setup_db.py
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

## Main URLs
| URL | Page |
|---|---|
| `/` | Home |
| `/bouquets/`, `/bouquets/<id>/`, `/bouquets/create/`, `/bouquets/<id>/update/`, `/bouquets/<id>/delete/` | Bouquet CRUD |
| `/categories/...` | Category CRUD |
| `/orders/...` | Order CRUD (login required) |
| `/register/`, `/login/`, `/logout/`, `/password_reset/` | Authentication |
| `/admin/` | Django Admin |
| `/api/bouquets/`, `/api/bouquets/<id>/` | REST API |

## API
| Method | URL | Who |
|---|---|---|
| GET | `/api/bouquets/` | everyone |
| POST | `/api/bouquets/` | staff |
| GET | `/api/bouquets/<id>/` | everyone |
| PUT / PATCH | `/api/bouquets/<id>/` | staff |
| DELETE | `/api/bouquets/<id>/` | staff |

## Photos
Bouquet and banner photos are free photos from [Unsplash](https://unsplash.com/license).
Authors and links: `shop/demo_photos/CREDITS.txt`.
