# Glynac DATA-1: Multi-Organisation Medallion Data Pipeline

A configuration-driven data engineering pipeline that generates synthetic multi-organisation data, stores it in ORC format in S3-compatible object storage, and transforms it through Bronze, Silver and Gold layers using ClickHouse.

The project demonstrates data ingestion, object storage, analytical data modelling, data quality validation, organisation-level data isolation, and workflow orchestration with Apache Airflow.

---

## 1. Project Overview

Glynac DATA-1 is a locally orchestrated medallion data pipeline designed to process synthetic data belonging to multiple organisations.

The pipeline uses a configuration-driven approach, with YAML files defining data generation rules, table schemas, transformations, and analytical models.

It processes data for three simulated organisations across seven processing dates, using twelve business entities.

The architecture separates raw data ingestion, data refinement, and analytical modelling into three distinct layers:

- **Bronze:** Stores and exposes raw ORC data from object storage.
- **Silver:** Normalises data, removes duplicates, applies data quality checks, and maintains historical snapshots and current-state views.
- **Gold:** Produces business-oriented analytical tables and aggregated metrics.

Apache Airflow orchestrates the Silver, current-state, and Gold processing workflow.

## 2. Project Objectives

The project was developed to demonstrate:

- Synthetic data generation for multiple organisations.
- ORC-based data storage in an S3-compatible object storage system.
- ClickHouse-based medallion architecture.
- Configuration-driven data transformations using YAML.
- Data normalisation and deduplication.
- Historical snapshot preservation and current-state modelling.
- Data quality and referential integrity validation.
- Organisation-level data isolation.
- Automated analytical aggregation.
- Workflow orchestration using Apache Airflow.
- Automated Bronze schema discovery and configuration generation.

## 3. Architecture

```text
                 SYNTHETIC DATA GENERATOR
                           |
                           v
                    ORC FILE EXPORT
                           |
                           v
                  SILO OBJECT STORAGE
                   (S3-Compatible)
                           |
                           v
                 BRONZE - CLICKHOUSE
                  Raw External Tables
                           |
                           v
                 SILVER - CLICKHOUSE
                 Normalisation
                 Deduplication
                 Data Quality Checks
                 Historical Snapshots
                           |
                           v
                    CURRENT STATE
                     VIEWS
                           |
                           v
                  GOLD - CLICKHOUSE
                 Analytical Aggregations
                 Business Metrics
                           |
                           v
                    DATA CONSUMPTION


              APACHE AIRFLOW ORCHESTRATION
                 Silver -> Current State
                         -> Gold
```

### Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data generation and pipeline logic |
| YAML | Configuration-driven processing |
| PyArrow | ORC file generation and schema inspection |
| Silo | S3-compatible object storage |
| ClickHouse | Bronze, Silver and Gold data layers |
| Apache Airflow | Workflow orchestration |
| PostgreSQL | Airflow metadata database |
| Docker Compose | Container orchestration |
| unittest | Automated organisation-isolation tests |

## 4. Synthetic Data Generation

The project generates synthetic retail and e-commerce data for three organisations:

| Organisation ID | Organisation |
|---|---|
| ORG_001 | UrbanMart |
| ORG_002 | TechHaven |
| ORG_003 | DailyNeeds |

Data is generated across seven processing dates:

`2026-11-10` to `2026-11-16`.

### Generated Entities

The generator produces twelve business entities:

1. Customers
2. Categories
3. Suppliers
4. Products
5. Discounts
6. Orders
7. Order Items
8. Payments
9. Inventory
10. Shipments
11. Returns
12. Reviews

Generation behaviour is controlled through YAML configuration files defining entity relationships, record counts, generation rules, and processing dates.

The generator also uses deterministic generation to support repeatable results.

### ORC Export and Object Storage

Generated records are converted into ORC files and uploaded to Silo through the integrated generation and storage workflow.

The object storage structure follows:

```text
source/
    {table}/
        {org_id}/
            {processing_date}/
                data.orc
```

Example:

```text
source/customers/ORG_001/2026-11-10/data.orc
```

This folder structure provides organisation and processing-date separation at the storage level.

## 5. Bronze Layer

The Bronze layer provides access to the raw ORC datasets stored in Silo.

ClickHouse uses its S3 integration and named collection configuration to access the object storage system.

Bronze tables expose the raw data without applying the business-level transformations performed in Silver.

Processing-date information is derived from the object storage path, allowing the pipeline to identify the processing date associated with each dataset.

The Bronze layer serves as the foundation for downstream transformations.

## 6. Silver Layer

The Silver layer transforms raw Bronze data into structured, validated datasets.

Its responsibilities include:

- Column selection and type definition through YAML configurations.
- Data normalisation.
- Deduplication using `row_number()` window functions.
- Business-key enforcement.
- Referential integrity validation.
- Null and uniqueness checks.
- Business-rule validation.
- Monetary consistency checks.

