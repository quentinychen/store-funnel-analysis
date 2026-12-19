-- Step 2a: funnel events per day. A step that drops to zero on some days is a
-- tracking problem, because shoppers did not all stop doing it at once.
SELECT
  PARSE_DATE('%Y%m%d', event_date)           AS day,
  COUNTIF(event_name = 'view_item')          AS view_item,
  COUNTIF(event_name = 'select_item')        AS select_item,
  COUNTIF(event_name = 'add_to_cart')        AS add_to_cart,
  COUNTIF(event_name = 'begin_checkout')     AS begin_checkout,
  COUNTIF(event_name = 'add_shipping_info')  AS add_shipping_info,
  COUNTIF(event_name = 'add_payment_info')   AS add_payment_info,
  COUNTIF(event_name = 'purchase')           AS purchase
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
GROUP BY day
ORDER BY day
