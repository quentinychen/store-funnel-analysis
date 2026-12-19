-- Step 2d: how many products does one event list? One view of one product should
-- list one item. Longer lists mean the event describes a page of products.
SELECT
  event_name,
  CASE
    WHEN ARRAY_LENGTH(items) = 0 THEN '0'
    WHEN ARRAY_LENGTH(items) = 1 THEN '1'
    WHEN ARRAY_LENGTH(items) < 12 THEN '2 to 11'
    WHEN ARRAY_LENGTH(items) = 12 THEN '12'
    ELSE '13 or more'
  END AS items_listed,
  COUNT(*) AS events,
  -- Sessions that had at least one event with this list length.
  COUNT(DISTINCT CONCAT(user_pseudo_id, '-', CAST((
    SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id'
  ) AS STRING))) AS sessions,
  COUNTIF((SELECT COUNTIF(quantity IS NOT NULL) FROM UNNEST(items)) > 0) AS events_with_a_quantity,
  -- The three most common page titles, to see what kind of page sends this event.
  APPROX_TOP_COUNT(
    (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'page_title'), 3
  ) AS top_page_titles
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
  AND event_name IN ('view_item', 'select_item', 'add_to_cart', 'begin_checkout', 'purchase')
GROUP BY event_name, items_listed
ORDER BY event_name, events DESC
