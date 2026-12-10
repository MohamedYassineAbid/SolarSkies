# SolarSkies: data catalog

Generated 2026-12-10 22:03 UTC by `python -m solarskies.governance`.

| Table | Version | Rows | Files | Partitions | Columns | Constraints | Last operation |
|---|---|---|---|---|---|---|---|
| `bronze/pv_hourly` | 7 | 5,832 | 8 | _batch_id | 30 | - | WRITE |
| `bronze/pv_live` | 0 | 1 | 1 | _ingest_date | 12 | - | WRITE |
| `demo/check_constraint` | 1 | 743 | 1 | - | 34 | `pv_total_w >= 0` | ADD CONSTRAINT |
| `demo/gdpr_vacuum` | 3 | 719 | 1 | - | 34 | - | VACUUM END |
| `demo/merge_correction` | 1 | 694 | 1 | - | 34 | - | MERGE |
| `demo/optimize_zorder` | 30 | 2,185 | 3 | month | 34 | - | OPTIMIZE |
| `demo/schema_evolution` | 1 | 1,464 | 2 | - | 30 | - | WRITE |
| `demo/time_travel` | 3 | 744 | 1 | _batch_id | 29 | - | RESTORE |
| `gold/daily_yield` | 7 | 243 | 8 | month | 16 | - | WRITE |
| `gold/performance_ratio` | 7 | 8 | 8 | month | 10 | - | WRITE |
| `gold/weather_vs_pv` | 7 | 80 | 8 | month | 10 | - | WRITE |
| `governance/lineage` | 12 | 13 | 13 | - | 10 | - | WRITE |
| `governance/quality` | 0 | 56 | 1 | - | 8 | - | WRITE |
| `silver/pv_hourly` | 0 | 5,731 | 8 | month | 34 | - | WRITE |
| `silver/quarantine` | 0 | 101 | 8 | month | 36 | - | WRITE |

## Schemas

<details><summary><code>bronze/pv_hourly</code></summary>

- `Timestamp`: arro3.core.DataType<Timestamp(µs)>

- `PV1_Current_A`: arro3.core.DataType<Float64>

- `PV2_Current_A`: arro3.core.DataType<Float64>

- `PV1_Voltage_V`: arro3.core.DataType<Float64>

- `PV2_Voltage_V`: arro3.core.DataType<Float64>

- `PV1_Power_W`: arro3.core.DataType<Float64>

- `PV2_Power_W`: arro3.core.DataType<Float64>

- `PV_Total_Power_W`: arro3.core.DataType<Float64>

- `Solar_Radiation_Wm2`: arro3.core.DataType<Float64>

- `Outdoor_Temp_C`: arro3.core.DataType<Float64>

- `Dew_Point_C`: arro3.core.DataType<Float64>

- `Wind_Speed_ms`: arro3.core.DataType<Float64>

- `Wind_Dir_deg`: arro3.core.DataType<Float64>

- `Pressure_hPa`: arro3.core.DataType<Float64>

- `Humidity_pct`: arro3.core.DataType<Float64>

- `UV_Index`: arro3.core.DataType<Float64>

- `Wind_Gust_ms`: arro3.core.DataType<Float64>

- `Rain_mm`: arro3.core.DataType<Float64>

- `AQI_US`: arro3.core.DataType<Float64>

- `PM25_ugm3`: arro3.core.DataType<Float64>

- `PM10_ugm3`: arro3.core.DataType<Float64>

- `PM1_ugm3`: arro3.core.DataType<Float64>

- `Indoor_Temp_C`: arro3.core.DataType<Float64>

- `Indoor_Humidity_pct`: arro3.core.DataType<Float64>

- `Indoor_Pressure_Pa`: arro3.core.DataType<Float64>

- `_source_file`: arro3.core.DataType<Utf8>

- `_ingested_at`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `_schema_version`: arro3.core.DataType<Int8>

- `_batch_id`: arro3.core.DataType<Utf8>

- `PV_imputed`: arro3.core.DataType<Int8>


</details>

<details><summary><code>bronze/pv_live</code></summary>

- `ps_key`: arro3.core.DataType<Utf8>

- `ps_id`: arro3.core.DataType<Int64>

- `device_time`: arro3.core.DataType<Timestamp(µs)>

- `dev_fault_status`: arro3.core.DataType<Int64>

- `polled_at`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `points_json`: arro3.core.DataType<Utf8>

