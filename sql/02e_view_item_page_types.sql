-- Step 2e: what kind of page sends view_item when its item list is empty or not?
-- Product names come from the item lists themselves, then get matched to page titles.
WITH product_names AS (
  SELECT DISTINCT TRIM(item.item_name) AS item_name
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`, UNNEST(items) AS item
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
    AND event_name IN ('view_item', 'add_to_cart', 'purchase')
),
views AS (
  SELECT
    IF(ARRAY_LENGTH(items) = 0, 'empty item list', 'has items') AS list_type,
    TRIM((SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'page_title')) AS page_title
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
    AND event_name = 'view_item'
)
SELECT
  list_type,
  COUNT(*)                                                          AS events,
  COUNTIF(page_title IN (SELECT item_name FROM product_names))      AS title_is_a_product_name,
  COUNTIF(page_title LIKE '%| Google Merchandise Store')            AS title_is_a_category_page,
  COUNTIF(page_title IN ('Home', 'Store search results'))           AS title_is_home_or_search,
  COUNT(DISTINCT page_title)                                        AS distinct_titles
FROM views
GROUP BY list_type
