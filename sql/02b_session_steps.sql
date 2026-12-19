-- Step 2b: one row per session that did at least one funnel step, with the first
-- time and the number of events for each step. The audit and funnel use this.
WITH events AS (
  SELECT
    user_pseudo_id,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id,
    event_date,
    event_name,
    event_timestamp  -- microseconds since 1970, so larger means later
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
)
SELECT
  user_pseudo_id,
  ga_session_id,
  PARSE_DATE('%Y%m%d', MIN(event_date)) AS session_date,
  -- MIN(IF(...)) = the earliest time of that one event. It is NULL if it never happened.
  MIN(IF(event_name = 'view_item',         event_timestamp, NULL)) AS view_item_at,
  MIN(IF(event_name = 'add_to_cart',       event_timestamp, NULL)) AS add_to_cart_at,
  MIN(IF(event_name = 'begin_checkout',    event_timestamp, NULL)) AS begin_checkout_at,
  MIN(IF(event_name = 'add_shipping_info', event_timestamp, NULL)) AS add_shipping_info_at,
  MIN(IF(event_name = 'add_payment_info',  event_timestamp, NULL)) AS add_payment_info_at,
  MIN(IF(event_name = 'purchase',          event_timestamp, NULL)) AS purchase_at,
  COUNTIF(event_name = 'begin_checkout')    AS begin_checkout_events,
  COUNTIF(event_name = 'add_shipping_info') AS add_shipping_info_events,
  COUNTIF(event_name = 'purchase')          AS purchase_events
FROM events
GROUP BY user_pseudo_id, ga_session_id
HAVING COUNTIF(event_name IN ('view_item', 'add_to_cart', 'begin_checkout',
                              'add_shipping_info', 'add_payment_info', 'purchase')) > 0