- `_batch_id`: arro3.core.DataType<Utf8>

- `_source_file`: arro3.core.DataType<Utf8>

- `_ingested_at`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `_kafka_partition`: arro3.core.DataType<Int32>

- `_kafka_offset`: arro3.core.DataType<Int64>

- `_ingest_date`: arro3.core.DataType<Utf8>


</details>

<details><summary><code>demo/check_constraint</code></summary>

- `site_id`: arro3.core.DataType<Utf8>

- `ts_utc`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `ts_local`: arro3.core.DataType<Timestamp(µs)>

- `month`: arro3.core.DataType<Utf8>

- `pv_fill`: arro3.core.DataType<Utf8>

- `pv_imputed`: arro3.core.DataType<Boolean>

- `pv1_current_a`: arro3.core.DataType<Float64>

- `pv2_current_a`: arro3.core.DataType<Float64>

- `pv1_power_w`: arro3.core.DataType<Float64>

- `pv2_power_w`: arro3.core.DataType<Float64>

- `pv_total_w`: arro3.core.DataType<Float64>

- `pv1_voltage_v`: arro3.core.DataType<Float64>

- `pv2_voltage_v`: arro3.core.DataType<Float64>

- `solar_radiation_wm2`: arro3.core.DataType<Float64>

- `outdoor_temp_c`: arro3.core.DataType<Float64>

- `dew_point_c`: arro3.core.DataType<Float64>

- `wind_speed_ms`: arro3.core.DataType<Float64>

- `wind_gust_ms`: arro3.core.DataType<Float64>

- `wind_dir_deg`: arro3.core.DataType<Float64>

- `pressure_hpa`: arro3.core.DataType<Float64>

- `humidity_pct`: arro3.core.DataType<Float64>

- `uv_index`: arro3.core.DataType<Float64>

- `rain_mm_event_total`: arro3.core.DataType<Float64>

- `rain_mm_hour`: arro3.core.DataType<Float64>

- `aqi_us`: arro3.core.DataType<Float64>

- `pm1_ugm3`: arro3.core.DataType<Float64>

- `pm25_ugm3`: arro3.core.DataType<Float64>

- `pm10_ugm3`: arro3.core.DataType<Float64>

- `aq_extreme`: arro3.core.DataType<Boolean>

- `indoor_temp_c`: arro3.core.DataType<Float64>

- `indoor_humidity_pct`: arro3.core.DataType<Float64>

- `indoor_pressure_hpa`: arro3.core.DataType<Float64>

- `_batch_id`: arro3.core.DataType<Utf8>

- `_bronze_ingested_at`: arro3.core.DataType<Timestamp(µs, "UTC")>


</details>

<details><summary><code>demo/gdpr_vacuum</code></summary>

- `site_id`: arro3.core.DataType<Utf8>

- `ts_utc`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `ts_local`: arro3.core.DataType<Timestamp(µs)>

- `month`: arro3.core.DataType<Utf8>

- `pv_fill`: arro3.core.DataType<Utf8>

- `pv_imputed`: arro3.core.DataType<Boolean>

- `pv1_current_a`: arro3.core.DataType<Float64>

- `pv2_current_a`: arro3.core.DataType<Float64>

- `pv1_power_w`: arro3.core.DataType<Float64>

- `pv2_power_w`: arro3.core.DataType<Float64>

- `pv_total_w`: arro3.core.DataType<Float64>

- `pv1_voltage_v`: arro3.core.DataType<Float64>

- `pv2_voltage_v`: arro3.core.DataType<Float64>

- `solar_radiation_wm2`: arro3.core.DataType<Float64>

- `outdoor_temp_c`: arro3.core.DataType<Float64>

- `dew_point_c`: arro3.core.DataType<Float64>

- `wind_speed_ms`: arro3.core.DataType<Float64>

- `wind_gust_ms`: arro3.core.DataType<Float64>

- `wind_dir_deg`: arro3.core.DataType<Float64>

- `pressure_hpa`: arro3.core.DataType<Float64>

- `humidity_pct`: arro3.core.DataType<Float64>

- `uv_index`: arro3.core.DataType<Float64>

- `rain_mm_event_total`: arro3.core.DataType<Float64>

- `rain_mm_hour`: arro3.core.DataType<Float64>

- `aqi_us`: arro3.core.DataType<Float64>

- `pm1_ugm3`: arro3.core.DataType<Float64>

- `pm25_ugm3`: arro3.core.DataType<Float64>

