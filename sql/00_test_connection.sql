-- Step 0: prove that this computer can reach BigQuery and read the dataset.
-- It reads one day and one small column, so it costs almost nothing.
SELECT
  MIN(event_date) AS first_day,
  MAX(event_date) AS last_day,
  COUNT(*)        AS events
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
-- There is one table per day. This keeps only the table for Nov 1, 2020.
WHERE _TABLE_SUFFIX = '20201101'
