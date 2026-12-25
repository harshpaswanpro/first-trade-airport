-- How often each reason comes up, and how the people who gave it behave
SELECT topic,
       count(*)                                    AS reviews,
       count(*) FILTER (day <> DATE '2026-10-28')  AS without_outage_day,
       sum(leaving)                                AS leaving,
       sum(unused)                                 AS unused,
       sum(wrote_before)                           AS wrote_before
FROM reviews
WHERE topic NOT IN ('none', 'happy')
GROUP BY topic
ORDER BY reviews DESC, topic