- `pm10_ugm3`: arro3.core.DataType<Float64>

- `aq_extreme`: arro3.core.DataType<Boolean>

- `indoor_temp_c`: arro3.core.DataType<Float64>

- `indoor_humidity_pct`: arro3.core.DataType<Float64>

- `indoor_pressure_hpa`: arro3.core.DataType<Float64>

- `_batch_id`: arro3.core.DataType<Utf8>

- `_bronze_ingested_at`: arro3.core.DataType<Timestamp(µs, "UTC")>


</details>

<details><summary><code>demo/merge_correction</code></summary>

- `site_id`: arro3.core.DataType<Utf8>

- `ts_utc`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `ts_local`: arro3.core.DataType<Timestamp(µs)>

- `month`: arro3.core.DataType<Utf8>

- `pv_fill`: arro3.core.DataType<Utf8>

- `pv_imputed`: arro3.core.DataType<Boolean>

- `pv1_current_a`: arro3.core.DataType<Float64>

- `pv2_current_a`: arro3.core.DataType<Float64>

- `pv1_power_w`: arro3.core.DataType<Float64>

- `pv2_power_w`: arro3.core.DataType<Float64>

- `pv_total_w`: arro3.core.DataType<Float64>

- `pv1_voltage_v`: arro3.core.DataType<Float64>

- `pv2_voltage_v`: arro3.core.DataType<Float64>

- `solar_radiation_wm2`: arro3.core.DataType<Float64>

- `outdoor_temp_c`: arro3.core.DataType<Float64>

- `dew_point_c`: arro3.core.DataType<Float64>

- `wind_speed_ms`: arro3.core.DataType<Float64>

- `wind_gust_ms`: arro3.core.DataType<Float64>

- `wind_dir_deg`: arro3.core.DataType<Float64>

- `pressure_hpa`: arro3.core.DataType<Float64>

- `humidity_pct`: arro3.core.DataType<Float64>

- `uv_index`: arro3.core.DataType<Float64>

- `rain_mm_event_total`: arro3.core.DataType<Float64>

- `rain_mm_hour`: arro3.core.DataType<Float64>

- `aqi_us`: arro3.core.DataType<Float64>

- `pm1_ugm3`: arro3.core.DataType<Float64>

- `pm25_ugm3`: arro3.core.DataType<Float64>

- `pm10_ugm3`: arro3.core.DataType<Float64>

- `aq_extreme`: arro3.core.DataType<Boolean>

- `indoor_temp_c`: arro3.core.DataType<Float64>

- `indoor_humidity_pct`: arro3.core.DataType<Float64>

- `indoor_pressure_hpa`: arro3.core.DataType<Float64>

- `_batch_id`: arro3.core.DataType<Utf8>

- `_bronze_ingested_at`: arro3.core.DataType<Timestamp(µs, "UTC")>


</details>

<details><summary><code>demo/optimize_zorder</code></summary>

- `site_id`: arro3.core.DataType<Utf8>

- `ts_utc`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `ts_local`: arro3.core.DataType<Timestamp(µs)>

- `month`: arro3.core.DataType<Utf8>

- `pv_fill`: arro3.core.DataType<Utf8>

- `pv_imputed`: arro3.core.DataType<Boolean>

- `pv1_current_a`: arro3.core.DataType<Float64>

- `pv2_current_a`: arro3.core.DataType<Float64>

- `pv1_power_w`: arro3.core.DataType<Float64>

- `pv2_power_w`: arro3.core.DataType<Float64>

- `pv_total_w`: arro3.core.DataType<Float64>

- `pv1_voltage_v`: arro3.core.DataType<Float64>

- `pv2_voltage_v`: arro3.core.DataType<Float64>

- `solar_radiation_wm2`: arro3.core.DataType<Float64>

- `outdoor_temp_c`: arro3.core.DataType<Float64>

- `dew_point_c`: arro3.core.DataType<Float64>

- `wind_speed_ms`: arro3.core.DataType<Float64>

- `wind_gust_ms`: arro3.core.DataType<Float64>

- `wind_dir_deg`: arro3.core.DataType<Float64>

- `pressure_hpa`: arro3.core.DataType<Float64>

- `humidity_pct`: arro3.core.DataType<Float64>

- `uv_index`: arro3.core.DataType<Float64>

- `rain_mm_event_total`: arro3.core.DataType<Float64>

- `rain_mm_hour`: arro3.core.DataType<Float64>

