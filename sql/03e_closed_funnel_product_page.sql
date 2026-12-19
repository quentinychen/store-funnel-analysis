-- Step 3e: the closed funnel again, starting from a SINGLE PRODUCT PAGE. The audit found
-- that view_item also fires on category pages. On product pages its item list is empty.
-- Each step keeps every session (LEFT JOIN) and looks for the first matching event
-- at or after the step before. If there is none, the time is NULL, and nothing can
-- be later than NULL, so the session also drops out of every step after it.
-- >= and not >, because GA4 can stamp two events sent together with the same time.
WITH events AS (
  SELECT
    user_pseudo_id,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id,
    event_date,
    event_name,
    event_timestamp,
    ARRAY_LENGTH(items) AS items_listed
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
),
session_dates AS (
  -- The day the session started, taken from ALL its events.
  SELECT user_pseudo_id, ga_session_id, PARSE_DATE('%Y%m%d', MIN(event_date)) AS session_date
  FROM events
  GROUP BY user_pseudo_id, ga_session_id
),
viewed AS (
  -- Everyone in the funnel starts here: the first product PAGE in the session.
  SELECT user_pseudo_id, ga_session_id, MIN(event_timestamp) AS view_at
  FROM events
  WHERE event_name = 'view_item' AND items_listed = 0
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
),
windows AS (
  SELECT 'full' AS date_window, DATE '2020-11-01' AS start_date
  UNION ALL
  SELECT 'clean', DATE '2020-11-26'
)
SELECT
  date_window,
  COUNT(*)           AS view_item,
  COUNT(cart_at)     AS add_to_cart,
  COUNT(checkout_at) AS begin_checkout,
  COUNT(payment_at)  AS add_payment_info,
  COUNT(purchase_at) AS purchase
FROM windows
JOIN session_dates ON session_date >= start_date
JOIN purchased USING (user_pseudo_id, ga_session_id)
GROUP BY date_window
ORDER BY date_window
