<<<<<<< HEAD
# odoo-seasonal-catalog
=======
# Seasonal Catalog

A custom module for **Odoo 18 Community** that keeps an online produce catalog current. Shop visitors see which products are new, in season, low on stock or out of stock.

## Features
- **Badges** on the shop grid and product page: New, In season, Low stock, Out of stock
- **Seasons by month**, including ranges that cross New Year (e.g. September to February)
- **Bulk actions** on the product list: mark as new for 30 days, clear the flag, set season (wizard)
- **Back office** Season tab, list columns and search filters
- **Access control:** only the Season Manager group can set seasons with the wizard

## Built with
Python (model inheritance, computed and searchable fields), XML/XPath view inheritance, QWeb, a transient-model wizard, groups and access rules, server actions, unit tests, Docker Compose.

## Run it
```bash
docker compose up -d db
docker compose run --rm odoo -d shop -i seasonal_catalog --stop-after-init
docker compose up -d
```
Open http://localhost:8069 (shop at `/shop`) and log in with `admin` / `admin`. These credentials are for local use only.

Demo products load when the database is first created with demo data, which is the default for the command above.

## Test it
```bash
docker compose run --rm odoo -d shop -u seasonal_catalog --test-enable --test-tags /seasonal_catalog --stop-after-init
```
>>>>>>> ac3a42e (Add seasonal catalog module for Odoo 18)