### Deduplication Strategy

Records are deduplicated using organisation-aware business keys.

The general business-key structure is:

```text
org_id + entity_id + processing_date
```

For example, the customer business key is:

```text
org_id + customer_id + processing_date
```

This ensures that records belonging to different organisations are not incorrectly treated as duplicates.

### Historical Snapshots

Silver retains processing-date snapshots.

This allows the pipeline to preserve historical versions of business entities across the seven processing dates.

### Current-State Views

The project also implements current-state views for the twelve Silver entities.

Each current-state view identifies the latest available record for an entity within its organisation.

The views use `row_number()` partitioned by the organisation and entity business key, ordered by processing date in descending order.

This provides two complementary ways of accessing data:

- Historical snapshots for examining records across processing dates.
- Current-state views for accessing the latest available version of each entity.

## 7. Gold Layer

The Gold layer contains analytical tables designed for business reporting and data consumption.

Three analytical models are implemented.

### Daily Sales Summary

Combines Silver orders and order items to produce daily sales metrics.

Metrics include:

- Total orders.
- Delivered orders.
- Cancelled orders.
- Processing orders.
- Total revenue.
- Average order value.
- Total items sold.

### Product Performance

Combines order items, products, and categories to measure product performance.

Metrics include:

- Units sold.
- Number of unique orders.
- Revenue.
- Weighted average selling price.

### Payment Summary

Aggregates payment information by organisation, processing date, and payment method.

Metrics include:

- Total payments.
- Successful payments.
- Failed payments.
- Pending payments.
- Total payment amount.
- Successful payment amount.
- Failed payment amount.
- Payment success rate.

### ClickHouse Table Engines

The Gold tables use `MergeTree`.

This was selected because the analytical models produce final aggregated rows that are inserted into the target tables using a full-refresh strategy.

Aggregate-state engines were unnecessary for the current implementation.

## 8. Multi-Organisation Data Isolation

Organisation-level data isolation is an important design requirement.

The pipeline ensures that records belonging to different organisations remain logically separated, even when their business identifiers collide.

### Collision Demonstration

A deliberate test was introduced using the same customer ID in two organisations:

| Organisation | Customer ID | Customer |
|---|---|---|
| ORG_001 | CUST_COLLISION_001 | Alex Johnson |
| ORG_002 | CUST_COLLISION_001 | Michael Brown |

Both records are valid and must survive Silver processing.

The composite business key includes `org_id`, ensuring that the two customers are treated as separate entities.

### Gold Aggregation Guard Tests

The project includes automated tests that inspect Gold configurations to ensure analytical aggregations include organisation-level grouping.

The tests cover:

- Gold aggregation grouping by `org_id`.
- Detection of aggregations that omit organisation grouping.
- Acceptance of qualified organisation identifiers such as `oi.org_id`.

Run the tests using:

```bash
python -m unittest tests.test_gold_org_isolation -v
```

## 9. Apache Airflow Orchestration

Apache Airflow manages the execution of the transformation workflow.

The project uses Airflow 2.10.5 with LocalExecutor.

The DAG is:

```text
glynac_medallion_pipeline
```

It schedules execution daily at 01:00.

### Workflow Dependencies

```text
        run_silver
             |
             v
      current_state
             |
             v
         run_gold
```

The dependency structure ensures that:

1. Silver transformations complete first.
2. Current-state views are built after Silver processing.
3. Gold analytical tables are built after current-state processing.

The workflow is defined in:

```text
dags/glynac_medallion_pipeline.py
```

The DAG is configured with `catchup=False`, preventing automatic backfilling of missed scheduled intervals.

**Note:** Synthetic data generation and Bronze setup are executed separately from this Airflow transformation DAG.

## 10. Bronze Schema Auto-Configuration

The project includes a standalone utility:

```text
scripts/schema_autoconfig.py
```

The utility inspects an ORC file and generates a draft Bronze YAML configuration based on its discovered schema.

It uses PyArrow to inspect the ORC metadata and maps discovered data types to corresponding ClickHouse data types.

Supported mappings include:

- Strings.
- Boolean values.
- Integer types.
- Floating-point types.
- Decimal values.
- Dates and timestamps.
- Arrays.
- Binary values.

Example:

```bash
python scripts/schema_autoconfig.py \
    --file path/to/data.orc \
    --table customers \
    --output config/bronze/customers_generated.yaml
```

The generated configuration provides a starting point for defining new Bronze tables without manually inspecting every ORC column.

The utility generates draft configurations; business keys and transformation rules still require manual definition.

## 11. Data Quality and Validation

Data quality is enforced through multiple validation checks.

The Silver validation SQL files cover:

| Validation | Purpose |
|---|---|
| Null checks | Identify missing required values |
| Uniqueness checks | Detect duplicate business records |
| Referential integrity | Validate relationships between entities |
| Business-rule checks | Validate business-specific constraints |

