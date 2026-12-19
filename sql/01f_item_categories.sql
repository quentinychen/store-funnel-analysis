-- Step 1f: product categories on shopping events. items is a list, so UNNEST
-- turns one event with three products into three rows.
SELECT
  event_name,
  item.item_category           AS item_category,
  COUNT(*)                     AS item_rows,
  COUNT(DISTINCT item.item_name) AS products
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`, UNNEST(items) AS item
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
GROUP BY event_name, item_category
ORDER BY event_name, item_rows DESC
