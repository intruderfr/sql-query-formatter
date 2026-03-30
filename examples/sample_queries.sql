-- Sample SQL queries for testing the formatter

-- Simple SELECT query
select*from users where id=1and status='active';

-- Complex query with JOINs
select u.name,u.email,count(o.id)as order_count from users u left join orders o on u.id=o.user_id where u.created_at>'2023-01-01'group by u.id,u.name,u.email order by order_count desc;

-- Query with optimization opportunities  
SELECT * FROM users WHERE name LIKE '%john%' ORDER BY created_at;

-- UPDATE without WHERE (dangerous)
UPDATE users SET last_login = NOW();

-- Query with subquery
SELECT name FROM users WHERE id IN (SELECT user_id FROM orders WHERE total > 100);

-- MySQL specific query
SELECT * FROM users WHERE name REGEXP '^[A-Z]' LIMIT 10;

-- PostgreSQL specific query  
SELECT * FROM users WHERE email ILIKE '%@gmail.com' RETURNING id, email;

-- Complex analytical query
WITH monthly_sales AS (
    SELECT 
        DATE_TRUNC('month', order_date) as month,
        SUM(total) as sales
    FROM orders 
    WHERE order_date >= '2023-01-01'
    GROUP BY DATE_TRUNC('month', order_date)
)
SELECT 
    month,
    sales,
    LAG(sales) OVER (ORDER BY month) as prev_month_sales,
    sales - LAG(sales) OVER (ORDER BY month) as growth
FROM monthly_sales
ORDER BY month;