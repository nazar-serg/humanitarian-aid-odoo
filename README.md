# Humanitarian Aid for Odoo 18

An Odoo 18 module (`humanitarian_aid`) for managing humanitarian aid requests: from registering a beneficiary's request, through coordinator approval, to issuing goods from a warehouse and printing a delivery act. The repository includes a Docker Compose setup for running Odoo locally.

> The user interface (labels, messages, report) is in Ukrainian.

## Features

- **Aid requests** (`humanitarian.request`) with an auto-generated number (`HA-0001`, ...), beneficiary, description, request lines, and a chatter with activity tracking.
- **Workflow:** `Draft` → `Approved` → `Delivered`, with the option to reset back to `Draft`.
- **Warehouse** (`humanitarian.product`): products with stock balances. The balance can never be negative, and product names are unique.
- **Stock movements** (`humanitarian.stock.move`): every delivery creates an *out* movement, and every reset of a delivered request creates an *in* (return) movement. This gives a full audit trail.
- **Stock checks on delivery:** quantities are summed per product across all lines, and delivery fails with a clear error if stock is insufficient. Nothing is written in that case.
- **Bulk approval wizard:** approve several draft requests at once and optionally leave a comment in each request's chatter.
- **Delivery act:** a printable QWeb report for delivered requests.
- **Beneficiaries:** `res.partner` is extended with an "aid recipient" flag and a smart button showing the partner's requests.
- **Data protection:** lines can only be added, edited or removed while the request is in `Draft`. Only draft requests can be deleted. Quantities must be greater than zero.

## Roles and access

| Role | Group | Permissions |
|------|-------|-------------|
| Internal user | `base.group_user` | Create requests and see **only their own**. Read and create products. Read and create stock movements. |
| Coordinator | `group_humanitarian_coordinator` | See **all** requests, **approve** requests, fully manage products (including deletion), reset requests. |
| Issuer | `group_humanitarian_issuer` | **Deliver** approved requests (deduct stock), reset requests. |

Role checks are enforced in the model methods (`action_approve`, `action_deliver`, `action_reset`), not only in the UI.

## Project structure

```
.
├── docker-compose.yml            # Odoo 18 + PostgreSQL 16
└── custom-addons/
    └── humanitarian_aid/
        ├── __manifest__.py
        ├── data/sequence.xml     # Request number sequence (HA-0001)
        ├── models/
        │   ├── aid_request.py        # Request and workflow logic
        │   ├── aid_request_line.py   # Request lines and validation
        │   ├── aid_product.py        # Warehouse products
        │   ├── stock_move.py         # Stock movement journal
        │   ├── approve_wizard.py     # Bulk approval wizard
        │   └── res_partner.py        # Beneficiary extension
        ├── security/             # Groups, record rules, access rights
        ├── views/                # Views, wizard, delivery act report
        └── tests/test_delivery.py
```

## Getting started

### Requirements

- Docker and Docker Compose

### Run

```bash
docker compose up -d
```

Open <http://localhost:8069>, create a database, then enable developer mode and go to **Apps → Update Apps List**. Search for **Гуманітарна допомога** (Humanitarian Aid) and click **Install**.

The `custom-addons` folder is mounted into the container at `/mnt/extra-addons`, so code changes are picked up after restarting the Odoo container or upgrading the module.

### Upgrade the module after changes

```bash
docker compose exec odoo odoo -d <your_db> -u humanitarian_aid --stop-after-init
docker compose restart odoo
```

### Run the tests

```bash
docker compose exec odoo odoo -d <test_db> -i humanitarian_aid \
    --test-tags /humanitarian_aid --stop-after-init
```

The tests cover stock deduction on delivery, rejection of over-limit deliveries, stock return on reset, stock movement records, quantity validation, and rendering of the delivery act.

## Typical workflow

1. A user creates a request, selects a beneficiary, and adds lines (product and quantity).
2. A **Coordinator** approves it, either individually or in bulk via the wizard.
3. An **Issuer** delivers it. Stock is deducted, a stock movement is logged, and the issuer and date are recorded.
4. The delivery act can be printed from the request.
5. If needed, a Coordinator or Issuer resets the request to `Draft`. Delivered goods are returned to stock automatically.

## Configuration notes

The default database credentials in `docker-compose.yml` (`odoo` / `odoo`) are meant for local development only. Change them before any non-local deployment.

## License

LGPL-3. See the `license` key in `__manifest__.py`.

## Author

Sergii Nazarenko