Additional validation includes:

- Monetary consistency.
- Order and order-item reconciliation.
- Payment status validation.
- Parent-child relationship checks.
- Organisation isolation.
- Gold aggregation grouping.

The project also includes automated tests for data generation and organisation-isolation logic.

## 12. Project Structure

```text
glynac_data_1/
│
├── airflow-config/
│
├── clickhouse/
│   ├── config.d/
│   └── users.d/
│
├── config/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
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
│   └── silver/
│
├── src/
│   ├── bronze/
│   ├── data_generator/
│   ├── gold/
│   ├── silver/
│   └── storage/
│
├── tests/
│
├── docker-compose.yml
├── Dockerfile.airflow
├── requirements-airflow.txt
├── pyproject.toml
├── uv.lock
├── .env.example
└── README.md
```

## 13. Setup and Execution

### Prerequisites

Ensure the following are installed:

- Docker Engine.
- Docker Compose.
- Python 3.11 or compatible project environment.
- Git.

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd glynac_data_1
```

### Step 2: Configure Environment Variables

Create a local environment file:

```bash
cp .env.example .env
```

Update `.env` with your own credentials.

The configuration includes:

```env
MINIO_ROOT_USER=
MINIO_ROOT_PASSWORD=
BUCKET_NAME=glynac-data

CLICKHOUSE_USER=
CLICKHOUSE_PASSWORD=

AIRFLOW_ADMIN_USERNAME=
AIRFLOW_ADMIN_PASSWORD=
AIRFLOW_ADMIN_EMAIL=
```

Never commit your actual `.env` file.

### Step 3: Start the Infrastructure

Build and start the services:

```bash
docker compose up -d --build
```

Initialize Airflow:

```bash
docker compose run --rm airflow-init
```

Check service status:

```bash
docker compose ps
```

### Step 4: Access the Services

| Service | Local URL |
|---|---|
| Airflow | http://localhost:8080 |
| Silo Console | http://localhost:9001 |
| ClickHouse HTTP | http://localhost:8124 |

Use the credentials configured in your `.env` file.

### Step 5: Generate Synthetic Data

Run:

```bash
python src/data_generator/generation_orchestrator.py
```

This generates the configured datasets, exports them to ORC, and uploads the files to Silo.

### Step 6: Build Bronze Tables

Run:

```bash
python src/bronze/table_builder.py
```

This creates the Bronze tables and exposes the raw ORC datasets through ClickHouse.

### Step 7: Run Silver Transformations

Run:

```bash
python src/silver/table_builder.py
```

### Step 8: Build Current-State Views

Run:

```bash
python src/silver/current_state_builder.py
```

### Step 9: Build Gold Tables

Run:

```bash
python src/gold/table_builder.py
```

### Step 10: Execute Automated Tests

Run:

```bash
python -m unittest discover -s tests -v
```

To run the organisation-isolation tests specifically:

```bash
python -m unittest tests.test_gold_org_isolation -v
```

### Step 11: Run Through Airflow

Open the Airflow interface:

```text
http://localhost:8080
```

Locate:

```text
glynac_medallion_pipeline
```

Trigger the DAG to execute the Silver, current-state, and Gold workflow.

---

## 14. Key Engineering Decisions

### Configuration-Driven Architecture

YAML configurations separate pipeline behaviour from implementation logic.

This makes it easier to introduce new entities and analytical models without hardcoding every table definition into the processing code.

### ORC and Object Storage

ORC provides a columnar storage format suitable for analytical workloads.

Silo provides S3-compatible object storage, allowing ClickHouse to query the stored files through its S3 integration.

### Organisation-Aware Business Keys

Including `org_id` in business keys prevents records from different organisations from being incorrectly merged or deduplicated.

### Historical Snapshots and Current State

Maintaining historical snapshots alongside current-state views supports both historical analysis and simplified access to the latest available records.

### Full-Refresh Strategy

The Silver and Gold builders use full-refresh processing for their configured targets.

This keeps the implementation straightforward and repeatable for the assignment's dataset.

### MergeTree for Gold

MergeTree was selected because Gold models store final aggregated results rather than intermediate aggregate states.

### Airflow Orchestration

Airflow provides explicit task dependencies, scheduling, execution visibility, and workflow monitoring.

---

## 15. Conclusion

Glynac DATA-1 demonstrates the implementation of a multi-organisation medallion data pipeline using Python, ORC, S3-compatible object storage, ClickHouse, YAML, Docker Compose, and Apache Airflow.

Beyond moving data between layers, the project focuses on data correctness, organisation isolation, repeatability, analytical modelling, and maintainable pipeline configuration.

It provides a practical demonstration of building and orchestrating a data platform from synthetic data generation through analytical data consumption.
