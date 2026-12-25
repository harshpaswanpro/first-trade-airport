-- What the public reply did for people who were charged by surprise, against everyone else with a reason
SELECT topic = 'surprise'                              AS surprise,
       count(*)                                        AS reviews,
       count(reply_day)                                AS replied,
       count(*) FILTER (reply_points_to IS NOT NULL)   AS sent_to_ledger,
       count(*) FILTER (reply_points_to = 'narration') AS sent_to_narration,
       count(*) FILTER (reply_asks_details = 1)        AS asked_for_details
FROM reviews
WHERE topic NOT IN ('none', 'happy')
GROUP BY 1
ORDER BY 1