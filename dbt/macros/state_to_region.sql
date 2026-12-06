{% macro state_to_region(state_col) %}
    CASE
        WHEN UPPER(TRIM({{ state_col }})) IN ('NY', 'PA', 'MA', 'NJ', 'CT', 'NH', 'VT', 'ME', 'RI') THEN 'Northeast'
        WHEN UPPER(TRIM({{ state_col }})) IN ('IL', 'OH', 'MI', 'IN', 'WI', 'MN', 'IA', 'MO') THEN 'Midwest'
        WHEN UPPER(TRIM({{ state_col }})) IN ('TX', 'FL', 'GA', 'NC', 'VA', 'TN', 'AL', 'SC', 'LA') THEN 'South'
        WHEN UPPER(TRIM({{ state_col }})) IN ('CA', 'WA', 'AZ', 'OR', 'CO', 'NV', 'UT') THEN 'West'
        ELSE 'Unknown'
    END
{% endmacro %}
