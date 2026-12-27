"""
scripts/stream_live_iot_batch.py
Simulates a live micro-batch of IoT cold-chain sensor readings arriving in Bronze
so each Airflow DAG run visibly flows new telemetry & excursions through Silver -> Gold -> BI/Grafana.
"""
import os
import random
from datetime import datetime, timezone
import psycopg

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "dwh")
POSTGRES_USER = os.getenv("POSTGRES_USER", "pharma_admin")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "pharma_secret_pw")

CONN_STR = f"host={POSTGRES_HOST} port={POSTGRES_PORT} dbname={POSTGRES_DB} user={POSTGRES_USER} password={POSTGRES_PASSWORD}"

ZONES = [
    ("IOT-WH001-COLD-01", "WH001", "WH001-COLD-01", 2.0, 8.0, 65.0),
    ("IOT-WH002-COLD-01", "WH002", "WH002-COLD-01", 2.0, 8.0, 65.0),
    ("IOT-WH004-COLD-02", "WH004", "WH004-COLD-02", 2.0, 8.0, 65.0),
    ("IOT-WH005-COLD-01", "WH005", "WH005-COLD-01", 2.0, 8.0, 65.0),
]


def main():
    now_utc = datetime.now(timezone.utc)
    event_ts = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    ingest_ts = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    batch_tag = now_utc.strftime("%Y%m%d%H%M%S")

    rows = []
    for idx in range(12):
        dev_id, wh_id, zone_id, t_min, t_max, h_max = ZONES[idx % len(ZONES)]
        # Inject 2 temperature breaches and 1 humidity breach per micro-batch
        if idx in (0, 5):
            temp_c = round(random.uniform(9.2, 10.8), 2)
            t_breach = "Y"
        else:
            temp_c = round(random.uniform(3.2, 6.8), 2)
            t_breach = "N"

        if idx == 2:
            hum_pct = round(random.uniform(70.5, 76.0), 2)
            h_breach = "Y"
        else:
            hum_pct = round(random.uniform(42.0, 58.0), 2)
            h_breach = "N"

        thresh_breach = "Y" if (t_breach == "Y" or h_breach == "Y") else "N"
        severity = "Critical" if t_breach == "Y" else ("Warning" if h_breach == "Y" else "Normal")
        latency = random.randint(12, 38)

        rows.append((
            f"IOTR-LIVE-{batch_tag}-{idx+1:02d}",
            dev_id,
            "Temperature-humidity logger",
            "WarehouseZone",
            "",
            "",
            wh_id,
            zone_id,
            event_ts,
            ingest_ts,
            str(100000 + idx),
            str(temp_c),
            str(hum_pct),
            "40.6023",
            "-75.4714",
            "N",
            "0.045",
            "98.5",
            "-62",
            str(t_min),
            str(t_max),
            str(h_max),
            t_breach,
            h_breach,
            thresh_breach,
            severity,
            "Valid",
            str(latency),
            "N",
            "mqtt/pharma/warehouse/live_stream",
            "live_stream_microbatch",
        ))

    sql = """
        INSERT INTO bronze.iot_streaming_data (
            sensorreadingid, deviceid, devicetype, assettype, shipmentid, sscc18,
            warehouseid, storagezoneid, eventtimestamputc, ingestiontimestamputc,
            eventsequencenumber, temperaturec, relativehumiditypct, latitude, longitude,
            dooropenflag, shockg, batterylevelpct, signalstrengthdbm,
            storagemintempc, storagemaxtempc, maxhumiditypct,
            temperaturebreachflag, humiditybreachflag, thresholdbreachflag,
            alertseverity, readingquality, datalatencyseconds, latearrivalflag,
            sourcestream, _source_file
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
    """
    with psycopg.connect(CONN_STR) as conn:
        with conn.cursor() as cur:
            cur.executemany(sql, rows)
        conn.commit()

    print(f"SUCCESS: Streamed {len(rows)} live IoT readings at {event_ts} (2 temp breaches, 1 humidity breach).")


if __name__ == "__main__":
    main()
