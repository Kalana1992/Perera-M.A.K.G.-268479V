CREATE OR REPLACE VIEW vw_delivery_geographic_performance AS
SELECT
    d.order_id,
    d.customer_id,
    g.customer_state,
    d.delivery_status,
    d.delivery_duration_days,
    d.delivery_difference_days,
    d.late_delivery_flag
FROM vw_delivery_performance AS d
LEFT JOIN vw_customer_geography AS g
    ON d.customer_id = g.customer_id;
