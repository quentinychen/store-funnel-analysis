-- Step 1b: events per day. A missing or very low day would mean a tracking gap.
SELECT
  PARSE_DATE('%Y%m%d', event_date) AS day,  -- turns the text '20201101' into a real date
  COUNT(*)                         AS events,
  COUNT(DISTINCT user_pseudo_id)   AS users,
  COUNTIF(event_name = 'purchase') AS purchase_events
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
GROUP BY day
ORDER BY day
