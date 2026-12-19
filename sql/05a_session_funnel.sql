-- Step 5a: one row per session with any funnel step, with its device, traffic medium,
-- and how far it got in the closed and open funnels. Steps 5 and 6 and the dashboard
-- all use this table. The funnel part is the same as 03b_closed_funnel.sql.
WITH events AS (
  SELECT
    user_pseudo_id,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id,
    event_date,
    event_name,
    event_timestamp,
    device.category AS device,
    (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'medium') AS medium,
    traffic_source.medium AS first_touch_medium
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
),
session_info AS (
  -- Facts about the whole session, taken from ALL its events.
  SELECT
    user_pseudo_id,
    ga_session_id,
    PARSE_DATE('%Y%m%d', MIN(event_date)) AS session_date,
    ARRAY_AGG(device             IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS device,
    ARRAY_AGG(medium             IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS session_medium,
    ARRAY_AGG(first_touch_medium IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS first_touch_medium,
    -- Open funnel: did it happen at all, in any order?
    COUNTIF(event_name = 'view_item') > 0        AS any_view,
    COUNTIF(event_name = 'add_to_cart') > 0      AS any_cart,
    COUNTIF(event_name = 'begin_checkout') > 0   AS any_checkout,
    COUNTIF(event_name = 'add_payment_info') > 0 AS any_payment,
    COUNTIF(event_name = 'purchase') > 0         AS any_purchase
  FROM events
  GROUP BY user_pseudo_id, ga_session_id
),
viewed AS (
  -- Everyone in the funnel starts here: the first product view in the session.
  SELECT user_pseudo_id, ga_session_id, MIN(event_timestamp) AS view_at
  FROM events
  WHERE event_name = 'view_item'
  GROUP BY user_pseudo_id, ga_session_id
),
carted AS (
  SELECT s.user_pseudo_id, s.ga_session_id, view_at, MIN(e.event_timestamp) AS cart_at
  FROM viewed AS s
  LEFT JOIN events AS e
    ON  e.user_pseudo_id  = s.user_pseudo_id
    AND e.ga_session_id   = s.ga_session_id
    AND e.event_name      = 'add_to_cart'
    AND e.event_timestamp >= s.view_at
  GROUP BY ALL
),
checked_out AS (
  SELECT s.user_pseudo_id, s.ga_session_id, view_at, cart_at, MIN(e.event_timestamp) AS checkout_at
  FROM carted AS s
  LEFT JOIN events AS e
    ON  e.user_pseudo_id  = s.user_pseudo_id
    AND e.ga_session_id   = s.ga_session_id
    AND e.event_name      = 'begin_checkout'
    AND e.event_timestamp >= s.cart_at
  GROUP BY ALL
),
paid AS (
  SELECT s.user_pseudo_id, s.ga_session_id, view_at, cart_at, checkout_at, MIN(e.event_timestamp) AS payment_at
  FROM checked_out AS s
  LEFT JOIN events AS e
    ON  e.user_pseudo_id  = s.user_pseudo_id
    AND e.ga_session_id   = s.ga_session_id
    AND e.event_name      = 'add_payment_info'
    AND e.event_timestamp >= s.checkout_at
  GROUP BY ALL
),
purchased AS (
  SELECT s.user_pseudo_id, s.ga_session_id, view_at, cart_at, checkout_at, payment_at, MIN(e.event_timestamp) AS purchase_at
  FROM paid AS s
  LEFT JOIN events AS e
    ON  e.user_pseudo_id  = s.user_pseudo_id
    AND e.ga_session_id   = s.ga_session_id
    AND e.event_name      = 'purchase'
    AND e.event_timestamp >= s.payment_at
  GROUP BY ALL
)
SELECT
  i.*,
  p.view_at,
  p.cart_at,
  p.checkout_at,
  p.payment_at,
  p.purchase_at
FROM session_info AS i
LEFT JOIN purchased AS p USING (user_pseudo_id, ga_session_id)
WHERE any_view OR any_cart OR any_checkout OR any_payment OR any_purchase
