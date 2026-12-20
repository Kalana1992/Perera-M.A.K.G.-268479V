from pathlib import Path
import json
from datetime import datetime, timezone

import duckdb


# =========================================================
# PROJECT PATHS
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "database" / "ecommerce.duckdb"
SQL_DIR = PROJECT_ROOT / "sql" / "views"
REPORT_DIR = PROJECT_ROOT / "reports" / "generated"

REPORT_PATH = REPORT_DIR / "sql_view_creation_report.json"


# =========================================================
# VERIFIED VIEW DEPENDENCY ORDER
# =========================================================

VIEW_EXECUTION_ORDER = [
    "vw_delivery_performance",
    "vw_geolocation_by_zip",
    "vw_installment_performance",
    "vw_order_sales",
    "vw_payment_method_performance",
    "vw_payment_performance",
    "vw_product_sales",
    "vw_review_performance",
    "vw_seller_geographic_performance",
    "vw_category_performance",
    "vw_customer_performance",
    "vw_delivery_satisfaction",
    "vw_executive_kpis",
    "vw_geographic_performance",
    "vw_geolocation_by_zip_quality",
    "vw_monthly_sales_performance",
    "vw_order_sales_reconciled",
    "vw_seller_performance",
    "vw_customer_geography",
    "vw_seller_geography",
    "vw_delivery_geographic_performance",
]


# =========================================================
# CREATE AND VERIFY SQL VIEWS
# =========================================================

def create_sql_views():

    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    if not SQL_DIR.exists():
        raise FileNotFoundError(f"SQL directory not found: {SQL_DIR}")

    sql_files = {
        path.stem: path
        for path in SQL_DIR.glob("*.sql")
    }

    expected_views = set(VIEW_EXECUTION_ORDER)
    available_views = set(sql_files)

    missing_files = expected_views - available_views
    unexpected_files = available_views - expected_views

    if missing_files or unexpected_files:
        raise ValueError(
            f"SQL inventory mismatch. "
            f"Missing: {sorted(missing_files)}; "
            f"Unexpected: {sorted(unexpected_files)}"
        )

    connection = duckdb.connect(str(DB_PATH))
    results = []

    try:
        connection.execute("BEGIN TRANSACTION")

        for view_name in VIEW_EXECUTION_ORDER:

            sql_path = sql_files[view_name]
            sql_statement = sql_path.read_text(encoding="utf-8").strip()

            print(f"Creating view: {view_name}")

            if not sql_statement:
                raise ValueError(f"Empty SQL file: {sql_path}")

            connection.execute(sql_statement)

            results.append({
                "view_name": view_name,
                "source_file": sql_path.name,
                "status": "CREATED"
            })

        # Verify that all expected views exist.
        database_views = {
            row[0]
            for row in connection.execute(
                """
                SELECT table_name
                FROM information_schema.views
                WHERE table_schema = 'main'
                """
            ).fetchall()
        }

        missing_database_views = expected_views - database_views

        if missing_database_views:
            raise RuntimeError(
                f"Views missing from database: "
                f"{sorted(missing_database_views)}"
            )

        # Verify that every view can be queried.
        for result in results:

            view_name = result["view_name"]

            connection.execute(
                f'SELECT * FROM "{view_name}" LIMIT 1'
            ).fetchall()

            result["status"] = "PASS"

            print(f"[PASS] {view_name}")

        connection.execute("COMMIT")

    except Exception:
        connection.execute("ROLLBACK")
        raise

    finally:
        connection.close()

    return results


# =========================================================
# MAIN
# =========================================================

def main():

    print("=" * 65)
    print("ECOMMERCE CAPSTONE - SQL VIEW CREATION")
    print("=" * 65)

    start_time = datetime.now(timezone.utc)

    results = create_sql_views()

    end_time = datetime.now(timezone.utc)

    report = {
        "project": (
            "E-Commerce Business Intelligence and "
            "Decision Support System"
        ),
        "database": str(DB_PATH),
        "execution_timestamp": start_time.isoformat(),
        "total_sql_files": len(results),
        "total_views_created_and_verified": len(results),
        "execution_order": VIEW_EXECUTION_ORDER,
        "views": results,
        "overall_status": "PASS"
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    duration = (end_time - start_time).total_seconds()

    print("\n" + "=" * 65)
    print("SQL VIEW CREATION SUMMARY")
    print("=" * 65)
    print(f"Views verified : {len(results)}")
    print(f"Execution time : {duration:.2f} seconds")
    print(f"Report         : {REPORT_PATH}")
    print("Overall status : PASS")


if __name__ == "__main__":
    main()
