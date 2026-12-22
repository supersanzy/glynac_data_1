# Glynac DATA-1
## Configuration-Driven Multi-Organisation Medallion Data Pipeline

A Python-powered data engineering platform that generates synthetic retail data, exports it to ORC, stores it in S3-compatible object storage, and transforms it through Bronze, Silver and Gold layers using ClickHouse.

The platform demonstrates configuration-driven pipeline development, data modelling, organisation-level isolation, historical snapshot management, data quality validation, automated schema discovery and workflow orchestration with Apache Airflow.

---

# Table of Contents

1. [Project Overview](#1-project-overview)
2. [Project Objectives](#2-project-objectives)
3. [System Architecture](#3-system-architecture)
4. [Technology Stack](#4-technology-stack)
5. [Repository Structure](#5-repository-structure)
6. [Synthetic Data Generation Framework](#6-synthetic-data-generation-framework)
7. [ORC Export and Object Storage](#7-orc-export-and-object-storage)
8. [Bronze Layer: Raw Data Ingestion](#8-bronze-layer-raw-data-ingestion)
9. [Silver Layer: Normalisation and Data Quality](#9-silver-layer-normalisation-and-data-quality)
10. [Historical Snapshots and Current-State Modelling](#10-historical-snapshots-and-current-state-modelling)
11. [Multi-Organisation Isolation and ID Collision](#11-multi-organisation-isolation-and-id-collision)
12. [Gold Layer: Analytical Data Models](#12-gold-layer-analytical-data-models)
13. [ClickHouse Table Engine Decisions](#13-clickhouse-table-engine-decisions)
14. [Python Schema Auto-Configuration](#14-python-schema-auto-configuration)
15. [Apache Airflow Orchestration](#15-apache-airflow-orchestration)
16. [Testing and Validation](#16-testing-and-validation)
17. [Reproducing the Project](#17-reproducing-the-project)
18. [Useful Queries and Verification](#18-useful-queries-and-verification)
19. [Engineering Decisions and Trade-offs](#19-engineering-decisions-and-trade-offs)
20. [Limitations and Future Improvements](#20-limitations-and-future-improvements)

---

# 1. Project Overview

Glynac DATA-1 is a configuration-driven data engineering project built to demonstrate how raw data belonging to multiple organisations can be ingested, processed, validated and transformed into analytical datasets.

The project uses a simulated e-commerce environment involving three independent organisations.

Each organisation generates data across seven processing dates. The generated datasets are exported as ORC files and uploaded to S3-compatible object storage.

ClickHouse provides the storage and processing engine for the three medallion layers.

The project follows this processing model:

- **Bronze:** Exposes raw ORC datasets through ClickHouse external S3 tables.
- **Silver:** Normalises and deduplicates records, applies data quality rules and preserves historical processing-date snapshots.
- **Current State:** Provides views containing the latest available record for each organisation-specific business entity.
- **Gold:** Produces analytical datasets for sales, product performance and payment analysis.

Apache Airflow orchestrates the Silver, current-state and Gold transformation workflow.

Rather than hardcoding every transformation into individual scripts, the project uses YAML configuration files to define table structures, source and target mappings, deduplication rules, storage settings and analytical queries.

This makes the implementation easier to extend and maintain.

## Project Scope

The implementation covers:

- Synthetic data generation for 12 related business entities.
- Three simulated organisations.
- Seven processing dates.
- ORC file generation.
- S3-compatible object storage integration.
- ClickHouse external Bronze tables.
- YAML-driven Silver transformations.
- Historical snapshot preservation.
- Current-state views.
- Data quality validation.
- Cross-organisation ID collision demonstration.
- Three Gold analytical models.
- Organisation-isolation guard tests.
- Python-based Bronze schema auto-configuration.
- Docker Compose infrastructure.
- Apache Airflow scheduling and orchestration.

---

# 2. Project Objectives

The primary objectives were to:

1. Build a reusable synthetic data generation framework.
2. Generate relationally connected datasets for multiple organisations.
3. Store generated datasets in a columnar format suitable for analytical processing.
4. Implement a Bronze ingestion layer that queries ORC files directly from object storage.
5. Build a configuration-driven Silver transformation framework.
6. Enforce organisation-aware business keys and deduplication.
7. Preserve historical snapshots while exposing current-state records.
8. Implement data quality and relational integrity checks.
9. Demonstrate that identical business identifiers can exist across different organisations without causing data loss.
10. Build analytical Gold models with organisation-aware aggregations.
11. Develop a Python utility that inspects ORC schemas and generates draft Bronze configurations.
12. Orchestrate downstream transformations using Apache Airflow.

---

# 3. System Architecture

## 3.1 High-Level Architecture

```mermaid
flowchart TD

    A["YAML Generation Configuration"]
    B["Python Data Generation Framework"]
    C["ORC Exporter"]
    D["S3-Compatible Object Storage<br/>Silo"]
    E["Bronze Layer<br/>ClickHouse External S3 Tables"]
    F["Silver Layer<br/>Normalised and Deduplicated Tables"]
    G["Historical Snapshots"]
    H["Current-State Views"]
    I["Gold Layer<br/>Analytical Models"]
    J["Data Consumption"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    H --> I
    I --> J
```

## 3.2 Infrastructure Architecture

```mermaid
flowchart TB

    subgraph Docker["Docker Compose Environment"]
        AF["Airflow Webserver"]
        AS["Airflow Scheduler"]
        PG["PostgreSQL<br/>Airflow Metadata"]
        CH["ClickHouse"]
        SI["Silo<br/>S3-Compatible Storage"]

        AF --> PG
        AS --> PG
        AS --> CH
        CH --> SI
    end

    PY["Host Python Environment"]
    CFG["YAML Configurations"]
    ORC["Generated ORC Files"]

    PY --> CFG
    PY --> ORC
    ORC --> SI
    AF --> AS
```

The host Python environment runs the data generation, Bronze, Silver, Gold and testing scripts.

The Airflow services run inside Docker and execute the downstream transformation scripts using the project mounted into the containers.

ClickHouse accesses object storage through its S3 integration and a named collection.

## 3.3 Data Flow

The pipeline follows this sequence:

1. YAML configurations define the organisations, generation rules and processing dates.
2. Python generates related business records.
3. Generated records are converted into ORC files.
4. ORC files are uploaded to Silo.
5. Bronze external tables expose the ORC data through ClickHouse.
6. Silver configurations define normalisation, deduplication and target table structures.
7. Silver tables preserve organisation-specific records across processing dates.
8. Current-state views select the latest available snapshot.
9. Gold configurations define analytical queries and target table structures.
10. Airflow orchestrates the Silver, current-state and Gold workflow.

---

# 4. Technology Stack

| Technology | Responsibility |
|---|---|
| Python | Data generation, orchestration logic and pipeline builders |
| PyArrow | ORC creation and schema inspection |
| YAML | Data generation and transformation configuration |
| MinIO Python SDK | Object storage connectivity and file uploads |
| Silo | S3-compatible object storage |
| ClickHouse | Bronze, Silver and Gold data processing |
| clickhouse-connect | Python-to-ClickHouse connectivity |
| Apache Airflow 2.10.5 | Workflow scheduling and orchestration |
| PostgreSQL 16 | Airflow metadata database |
| Docker Compose | Local infrastructure management |
| unittest | Automated tests |
| uv | Python dependency and environment management |

## Python Environment

The host project uses Python 3.13 or a compatible version satisfying the project's Python requirement.

Airflow runs separately using the Python 3.11-based image:

```dockerfile
FROM apache/airflow:2.10.5-python3.11
```

This separation allows the host project and Airflow to maintain their own dependency environments.

The Airflow image installs only the dependencies required by its transformation tasks:

- clickhouse-connect
- PyYAML
- python-dotenv

The host environment includes additional dependencies such as PyArrow and the MinIO SDK.

---

# 5. Repository Structure

```text
glynac_data_1/
│
├── airflow-config/
│
├── clickhouse/
│   ├── config.d/
│   │   └── s3_named_collection.xml
│   └── users.d/
│       └── users.xml
│
├── config/
│   ├── bronze/
│   │   ├── categories.yaml
│   │   ├── customers.yaml
│   │   ├── discounts.yaml
│   │   ├── inventory.yaml
│   │   ├── order_items.yaml
│   │   ├── orders.yaml
│   │   ├── payments.yaml
│   │   ├── products.yaml
│   │   ├── returns.yaml
│   │   ├── reviews.yaml
│   │   ├── shipments.yaml
│   │   ├── suppliers.yaml
│   │   └── customers_generated.yaml
│   │
│   ├── silver/
│   │   └── [Silver table configurations]
│   │
│   ├── gold/
│   │   ├── daily_sales_summary.yaml
│   │   ├── payment_summary.yaml
│   │   └── product_performance.yaml
│   │
│   ├── execution_config.yaml
│   ├── generation_rules.yaml
│   ├── organisations.yaml
│   └── processing_dates.yaml
│
├── dags/
│   └── glynac_medallion_pipeline.py
│
├── scripts/
│   ├── schema_autoconfig.py
│   └── seed_cross_org_collision.py
│
├── sql/
│   ├── bronze/
│   │   └── customers.sql
│   └── silver/
│       ├── business_rule_checks.sql
│       ├── null_checks.sql
│       ├── referential_jntegrity_checks.sql
│       └── uniqueness_checks.sql
│
├── src/
│   ├── bronze/
│   │   └── table_builder.py
│   │
│   ├── data_generator/
│   │   ├── config_loader.py
│   │   ├── config_validator.py
│   │   ├── generation_orchestrator.py
│   │   ├── id_generator.py
│   │   └── record_generator.py
│   │
│   ├── gold/
│   │   └── table_builder.py
│   │
│   ├── silver/
│   │   ├── current_state_builder.py
│   │   └── table_builder.py
│   │
│   └── storage/
│       ├── minio_connection.py
│       └── orc_exporter.py
│
├── tests/
│   ├── test_discount_generator.py
│   ├── test_gold_org_isolation.py
│   ├── test_id_generator.py
│   ├── test_inventory_generator.py
│   ├── test_order_generator.py
│   ├── test_order_item_generator.py
│   ├── test_payment_generator.py
│   ├── test_product_generator.py
│   ├── test_record_generator.py
│   ├── test_reference_generator.py
│   ├── test_return_generator.py
│   ├── test_review_generator.py
│   └── test_shipment_generator.py
│
├── .env.example
├── .gitignore
├── .python-version
├── Dockerfile.airflow
├── docker-compose.yml
├── pyproject.toml
├── requirements-airflow.txt
├── uv.lock
└── README.md
```

## Directory Responsibilities

### `config/`

Contains YAML files defining generation behaviour, entity schemas, Silver transformations and Gold analytical models.

### `src/data_generator/`

Contains the synthetic data generation framework.

### `src/storage/`

Handles ORC file creation and communication with S3-compatible object storage.

### `src/bronze/`

Generates ClickHouse external table and view definitions from Bronze YAML configurations.

### `src/silver/`

Builds Silver tables and current-state views.

### `src/gold/`

Builds the analytical Gold tables from configured SQL queries.

### `scripts/`

Contains standalone utilities for schema auto-configuration and the cross-organisation collision demonstration.

### `sql/`

Contains SQL validation checks for the Silver layer and supporting Bronze SQL.

### `tests/`

Contains automated tests for the generator and organisation-isolation safeguards.

### `dags/`

Contains the Airflow DAG responsible for downstream pipeline orchestration.

---

# 6. Synthetic Data Generation Framework

The synthetic data generator was built to simulate a retail/e-commerce environment with related entities and controlled record generation.

Rather than relying on an externally supplied dataset, the project generates its own source data.

## 6.1 Organisations

Three fictional organisations are configured in `config/organisations.yaml`.

| Organisation ID | Name |
|---|---|
| ORG_001 | UrbanMart |
| ORG_002 | TechHaven |
| ORG_003 | DailyNeeds |

Each organisation generates its own records and maintains its own business relationships.

## 6.2 Generated Entities

The generator produces twelve entities.

| Entity | Description |
|---|---|
| Customers | Customer information |
| Categories | Product classification |
| Suppliers | Product suppliers |
| Products | Product catalogue |
| Discounts | Discount definitions |
| Orders | Customer purchases |
| Order Items | Individual products within orders |
| Payments | Payment transactions |
| Inventory | Product stock information |
| Shipments | Order delivery information |
| Returns | Customer return requests |
| Reviews | Customer product reviews |

## 6.3 Processing Dates

Data is generated across seven processing dates:

```text
2026-11-10
2026-11-11
2026-11-12
2026-11-13
2026-11-14
2026-11-15
2026-11-16
```

The processing schedule is defined in:

```text
config/processing_dates.yaml
```

The first processing date represents initial generation, while subsequent dates use incremental generation rules.

## 6.4 Generation Configuration

The generator uses multiple configuration files.

| Configuration | Responsibility |
|---|---|
| `organisations.yaml` | Defines the organisations |
| `generation_rules.yaml` | Defines initial counts, incremental records, update limits and business rules |
| `execution_config.yaml` | Defines execution, retry, integrity and recovery behaviour |
| `processing_dates.yaml` | Defines the processing date range and generation schedule |

### Initial and Incremental Generation

The generation rules distinguish between initial records and additional records.

For example:

| Entity | Initial Records | New Records |
|---|---:|---:|
| Customers | 30 | 5 |
| Categories | 8 | 0 |
| Suppliers | 5 | 0 |
| Products | 25 | 4 |
| Discounts | 5 | 2 |
| Orders | 60 | 20 |
| Order Items | 120 | 35 |
| Payments | 60 | 20 |
| Inventory | 25 | 4 |
| Shipments | 43 | 6 |
| Returns | 10 | 1 |
| Reviews | 35 | 3 |

These values are configured per organisation.

## 6.5 Generation Architecture

The generation framework separates responsibilities into individual modules.

### `config_loader.py`

Loads the YAML configuration files required by the generator.

### `config_validator.py`

Validates configuration values before generation.

This prevents invalid record counts, malformed identifiers and inconsistent generation settings from proceeding unnoticed.

### `id_generator.py`

Generates entity-specific identifiers using organisation and entity information.

The generator uses identifiable prefixes:

```text
CUST
CAT
SUP
PROD
DISC
ORD
ITEM
PAY
INV
SHIP
RET
REV
```

### `record_generator.py`

Contains the entity-specific record generation functions.

It also validates relationships between generated records.

For example:

- Products must reference valid categories and suppliers belonging to the same organisation.
- Orders must reference valid customers.
- Order items must reference valid orders and products.
- Payments must reference valid orders.
- Shipments must satisfy order and payment eligibility rules.
- Returns must reference delivered orders.
- Reviews must reference eligible delivered order items and customers.

These checks prevent the generator from creating obviously invalid relational data.

### `generation_orchestrator.py`

Coordinates the generation process.

It loads configurations, processes organisations and dates, coordinates entity generation and invokes the ORC export workflow.

The generator uses a fixed random seed to support reproducible output.

## 6.6 Business Rules

The generator includes controlled business logic for:

- Order status distributions.
- Order lifecycle transitions.
- Payment lifecycle.
- Shipment eligibility.
- Return eligibility.
- Review eligibility.
- Inventory constraints.
- Organisation ownership.
- Referential integrity.

For example, shipments are generated only for eligible orders with successful payments.

Returns and reviews are generated using delivered-order eligibility rules.

This makes the generated dataset more realistic than simply creating unrelated random rows.

## 6.7 Running the Generator

From the project root:

```bash
python src/data_generator/generation_orchestrator.py
```

The generation orchestrator coordinates record generation, ORC export and upload.

---

# 7. ORC Export and Object Storage

## 7.1 Why ORC?

ORC is a columnar storage format designed for analytical workloads.

Instead of storing records as row-oriented text, ORC stores data in a columnar structure.

This provides benefits such as:

- Efficient column-based access.
- Compression.
- Typed data storage.
- Improved analytical scanning.

PyArrow is used to create ORC files from generated Python records.

## 7.2 ORC Exporter

Implementation:

```text
src/storage/orc_exporter.py
```

The exporter:

1. Receives generated records.
2. Converts the Python records into a PyArrow table.
3. Creates the local destination directory.
4. Writes the records to ORC format.
5. Uploads the resulting file to object storage.

The export and upload process is integrated into the generation workflow.

## 7.3 Object Storage Connection

Implementation:

```text
src/storage/minio_connection.py
```

The module uses the MinIO Python SDK to communicate with the S3-compatible storage service.

Connection credentials are obtained from environment variables:

```env
MINIO_ROOT_USER=
MINIO_ROOT_PASSWORD=
BUCKET_NAME=
```

The storage connection uses the local endpoint:

```text
localhost:9000
```

The configured bucket is:

```text
glynac-data
```

The bucket must exist before files are uploaded.

## 7.4 Object Naming Convention

Generated files follow this structure:

```text
source/{entity}/{org_id}/{processing_date}/data.orc
```

Example:

```text
source/customers/ORG_001/2026-11-10/data.orc
source/orders/ORG_002/2026-11-12/data.orc
source/payments/ORG_003/2026-11-16/data.orc
```

This layout separates datasets by entity, organisation and processing date.

It also provides useful metadata through the object path.

---

# 8. Bronze Layer: Raw Data Ingestion

The Bronze layer provides access to the raw ORC files stored in object storage.

Instead of first copying the files into ordinary ClickHouse tables, the project uses ClickHouse's S3 table engine to query the ORC objects directly.

## 8.1 Bronze Builder

Implementation:

```text
src/bronze/table_builder.py
```

The builder reads the YAML configurations in:

```text
config/bronze/
```

For each configuration, it:

1. Loads the source and target definitions.
2. Constructs the object storage URL.
3. Generates an external S3 table definition.
4. Creates the raw table in ClickHouse.
5. Generates a Bronze view.
6. Creates or replaces the view.

## 8.2 Named Collection

ClickHouse uses a named collection called:

```text
glynac_silo
```

The configuration is defined in:

```text
clickhouse/config.d/s3_named_collection.xml
```

Example:

```xml
<clickhouse>
    <named_collections>
        <glynac_silo>
            <url>http://minio:9000/glynac-data/</url>
            <access_key_id>${env.MINIO_ROOT_USER}</access_key_id>
            <secret_access_key>${env.MINIO_ROOT_PASSWORD}</secret_access_key>
        </glynac_silo>
    </named_collections>
</clickhouse>
```

The named collection centralises the object-storage connection details.

This avoids repeating credentials in every Bronze table definition.

The hostname `minio` is used because ClickHouse communicates with the storage service through the Docker Compose network.

The named collection is referenced in the generated S3 table definitions.

## 8.3 Raw Tables and Bronze Views

For each entity, the Bronze builder creates:

- A raw external S3 table.
- A Bronze view.

For example:

```text
bronze.customers_raw
bronze.customers
```

The raw table reads the ORC files.

The Bronze view exposes the source columns and derives `processing_date` from the object's `_path`.

Conceptually:

```sql
SELECT
    customer_id,
    org_id,
    first_name,
    last_name,
    email,
    phone,
    toDate(
        extract(
            _path,
            '/([0-9]{4}-[0-9]{2}-[0-9]{2})/data[.]orc$'
        )
    ) AS processing_date
FROM bronze.customers_raw;
```

This allows downstream processing to identify the processing date without requiring it to be physically embedded in every generated ORC record.

The organisation identifier is retained from the generated data itself.

## 8.4 Why External Tables?

The external table approach avoids unnecessary copying during raw ingestion.

The Bronze layer can expose files directly from object storage while allowing ClickHouse to handle downstream analytical processing.

---

# 9. Silver Layer: Normalisation and Data Quality

The Silver layer transforms raw Bronze data into structured and validated datasets.

It uses YAML configurations to define:

- Source database and table.
- Target database and table.
- Column names and data types.
- Storage engine.
- Partitioning and ordering.
- Business keys.
- Deduplication rules.
- Column transformations.
- Loading strategy.

## 9.1 Silver Builder

Implementation:

```text
src/silver/table_builder.py
```

The builder processes all YAML configurations under:

```text
config/silver/
```

Its main responsibilities are:

1. Load a Silver configuration.
2. Generate the target ClickHouse table definition.
3. Create the target table if it does not exist.
4. Apply the configured loading strategy.
5. Generate the transformation query.
6. Apply column transformations.
7. Deduplicate records.
8. Insert the resulting records into the Silver table.

## 9.2 Configuration-Driven Transformations

The Silver framework supports configured transformations rather than requiring every table to have a separate hardcoded SQL implementation.

Examples include:

**Trimming whitespace:**

```sql
trimBoth(column_name)
```

**Lowercasing and trimming:**

```sql
lowerUTF8(trimBoth(column_name))
```

These transformations help standardise string values before they enter the Silver layer.

## 9.3 Business Keys

The project uses organisation-aware composite business keys.

The general structure is:

```text
org_id + entity_id + processing_date
```

For customers:

```text
org_id + customer_id + processing_date
```

For orders:

```text
org_id + order_id + processing_date
```

For products:

```text
org_id + product_id + processing_date
```

Including `org_id` prevents identical identifiers belonging to different organisations from being treated as the same business entity.

Including `processing_date` preserves the distinction between snapshots from different processing dates.

## 9.4 Deduplication

The Silver builder uses the ClickHouse `row_number()` window function.

Conceptually:

```sql
WITH transformed AS
(
    SELECT *
    FROM bronze.customers
),

ranked AS
(
    SELECT
        *,
        row_number() OVER
        (
            PARTITION BY
                org_id,
                customer_id,
                processing_date

            ORDER BY
                email ASC,
                first_name ASC,
                last_name ASC,
                phone ASC
        ) AS row_num

    FROM transformed
)

SELECT *
FROM ranked
WHERE row_num = 1;
```

This ensures that the Silver output contains one selected record per configured business key for each processing date.

The configured ordering determines which record is retained when duplicates exist.

## 9.5 Full-Refresh Strategy

The Silver builder uses a full-refresh loading strategy.

The process is:

1. Create the target table if it does not exist.
2. Truncate existing target data.
3. Re-run the transformation against Bronze.
4. Insert the transformed results.

Full refresh means that the target table is rebuilt from its source data during execution.

It does not mean that historical snapshots disappear permanently.

Because the Bronze source retains the datasets for all seven processing dates, the Silver builder can reload the historical snapshots during each refresh.

## 9.6 Data Quality Checks

The project includes SQL validation files under:

```text
sql/silver/
```

The validation categories include:

| Check | Purpose |
|---|---|
| Null checks | Identify missing required values |
| Uniqueness checks | Detect duplicate business keys |
| Referential integrity | Validate parent-child relationships |
| Business-rule checks | Validate business constraints |

Additional validation performed during development included:

- Monetary consistency.
- Payment status validation.
- Order and order-item reconciliation.
- Parent-child relationship validation.
- Organisation-level record separation.

These checks help ensure that downstream analytical tables are built from trustworthy Silver datasets.

---

# 10. Historical Snapshots and Current-State Modelling

One important distinction in the project is the difference between historical snapshots and current-state records.

## 10.1 Historical Snapshots

The Silver tables retain records associated with their processing dates.

For example:

| org_id | customer_id | first_name | processing_date |
|---|---|---|---|
| ORG_001 | CUST_001 | James | 2026-11-10 |
| ORG_001 | CUST_001 | James | 2026-11-11 |
| ORG_001 | CUST_001 | Michael | 2026-11-12 |

These records allow the pipeline to retain a view of the entity at different processing dates.

They represent snapshot history, not necessarily every individual event or every intermediate change that occurred between snapshots.

## 10.2 Current-State Builder

Implementation:

```text
src/silver/current_state_builder.py
```

The current-state builder creates views for the twelve Silver entities.

The naming convention is:

```text
customers_current
orders_current
products_current
payments_current
```

The same convention applies to the remaining entities.

## 10.3 How Current-State Views Work

The builder reads the Silver configuration and uses the configured business key.

It removes `processing_date` from the key used to identify the entity.

It then selects the latest available processing-date record.

Conceptually:

```sql
SELECT *
FROM
(
    SELECT
        *,
        row_number() OVER
        (
            PARTITION BY
                org_id,
                customer_id

            ORDER BY processing_date DESC
        ) AS row_num

    FROM silver.customers
)
WHERE row_num = 1;
```

The current-state view therefore returns one latest available snapshot per organisation and business entity.

## 10.4 Why Both Are Needed

Historical snapshots and current-state views serve different purposes.

| Historical Silver Table | Current-State View |
|---|---|
| Retains processing-date snapshots | Returns the latest available snapshot |
| Supports historical comparisons | Simplifies current-state queries |
| Contains multiple versions of an entity | Returns one selected version per entity |
| Preserves processing-date context | Uses processing date to determine recency |

Maintaining both avoids sacrificing historical visibility just to simplify downstream queries.

---

# 11. Multi-Organisation Isolation and ID Collision

Organisation isolation is one of the most important engineering requirements in this project.

In a multi-organisation platform, business identifiers cannot automatically be assumed to be globally unique.

Two organisations may independently generate the same customer ID, order ID or product ID.

A pipeline that deduplicates using only the entity identifier could incorrectly merge records belonging to different organisations.

## 11.1 Deliberate Collision Demonstration

The project includes a collision demonstration implemented in:

```text
scripts/seed_cross_org_collision.py
```

The script deliberately introduces the same customer identifier into two different organisations.

| org_id | customer_id | Customer |
|---|---|---|
| ORG_001 | CUST_COLLISION_001 | Alex Johnson |
| ORG_002 | CUST_COLLISION_001 | Michael Brown |

Although both records have the same customer ID, they represent different customers.

## 11.2 Why This Collision Matters

Consider an unsafe deduplication strategy:

```sql
PARTITION BY customer_id
```

Both customers would belong to the same partition.

The window function could retain one record and discard the other.

This would cause data loss and violate the organisation boundary.

The correct strategy is:

```sql
PARTITION BY
    org_id,
    customer_id,
    processing_date
```

Now the two records belong to different partitions.

The pipeline can retain both customers without treating one as a duplicate of the other.

## 11.3 Collision Backup

The collision script creates a backup of affected objects before modifying the source data.

The backup is used to preserve the original dataset and support recovery during testing.

The backup directory is excluded from Git because it contains generated local data rather than source code.

## 11.4 Gold Organisation Isolation

Organisation isolation must continue beyond Silver.

Gold analytical queries must also group their results by organisation.

For example, a daily sales aggregation should group by:

```sql
GROUP BY
    org_id,
    processing_date
```

Without organisation grouping, sales from different organisations could be combined into a single analytical result.

## 11.5 Automated Guard Tests

Implementation:

```text
tests/test_gold_org_isolation.py
```

The tests verify that:

1. Gold aggregation configurations include `org_id` in their grouping logic.
2. The guard detects an unsafe aggregation without organisation grouping.
3. Qualified identifiers such as `oi.org_id` are accepted.

This provides automated protection against accidental removal of organisation-level grouping.

The collision demonstration protects the Silver deduplication boundary, while the Gold guard tests protect analytical aggregation boundaries.

---

# 12. Gold Layer: Analytical Data Models

The Gold layer produces business-oriented analytical tables from Silver data.

Three analytical models were implemented.

## 12.1 Gold Builder

Implementation:

```text
src/gold/table_builder.py
```

Configurations are stored under:

```text
config/gold/
```

The builder:

1. Loads each Gold YAML configuration.
2. Generates the target table definition.
3. Creates the target table.
4. Applies the configured loading strategy.
5. Executes the configured analytical query.
6. Inserts the aggregated results.

The Gold framework separates SQL logic from the execution engine.

This allows new analytical models to be introduced through YAML configurations without rewriting the builder for every model.

## 12.2 Daily Sales Summary

Configuration:

```text
config/gold/daily_sales_summary.yaml
```

Sources:

```text
silver.orders
silver.order_items
```

Target:

```text
gold.daily_sales
```

The model produces daily sales metrics for each organisation.

### Metrics

| Metric | Description |
|---|---|
| total_orders | Total orders |
| delivered_orders | Orders marked as delivered |
| cancelled_orders | Cancelled orders |
| processing_orders | Orders still processing |
| total_revenue | Total sales revenue |
| average_order_value | Average order value |
| total_items_sold | Total quantity of items sold |

### Transformation Logic

The model first calculates order-item totals at the appropriate order level.

It then joins these results to Silver orders and aggregates them by organisation and processing date.

The order-level aggregation prevents the order totals from being incorrectly inflated when an order contains multiple items.

The final aggregation is organisation-aware.

## 12.3 Product Performance

Configuration:

```text
config/gold/product_performance.yaml
```

Sources:

```text
silver.order_items
silver.products
silver.categories
```

Target:

```text
gold.product_performance
```

### Metrics

| Metric | Description |
|---|---|
| units_sold | Total units sold |
| unique_orders | Number of distinct orders |
| revenue | Total product revenue |
| weighted_average_selling_price | Revenue divided by units sold |

The model joins order items with product and category information.

It groups the results by organisation, processing date, product and category.

The weighted average selling price is calculated using total revenue divided by total units sold.

This is more appropriate than taking a simple average of individual item prices when quantities differ.

## 12.4 Payment Summary

Configuration:

```text
config/gold/payment_summary.yaml
```

Source:

```text
silver.payments
```

Target:

```text
gold.payment_summary
```

### Metrics

| Metric | Description |
|---|---|
| total_payments | Total payment records |
| successful_payments | Successful payment count |
| failed_payments | Failed payment count |
| pending_payments | Pending payment count |
| total_amount | Total payment amount |
| successful_amount | Amount associated with successful payments |
| failed_amount | Amount associated with failed payments |
| success_rate | Successful payments as a percentage of all payment records |

The success rate uses all payment records as its denominator, including pending records.

The model groups by:

- Organisation.
- Processing date.
- Payment method.

## 12.5 Why These Models?

The Gold models provide different analytical perspectives:

- Daily Sales Summary answers sales and order-performance questions.
- Product Performance identifies product-level sales performance.
- Payment Summary provides visibility into payment outcomes and amounts.

Together, they demonstrate how normalised operational data can be transformed into useful analytical datasets.

---

# 13. ClickHouse Table Engine Decisions

The project uses ClickHouse MergeTree tables for Silver and Gold targets.

## 13.1 Why MergeTree?

MergeTree is suitable for storing ordinary rows in analytical workloads.

It supports:

- Partitioning.
- Sorting.
- Efficient analytical queries.
- Data organisation through the `ORDER BY` key.

The project uses full-refresh transformations that calculate final results before inserting them into the target tables.

For this reason, ordinary MergeTree tables are appropriate for the implemented Gold models.

## 13.2 Why Not SummingMergeTree?

SummingMergeTree is useful when numeric values with matching sorting keys should be summed during background merges.

However, the current Gold implementation calculates final aggregates before insertion.

Using SummingMergeTree would introduce additional considerations around merge behaviour and query correctness without providing a necessary benefit for the current workload.

## 13.3 Why Not AggregatingMergeTree?

AggregatingMergeTree is designed to store aggregate states.

Functions such as:

```sql
sumState()
countState()
```

can store intermediate aggregate states that are later combined using:

```sql
sumMerge()
countMerge()
```

It would be useful for a future incremental aggregation implementation.

However, the current pipeline stores final aggregated values, so MergeTree is the simpler and more appropriate choice.

---

# 14. Python Schema Auto-Configuration

The project includes a standalone Python utility:

```text
scripts/schema_autoconfig.py
```

Its purpose is to inspect an ORC file and generate a draft Bronze YAML configuration from its schema.

## 14.1 Why Was It Needed?

Creating Bronze configurations manually for every new dataset can become repetitive.

Each configuration needs details such as:

- Source endpoint.
- Bucket.
- Object path.
- File format.
- Target database and table.
- Column names.
- ClickHouse data types.

The schema auto-configuration utility reduces this manual work by discovering the ORC schema automatically.

## 14.2 How It Works

The utility uses PyArrow's ORC support to inspect the file.

It then:

1. Opens the supplied ORC file.
2. Reads its schema.
3. Extracts column names and data types.
4. Maps PyArrow types to ClickHouse types.
5. Builds a draft Bronze YAML configuration.
6. Writes the configuration to the specified output path.

## 14.3 Data Type Mapping

The utility supports mappings for types including:

| PyArrow Type | ClickHouse Type |
|---|---|
| String | String |
| Boolean | Bool |
| Int8 | Int8 |
| Int16 | Int16 |
| Int32 | Int32 |
| Int64 | Int64 |
| UInt8 | UInt8 |
| UInt16 | UInt16 |
| UInt32 | UInt32 |
| UInt64 | UInt64 |
| Float32 | Float32 |
| Float64 | Float64 |
| Decimal | Decimal(precision, scale) |
| Date | Date |
| Timestamp | DateTime64(3) |
| Binary | String |
| List | Array(inner type) |

## 14.4 Command-Line Usage

Example:

```bash
python scripts/schema_autoconfig.py \
    --file path/to/customers.orc \
    --table customers \
    --output config/bronze/customers_generated.yaml
```

Optional endpoint and bucket arguments can also be supplied.

The generated configuration provides a starting point for creating a new Bronze table.

## 14.5 What the Utility Does Not Infer

Schema discovery is not the same as business modelling.

The utility discovers physical column structures and data types.

It does not automatically determine:

- Primary or business keys.
- Foreign-key relationships.
- Business rules.
- Deduplication strategy.
- Silver transformations.
- Gold analytical metrics.

These still require engineering decisions.

This separation is intentional: physical schema discovery can be automated, but business semantics must be defined correctly.

---

# 15. Apache Airflow Orchestration

Apache Airflow is used to schedule and orchestrate the downstream medallion transformations.

The project uses:

```text
Apache Airflow 2.10.5
LocalExecutor
PostgreSQL 16
```

## 15.1 Why Airflow?

Executing transformation scripts manually is manageable during development, but a repeatable data platform needs a scheduler and dependency management.

Airflow provides:

- Scheduled execution.
- Task dependency management.
- Execution monitoring.
- Task-level logs.
- Failure visibility.
- Manual DAG triggering.

## 15.2 Docker Services

The Compose environment contains:

| Service | Responsibility |
|---|---|
| minio | S3-compatible object storage |
| clickhouse | Analytical database |
| airflow-postgres | Airflow metadata storage |
| airflow-init | Airflow database migration and initial user creation |
| airflow-webserver | Airflow user interface |
| airflow-scheduler | DAG scheduling and task execution |

The Airflow services share a common Docker image built using:

```text
Dockerfile.airflow
```

## 15.3 DAG Definition

Implementation:

```text
dags/glynac_medallion_pipeline.py
```

DAG ID:

```text
glynac_medallion_pipeline
```

Schedule:

```text
0 1 * * *
```

This represents daily execution at 01:00.

The DAG uses:

```python
catchup=False
```

This prevents Airflow from automatically creating historical scheduled runs for missed intervals.

## 15.4 Task Dependencies

The DAG contains three tasks:

```text
run_silver
run_current_state
run_gold
```

Execution order:

```mermaid
flowchart TD

    A["run_silver"]
    B["run_current_state"]
    C["run_gold"]

    A --> B
    B --> C
```

The dependency is explicitly defined:

```python
silver >> current_state >> gold
```

This ensures that current-state views are created after Silver processing and Gold models run after current-state processing.

## 15.5 Important Execution Boundary

The Airflow DAG orchestrates the downstream Silver, current-state and Gold transformations.

Synthetic data generation and Bronze setup are separate execution steps.

This distinction is important when reproducing the project: the source data and Bronze tables must be available before triggering the downstream DAG.

---

# 16. Testing and Validation

Testing was performed across the generator, relational data and organisation-isolation logic.

## 16.1 Generator Tests

The test suite includes tests for:

- ID generation.
- Customer and reference generation.
- Product generation.
- Discount generation.
- Order generation.
- Order-item generation.
- Payment generation.
- Inventory generation.
- Shipment generation.
- Return generation.
- Review generation.

These tests validate the behaviour of the synthetic data generation functions and their input constraints.

## 16.2 Organisation-Isolation Tests

The Gold guard tests are implemented in:

```text
tests/test_gold_org_isolation.py
```

They verify that analytical aggregations include organisation-level grouping.

Run:

```bash
python -m unittest tests.test_gold_org_isolation -v
```

Expected result from the completed implementation:

```text
Ran 3 tests

OK
```

## 16.3 Full Test Suite

Run:

```bash
python -m unittest discover -s tests -v
```

## 16.4 Bronze Validation

The implemented Bronze layer was validated against the generated ORC data.

Recorded Bronze counts:

| Table | Rows |
|---|---:|
| categories | 168 |
| customers | 690 |
| discounts | 123 |
| inventory | 570 |
| order_items | 2,880 |
| orders | 1,464 |
| payments | 1,461 |
| products | 576 |
| returns | 213 |
| reviews | 762 |
| shipments | 966 |
| suppliers | 105 |

These counts represent the recorded project validation results.

## 16.5 Gold Validation

The Gold models were validated against their Silver source datasets.

Recorded validation included:

- Daily sales aggregation across organisation and processing-date groups.
- Product performance aggregation across organisation and processing-date groups.
- Payment summary reconciliation.
- Duplicate checks.
- Revenue reconciliation between Silver and Gold.

Recorded output sizes:

| Gold Model | Validated Rows |
|---|---:|
| Daily Sales Summary | 21 |
| Product Performance | 21 |
| Payment Summary | 84 |

The row counts reflect the grouping dimensions used in the analytical models.

## 16.6 Airflow Validation

The DAG was verified in the Airflow environment.

Validation included:

- DAG discovery.
- No DAG import errors.
- Successful manual execution.
- Successful scheduled execution.
- Successful Silver, current-state and Gold task execution.
- Correct task dependency ordering.

---

# 17. Reproducing the Project

This section explains how another developer can clone the repository and run the project in their own environment.

The instructions assume a Linux environment with Docker Engine and Docker Compose installed.

## 17.1 Prerequisites

Install the following:

- Git.
- Docker Engine.
- Docker Compose plugin.
- Python 3.13 or a compatible version.
- uv.

Check the installations:

```bash
git --version
docker --version
docker compose version
python3 --version
uv --version
```

Docker must be running before starting the infrastructure.

## 17.2 Clone the Repository

Replace `<repository-url>` with the actual GitHub repository URL.

```bash
git clone <repository-url>
```

Move into the project directory:

```bash
cd glynac_data_1
```

If the repository has a different name, use the directory created by Git.

## 17.3 Create the Python Environment

The project uses uv for dependency management.

Create and synchronise the environment:

```bash
uv sync --locked
```

This uses:

```text
pyproject.toml
uv.lock
```

The lock file helps reproduce the dependency versions used by the project.

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Verify:

```bash
python --version
```

## 17.4 Configure Environment Variables

Create a local environment file:

```bash
cp .env.example .env
```

Open `.env`:

```bash
nano .env
```

Configure the required values:

```env
MINIO_ROOT_USER=your_minio_username
MINIO_ROOT_PASSWORD=your_minio_password
BUCKET_NAME=glynac-data

CLICKHOUSE_USER=your_clickhouse_username
CLICKHOUSE_PASSWORD=your_clickhouse_password

AIRFLOW_ADMIN_USERNAME=your_airflow_username
AIRFLOW_ADMIN_PASSWORD=your_airflow_password
AIRFLOW_ADMIN_EMAIL=your_email@example.com
```

Use your own credentials.

Do not commit `.env` to GitHub.

The repository includes `.env.example` as a template.

## 17.5 Start the Docker Infrastructure

Build the Airflow image and start the Compose services:

```bash
docker compose up -d --build
```

Check the service status:

```bash
docker compose ps
```

The following services should become available:

- Silo.
- ClickHouse.
- Airflow PostgreSQL.
- Airflow webserver.
- Airflow scheduler.

## 17.6 Initialise Airflow

Run the initialisation service:

```bash
docker compose run --rm airflow-init
```

This performs the Airflow database migration and creates the initial administrative user if it does not already exist.

The Airflow database is stored in a persistent Docker volume.

## 17.7 Access the Infrastructure

| Service | URL |
|---|---|
| Airflow | http://localhost:8080 |
| Silo Console | http://localhost:9001 |
| ClickHouse HTTP | http://localhost:8124 |

Use the credentials configured in `.env`.

## 17.8 Create the Object Storage Bucket

The generator uploads files to the bucket specified by:

```env
BUCKET_NAME=glynac-data
```

Ensure that the bucket exists before running the generator.

If it does not exist, create it through the Silo console.

The generator's storage connection checks for the configured bucket, but does not create a missing bucket automatically.

## 17.9 Generate the Synthetic Data

Activate the host Python environment if it is not already active:

```bash
source .venv/bin/activate
```

Run:

```bash
python src/data_generator/generation_orchestrator.py
```

The generation workflow:

1. Loads the YAML configurations.
2. Processes the configured organisations.
3. Generates the configured business entities.
4. Processes the seven dates.
5. Exports the generated records to ORC.
6. Uploads the files to Silo.

Verify that the objects have appeared in the storage bucket.

## 17.10 Build the Bronze Layer

Run:

```bash
python src/bronze/table_builder.py
```

The builder reads the Bronze YAML configurations and creates the external tables and views in ClickHouse.

Verify the tables:

```sql
SHOW TABLES FROM bronze;
```

Check a Bronze dataset:

```sql
SELECT *
FROM bronze.customers
LIMIT 10;
```

## 17.11 Build the Silver Layer

Run:

```bash
python src/silver/table_builder.py
```

This processes the Silver YAML configurations, creates the target tables, applies configured transformations and deduplicates the source data.

Verify:

```sql
SHOW TABLES FROM silver;
```

Example:

```sql
SELECT *
FROM silver.customers
LIMIT 10;
```

## 17.12 Build Current-State Views

Run:

```bash
python src/silver/current_state_builder.py
```

This creates the current-state views for the configured Silver entities.

Example:

```sql
SELECT *
FROM silver.customers_current
LIMIT 10;
```

## 17.13 Build the Gold Layer

Run:

```bash
python src/gold/table_builder.py
```

The builder creates the configured Gold tables and loads their analytical results.

Verify:

```sql
SHOW TABLES FROM gold;
```

Example:

```sql
SELECT *
FROM gold.daily_sales;
```

## 17.14 Run Through Airflow

Open:

```text
http://localhost:8080
```

Log in using the Airflow credentials configured for the environment.

Locate:

```text
glynac_medallion_pipeline
```

Trigger the DAG manually.

The expected execution sequence is:

```text
run_silver
    |
    v
run_current_state
    |
    v
run_gold
```

Monitor the task states through the Airflow interface.

## 17.15 Run Automated Tests

Run the complete suite:

```bash
python -m unittest discover -s tests -v
```

Run the organisation-isolation guard tests separately:

```bash
python -m unittest tests.test_gold_org_isolation -v
```

---

# 18. Useful Queries and Verification

The following queries can be used to inspect the generated datasets and validate the medallion layers.

## 18.1 Check Bronze Counts

```sql
SELECT count()
FROM bronze.customers;
```

## 18.2 Check Records by Organisation

```sql
SELECT
    org_id,
    count() AS total_records
FROM silver.customers
GROUP BY org_id
ORDER BY org_id;
```

## 18.3 Check Historical Snapshots

```sql
SELECT
    org_id,
    customer_id,
    count() AS snapshot_count
FROM silver.customers
GROUP BY
    org_id,
    customer_id
ORDER BY snapshot_count DESC;
```

## 18.4 Check Current-State Duplicates

```sql
SELECT
    org_id,
    customer_id,
    count() AS record_count
FROM silver.customers_current
GROUP BY
    org_id,
    customer_id
HAVING record_count > 1;
```

The expected result is no duplicate organisation/customer combinations.

## 18.5 Verify the Collision Demonstration

```sql
SELECT
    org_id,
    customer_id,
    first_name,
    last_name
FROM silver.customers
WHERE customer_id = 'CUST_COLLISION_001'
ORDER BY org_id;
```

Both organisation-specific records should be present.

## 18.6 Verify Gold Organisation Grouping

```sql
SELECT
    org_id,
    processing_date,
    total_orders,
    total_revenue
FROM gold.daily_sales
ORDER BY
    org_id,
    processing_date;
```

The output should retain separate results for each organisation.

## 18.7 Verify Payment Summary

```sql
SELECT
    org_id,
    payment_method,
    sum(total_payments) AS total_payments,
    sum(successful_payments) AS successful_payments,
    sum(failed_payments) AS failed_payments
FROM gold.payment_summary
GROUP BY
    org_id,
    payment_method
ORDER BY org_id;
```

---

# 19. Engineering Decisions and Trade-offs

## 19.1 YAML-Driven Processing

Instead of creating separate hardcoded builders for every table, the project separates configuration from execution logic.

This reduces repeated code and makes the framework easier to extend.

A new entity can be introduced by defining the appropriate configuration and ensuring its source data and relationships are available.

## 19.2 Deterministic Data Generation

A fixed random seed supports repeatable generation.

This is useful when comparing pipeline outputs, reproducing bugs and validating changes.

## 19.3 ORC for Raw Data

ORC provides a structured, columnar format for the generated source datasets.

It also enables schema inspection through PyArrow.

## 19.4 External Bronze Tables

The Bronze layer reads ORC objects directly from Silo rather than immediately copying every source record into ordinary ClickHouse tables.

This keeps the raw object-storage layer separate from the downstream transformed tables.

## 19.5 Organisation-Aware Business Keys

Organisation identifiers are included in deduplication and analytical grouping logic.

This prevents collisions between independent organisations from causing unintended record loss or combined analytical results.

## 19.6 Historical Snapshots and Current State

Historical snapshots are preserved in Silver.

Current-state views provide a simplified latest-record representation.

This supports both historical inspection and current operational queries.

## 19.7 Full Refresh

Full refresh was selected for the Silver and Gold builders because the assignment dataset is relatively small and repeatable execution is important.

The strategy simplifies rebuilding the target tables from the source data.

For larger production workloads, incremental processing could reduce unnecessary recomputation.

## 19.8 MergeTree

MergeTree was selected because the Gold queries calculate final aggregated results before insertion.

There was no requirement to store intermediate aggregate states.

## 19.9 Separate Host and Airflow Dependencies

The host Python environment requires PyArrow and the MinIO SDK for data generation and storage.

The Airflow image only needs the libraries required to execute downstream transformations.

Keeping these environments separate avoids installing unnecessary packages into the Airflow image.

---

# 20. Limitations and Future Improvements

The project demonstrates the required pipeline architecture, but several areas could be extended in a larger production implementation.

Potential improvements include:

### Incremental Silver and Gold Processing

Replace full-refresh processing with incremental loads that identify and process only new or changed records.

### Atomic Table Replacement

Use staging tables and controlled swaps to reduce the period during which a full-refresh target could be empty or partially populated.

### Stronger Execution Metadata

Persist more detailed generation and transformation execution metadata to support recovery, monitoring and reconciliation.

### Expanded Data Quality Framework

Introduce configurable quality assertions that can be executed independently across different databases and datasets.

### Automated Dependency Discovery

Generate dependency documentation and visual lineage from the existing YAML configurations.

### Improved Operational Monitoring

Add pipeline freshness metrics, execution-duration tracking and failure alerts.

### Production Security

Use dedicated service accounts, managed secrets and stricter network permissions rather than local development credentials.

---

# Conclusion

Glynac DATA-1 demonstrates the development of a configuration-driven, multi-organisation data pipeline from synthetic data generation through analytical data consumption.

The implementation goes beyond basic medallion transformations.

It includes a reusable data generation framework, relationally connected datasets, ORC export, S3-compatible object storage, ClickHouse external ingestion, YAML-driven transformations, historical snapshot preservation, current-state modelling, organisation-isolation safeguards, analytical Gold models, automated schema configuration and Airflow orchestration.

The project demonstrates practical data platform engineering concepts, particularly the importance of repeatability, configuration management, data correctness and organisation-level isolation.

---
