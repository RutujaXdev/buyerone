-- 1. Leads by score
SELECT lead_score, COUNT(*) AS buyers FROM buyers GROUP BY lead_score ORDER BY buyers DESC;

-- 2. Which source brings the most hot leads?
SELECT source, COUNT(*) AS buyers,
       SUM(lead_score = 'Hot') AS hot,
       ROUND(100.0 * SUM(lead_score = 'Hot') / COUNT(*), 1) AS hot_pct
FROM buyers GROUP BY source ORDER BY hot_pct DESC;

-- 3. Hot leads who have not visited the sales office yet (call these first)
SELECT buyer_id, name, phone, high_intent_visits FROM buyers
WHERE lead_score = 'Hot' AND walked_in = 0
ORDER BY high_intent_visits DESC LIMIT 20;
