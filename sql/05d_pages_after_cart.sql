-- Step 5d: which pages do cart sessions see AFTER their first cart event, split by
-- whether they went on to begin checkout? This shows where in between they stop.
WITH events AS (
  SELECT
    user_pseudo_id,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id,
    (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'page_title') AS page_title,
    event_date,
    event_name,
    event_timestamp
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
),
carts AS (
  SELECT
    user_pseudo_id,
    ga_session_id,
    MIN(IF(event_name = 'add_to_cart', event_timestamp, NULL)) AS cart_at
  FROM events
  GROUP BY user_pseudo_id, ga_session_id
  HAVING cart_at IS NOT NULL AND MIN(event_date) >= '20201126'
),
checkouts AS (
  SELECT c.user_pseudo_id, c.ga_session_id, c.cart_at, MIN(e.event_timestamp) AS checkout_at
  FROM carts AS c
  LEFT JOIN events AS e
    ON  e.user_pseudo_id   = c.user_pseudo_id
    AND e.ga_session_id    = c.ga_session_id
    AND e.event_name       = 'begin_checkout'
    AND e.event_timestamp >= c.cart_at
  GROUP BY ALL
)
SELECT
  e.page_title,
  COUNT(DISTINCT IF(checkout_at IS NULL, CONCAT(c.user_pseudo_id, '-', c.ga_session_id), NULL))     AS sessions_without_checkout,
  -- For sessions that did check out, only count pages seen before they got there.
  COUNT(DISTINCT IF(e.event_timestamp < checkout_at, CONCAT(c.user_pseudo_id, '-', c.ga_session_id), NULL)) AS sessions_with_checkout,
  (SELECT COUNTIF(checkout_at IS NULL) FROM checkouts)     AS all_without_checkout,
  (SELECT COUNTIF(checkout_at IS NOT NULL) FROM checkouts) AS all_with_checkout
FROM checkouts AS c
JOIN events AS e USING (user_pseudo_id, ga_session_id)
WHERE e.event_name = 'page_view'
  AND e.event_timestamp >= c.cart_at
GROUP BY page_title
ORDER BY sessions_without_checkout DESC