- `aqi_us`: arro3.core.DataType<Float64>

- `pm1_ugm3`: arro3.core.DataType<Float64>

- `pm25_ugm3`: arro3.core.DataType<Float64>

- `pm10_ugm3`: arro3.core.DataType<Float64>

- `aq_extreme`: arro3.core.DataType<Boolean>

- `indoor_temp_c`: arro3.core.DataType<Float64>

- `indoor_humidity_pct`: arro3.core.DataType<Float64>

- `indoor_pressure_hpa`: arro3.core.DataType<Float64>

- `_batch_id`: arro3.core.DataType<Utf8>

- `_bronze_ingested_at`: arro3.core.DataType<Timestamp(µs, "UTC")>


</details>

<details><summary><code>demo/schema_evolution</code></summary>

- `Timestamp`: arro3.core.DataType<Timestamp(µs)>

- `PV1_Current_A`: arro3.core.DataType<Float64>

- `PV2_Current_A`: arro3.core.DataType<Float64>

- `PV1_Voltage_V`: arro3.core.DataType<Float64>

- `PV2_Voltage_V`: arro3.core.DataType<Float64>

- `PV1_Power_W`: arro3.core.DataType<Float64>

- `PV2_Power_W`: arro3.core.DataType<Float64>

- `PV_Total_Power_W`: arro3.core.DataType<Float64>

- `Solar_Radiation_Wm2`: arro3.core.DataType<Float64>

- `Outdoor_Temp_C`: arro3.core.DataType<Float64>

- `Dew_Point_C`: arro3.core.DataType<Float64>

- `Wind_Speed_ms`: arro3.core.DataType<Float64>

- `Wind_Dir_deg`: arro3.core.DataType<Float64>

- `Pressure_hPa`: arro3.core.DataType<Float64>

- `Humidity_pct`: arro3.core.DataType<Float64>

- `UV_Index`: arro3.core.DataType<Float64>

- `Wind_Gust_ms`: arro3.core.DataType<Float64>

- `Rain_mm`: arro3.core.DataType<Float64>

- `AQI_US`: arro3.core.DataType<Float64>

- `PM25_ugm3`: arro3.core.DataType<Float64>

- `PM10_ugm3`: arro3.core.DataType<Float64>

- `PM1_ugm3`: arro3.core.DataType<Float64>

- `Indoor_Temp_C`: arro3.core.DataType<Float64>

- `Indoor_Humidity_pct`: arro3.core.DataType<Float64>

- `Indoor_Pressure_Pa`: arro3.core.DataType<Float64>

- `_batch_id`: arro3.core.DataType<Utf8>

- `_source_file`: arro3.core.DataType<Utf8>

- `_ingested_at`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `_schema_version`: arro3.core.DataType<Int8>

- `PV_imputed`: arro3.core.DataType<Int8>


</details>

<details><summary><code>demo/time_travel</code></summary>

- `Timestamp`: arro3.core.DataType<Timestamp(µs)>

- `PV1_Current_A`: arro3.core.DataType<Float64>

- `PV2_Current_A`: arro3.core.DataType<Float64>

- `PV1_Voltage_V`: arro3.core.DataType<Float64>

- `PV2_Voltage_V`: arro3.core.DataType<Float64>

- `PV1_Power_W`: arro3.core.DataType<Float64>

- `PV2_Power_W`: arro3.core.DataType<Float64>

- `PV_Total_Power_W`: arro3.core.DataType<Float64>

- `Solar_Radiation_Wm2`: arro3.core.DataType<Float64>

- `Outdoor_Temp_C`: arro3.core.DataType<Float64>

- `Dew_Point_C`: arro3.core.DataType<Float64>

- `Wind_Speed_ms`: arro3.core.DataType<Float64>

- `Wind_Dir_deg`: arro3.core.DataType<Float64>

- `Pressure_hPa`: arro3.core.DataType<Float64>

- `Humidity_pct`: arro3.core.DataType<Float64>

- `UV_Index`: arro3.core.DataType<Float64>

- `Wind_Gust_ms`: arro3.core.DataType<Float64>

- `Rain_mm`: arro3.core.DataType<Float64>

- `AQI_US`: arro3.core.DataType<Float64>

- `PM25_ugm3`: arro3.core.DataType<Float64>

- `PM10_ugm3`: arro3.core.DataType<Float64>

- `PM1_ugm3`: arro3.core.DataType<Float64>

