create or replace model 'analytics_ds.purchase_prediction'
options(
    model_type='logistic_reg',
    input_label_cols=['is_purchase'],
) as 

select 
    if(action='purchase', 1, 0) as is_purchase,
    sentiment_score,
    response_time,
from 'analytics_ds.website_logs'
where sentiment_score is not null