-- Step 5e: one row per cart session, with the first time it reached the Shopping Cart
-- page and then the Log In page, so the cart-to-checkout drop can be split into parts.
WITH events AS (
  SELECT
    user_pseudo_id,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id,
    (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'page_title') AS page_title,
    event_name,
    event_timestamp
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
),
viewed AS (
  SELECT user_pseudo_id, ga_session_id, MIN(event_timestamp) AS view_at
  FROM events
  WHERE event_name = 'view_item'
  GROUP BY ALL
),
carted AS (
  -- Same definition as the closed funnel: first cart event at or after the first view.
  SELECT v.user_pseudo_id, v.ga_session_id, MIN(e.event_timestamp) AS cart_at
  FROM viewed AS v
  JOIN events AS e USING (user_pseudo_id, ga_session_id)
  WHERE e.event_name = 'add_to_cart' AND e.event_timestamp >= v.view_at
  GROUP BY ALL
)
SELECT
  c.user_pseudo_id,
  c.ga_session_id,
  MIN(IF(e.event_name = 'page_view' AND e.page_title = 'Shopping Cart', e.event_timestamp, NULL)) AS cart_page_at,
  MIN(IF(e.event_name = 'page_view' AND e.page_title = 'The Google Merchandise Store - Log In', e.event_timestamp, NULL)) AS login_page_at,
  MIN(IF(e.event_name = 'begin_checkout', e.event_timestamp, NULL)) AS checkout_at
FROM carted AS c
JOIN events AS e USING (user_pseudo_id, ga_session_id)
WHERE e.event_timestamp >= c.cart_at
GROUP BY user_pseudo_id, ga_session_id
