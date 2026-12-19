-- SQLite: run against outputs/data.sqlite
SELECT variant, COUNT(*) AS sessions, AVG(purchased) AS conversion FROM records GROUP BY variant;

SELECT utm_source, COUNT(*) AS visits, AVG(purchased) AS conversion FROM records GROUP BY utm_source;