-- One row per version: from opening the balance to knowing why it is negative
WITH runs AS (
    SELECT version, run,
           bool_or(event = 'start')                                   AS started,
           bool_or(event = 'screen' AND detail IN ('entry', 'why'))   AS found_reason,
           bool_or(event = 'answer')                                  AS answered,
           bool_or(event = 'answer' AND detail = 'right')             AS right_answer,
           count(*) FILTER (event = 'tap')                            AS taps,
           max(ms) FILTER (event = 'answer') / 1000.0                 AS seconds
    FROM events GROUP BY version, run
)
SELECT version,
       count(*) FILTER (started)      AS started,
       count(*) FILTER (found_reason) AS found_reason,
       count(*) FILTER (answered)     AS answered,
       count(*) FILTER (right_answer) AS right_answer,
       median(taps)                   AS median_taps,
       median(seconds)                AS median_seconds
FROM runs GROUP BY version ORDER BY version