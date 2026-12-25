-- Days with far more one-star reviews than usual: often an outage
WITH d AS (SELECT day, one, one + two + three + four + five AS reviews FROM stars),
     m AS (SELECT median(one) AS usual FROM d)
SELECT day, one, reviews, usual FROM d, m WHERE one >= 5 * greatest(usual, 1) ORDER BY one DESC