- `Indoor_Temp_C`: arro3.core.DataType<Float64>

- `Indoor_Humidity_pct`: arro3.core.DataType<Float64>

- `Indoor_Pressure_Pa`: arro3.core.DataType<Float64>

- `_batch_id`: arro3.core.DataType<Utf8>

- `_source_file`: arro3.core.DataType<Utf8>

- `_ingested_at`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `_schema_version`: arro3.core.DataType<Int8>


</details>

<details><summary><code>gold/daily_yield</code></summary>

- `site_id`: arro3.core.DataType<Utf8>

- `month`: arro3.core.DataType<Utf8>

- `day`: arro3.core.DataType<Date32>

- `energy_kwh`: arro3.core.DataType<Float64>

- `specific_yield_kwh_kwp`: arro3.core.DataType<Float64>

- `peak_w`: arro3.core.DataType<Float64>

- `insolation_kwh_m2`: arro3.core.DataType<Float64>

- `daylight_hours`: arro3.core.DataType<Int64>

- `hours_in_silver`: arro3.core.DataType<Int64>

- `daylight_temp_c`: arro3.core.DataType<Float64>

- `rain_mm`: arro3.core.DataType<Float64>

- `pm10_avg`: arro3.core.DataType<Float64>

- `aq_extreme_day`: arro3.core.DataType<Boolean>

- `quarantined_hours`: arro3.core.DataType<Int64>

- `missing_daylight_hours`: arro3.core.DataType<Int64>

- `inverter_outage`: arro3.core.DataType<Boolean>


</details>

<details><summary><code>gold/performance_ratio</code></summary>

- `site_id`: arro3.core.DataType<Utf8>

- `month`: arro3.core.DataType<Utf8>

- `days`: arro3.core.DataType<Int64>

- `energy_kwh`: arro3.core.DataType<Float64>

- `insolation_kwh_m2`: arro3.core.DataType<Float64>

- `pr_ghi`: arro3.core.DataType<Float64>

- `availability`: arro3.core.DataType<Float64>

- `imputed_hours`: arro3.core.DataType<Int64>

- `filled_hours`: arro3.core.DataType<Int64>

- `quarantined_hours`: arro3.core.DataType<Int64>


</details>

<details><summary><code>gold/weather_vs_pv</code></summary>

- `site_id`: arro3.core.DataType<Utf8>

- `month`: arro3.core.DataType<Utf8>

- `radiation_band_wm2`: arro3.core.DataType<Int32>

- `temp_band_c`: arro3.core.DataType<Utf8>

- `hours`: arro3.core.DataType<Int64>

- `avg_pv_w`: arro3.core.DataType<Float64>

- `avg_radiation_wm2`: arro3.core.DataType<Float64>

- `w_per_wm2`: arro3.core.DataType<Float64>

- `avg_pm25`: arro3.core.DataType<Float64>

- `avg_humidity_pct`: arro3.core.DataType<Float64>


</details>

<details><summary><code>governance/lineage</code></summary>

- `run_id`: arro3.core.DataType<Utf8>

- `logged_at`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `step`: arro3.core.DataType<Utf8>

- `source_table`: arro3.core.DataType<Utf8>

- `source_version`: arro3.core.DataType<Int64>

- `target_table`: arro3.core.DataType<Utf8>

- `target_version`: arro3.core.DataType<Int64>

- `batches`: arro3.core.DataType<List(Utf8, field: 'element')>

- `rows`: arro3.core.DataType<Int64>

- `details`: arro3.core.DataType<Utf8>


</details>

<details><summary><code>governance/quality</code></summary>

- `run_id`: arro3.core.DataType<Utf8>

- `logged_at`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `batch_id`: arro3.core.DataType<Utf8>

- `rule`: arro3.core.DataType<Utf8>

- `rows_checked`: arro3.core.DataType<Int64>

- `rows_failed`: arro3.core.DataType<Int64>

- `fail_pct`: arro3.core.DataType<Float64>

- `description`: arro3.core.DataType<Utf8>


</details>

<details><summary><code>silver/pv_hourly</code></summary>

- `site_id`: arro3.core.DataType<Utf8>

- `ts_utc`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `ts_local`: arro3.core.DataType<Timestamp(µs)>

- `month`: arro3.core.DataType<Utf8>

- `pv_fill`: arro3.core.DataType<Utf8>

- `pv_imputed`: arro3.core.DataType<Boolean>

