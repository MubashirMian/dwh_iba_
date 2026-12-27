"""
scripts/refresh_cold_chain_telemetry.py
Emits Phase 3 Cold-Chain & Traceability metrics from PostgreSQL gold tables
to Prometheus Pushgateway for Grafana observability.
"""
import os
import psycopg
from prometheus_client import CollectorRegistry, Gauge, push_to_gateway

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "dwh")
POSTGRES_USER = os.getenv("POSTGRES_USER", "pharma_admin")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "pharma_secret_pw")
PUSHGATEWAY_URL = os.getenv("PUSHGATEWAY_URL", "pushgateway:9091")

CONN_STR = f"host={POSTGRES_HOST} port={POSTGRES_PORT} dbname={POSTGRES_DB} user={POSTGRES_USER} password={POSTGRES_PASSWORD}"


def main():
    with psycopg.connect(CONN_STR) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    COUNT(*) AS hourly_rows,
                    COALESCE(SUM(temp_breach_count), 0) AS temp_breaches,
                    COALESCE(SUM(humidity_breach_count), 0) AS hum_breaches,
                    COALESCE(SUM(excursion_count), 0) AS total_excursions,
                    COALESCE(AVG(avg_latency_seconds), 0) AS avg_latency_sec
                FROM gold.fact_iot_telemetry_hourly
            """)
            iot_row = cur.fetchone()

            cur.execute("""
                SELECT
                    COUNT(*) AS total_shipments,
                    COALESCE(AVG(otif_flag::DOUBLE PRECISION) * 100.0, 0) AS otif_pct,
                    COALESCE(SUM(freight_cost_usd), 0) AS total_freight_usd
                FROM gold.fact_shipment_line
            """)
            ship_row = cur.fetchone()

    registry = CollectorRegistry()
    Gauge("coldchain_hourly_telemetry_rows", "Total hourly telemetry exposure rows", registry=registry).set(float(iot_row[0]))
    Gauge("coldchain_temp_breaches_total", "Total temperature excursion readings", registry=registry).set(float(iot_row[1]))
    Gauge("coldchain_humidity_breaches_total", "Total humidity excursion readings", registry=registry).set(float(iot_row[2]))
    Gauge("coldchain_excursions_total", "Total thermal/humidity excursion readings", registry=registry).set(float(iot_row[3]))
    Gauge("coldchain_avg_latency_seconds", "Average IoT telemetry ingestion latency in seconds", registry=registry).set(float(iot_row[4]))
    Gauge("coldchain_otif_pct", "Carrier On-Time In-Full delivery percentage", registry=registry).set(float(ship_row[1]))
    Gauge("coldchain_freight_cost_usd", "Total carrier freight cost USD", registry=registry).set(float(ship_row[2]))

    try:
        push_to_gateway(PUSHGATEWAY_URL, job="cold_chain_telemetry", registry=registry)
        print(f"Pushed Phase 3 Cold-Chain metrics to {PUSHGATEWAY_URL}")
    except Exception as exc:
        print(f"Pushgateway warning (non-fatal): {exc}")

    print(
        f"Phase 3 Summary -> hourly_rows={iot_row[0]:,}, temp_breaches={iot_row[1]:,}, "
        f"hum_breaches={iot_row[2]:,}, otif_pct={ship_row[1]:.2f}%"
    )


if __name__ == "__main__":
    main()