- `pv1_current_a`: arro3.core.DataType<Float64>

- `pv2_current_a`: arro3.core.DataType<Float64>

- `pv1_power_w`: arro3.core.DataType<Float64>

- `pv2_power_w`: arro3.core.DataType<Float64>

- `pv_total_w`: arro3.core.DataType<Float64>

- `pv1_voltage_v`: arro3.core.DataType<Float64>

- `pv2_voltage_v`: arro3.core.DataType<Float64>

- `solar_radiation_wm2`: arro3.core.DataType<Float64>

- `outdoor_temp_c`: arro3.core.DataType<Float64>

- `dew_point_c`: arro3.core.DataType<Float64>

- `wind_speed_ms`: arro3.core.DataType<Float64>

- `wind_gust_ms`: arro3.core.DataType<Float64>

- `wind_dir_deg`: arro3.core.DataType<Float64>

- `pressure_hpa`: arro3.core.DataType<Float64>

- `humidity_pct`: arro3.core.DataType<Float64>

- `uv_index`: arro3.core.DataType<Float64>

- `rain_mm_event_total`: arro3.core.DataType<Float64>

- `rain_mm_hour`: arro3.core.DataType<Float64>

- `aqi_us`: arro3.core.DataType<Float64>

- `pm1_ugm3`: arro3.core.DataType<Float64>

- `pm25_ugm3`: arro3.core.DataType<Float64>

- `pm10_ugm3`: arro3.core.DataType<Float64>

- `aq_extreme`: arro3.core.DataType<Boolean>

- `indoor_temp_c`: arro3.core.DataType<Float64>

- `indoor_humidity_pct`: arro3.core.DataType<Float64>

- `indoor_pressure_hpa`: arro3.core.DataType<Float64>

- `_batch_id`: arro3.core.DataType<Utf8>

- `_bronze_ingested_at`: arro3.core.DataType<Timestamp(µs, "UTC")>


</details>

<details><summary><code>silver/quarantine</code></summary>

- `site_id`: arro3.core.DataType<Utf8>

- `ts_utc`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `ts_local`: arro3.core.DataType<Timestamp(µs)>

- `month`: arro3.core.DataType<Utf8>

- `pv_fill`: arro3.core.DataType<Utf8>

- `pv_imputed`: arro3.core.DataType<Boolean>

- `pv1_current_a`: arro3.core.DataType<Float64>

- `pv2_current_a`: arro3.core.DataType<Float64>

- `pv1_power_w`: arro3.core.DataType<Float64>

- `pv2_power_w`: arro3.core.DataType<Float64>

- `pv_total_w`: arro3.core.DataType<Float64>

- `pv1_voltage_v`: arro3.core.DataType<Float64>

- `pv2_voltage_v`: arro3.core.DataType<Float64>

- `solar_radiation_wm2`: arro3.core.DataType<Float64>

- `outdoor_temp_c`: arro3.core.DataType<Float64>

- `dew_point_c`: arro3.core.DataType<Float64>

- `wind_speed_ms`: arro3.core.DataType<Float64>

- `wind_gust_ms`: arro3.core.DataType<Float64>

- `wind_dir_deg`: arro3.core.DataType<Float64>

- `pressure_hpa`: arro3.core.DataType<Float64>

- `humidity_pct`: arro3.core.DataType<Float64>

- `uv_index`: arro3.core.DataType<Float64>

- `rain_mm_event_total`: arro3.core.DataType<Float64>

- `rain_mm_hour`: arro3.core.DataType<Float64>

- `aqi_us`: arro3.core.DataType<Float64>

- `pm1_ugm3`: arro3.core.DataType<Float64>

- `pm25_ugm3`: arro3.core.DataType<Float64>

- `pm10_ugm3`: arro3.core.DataType<Float64>

- `aq_extreme`: arro3.core.DataType<Boolean>

- `indoor_temp_c`: arro3.core.DataType<Float64>

- `indoor_humidity_pct`: arro3.core.DataType<Float64>

- `indoor_pressure_hpa`: arro3.core.DataType<Float64>

- `_batch_id`: arro3.core.DataType<Utf8>

- `_bronze_ingested_at`: arro3.core.DataType<Timestamp(µs, "UTC")>

- `failed_rules`: arro3.core.DataType<List(Utf8, field: 'element')>

- `_quarantined_at`: arro3.core.DataType<Timestamp(µs, "UTC")>


</details>
