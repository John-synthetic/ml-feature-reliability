{{ config(
    unique_key=['user_id', 'feature_timestamp'],
    partition_by={"field": "feature_date", "data_type": "date"},
    cluster_by=["user_id"]
) }}

with activity as (
  select
    user_id,
    event_type,
    event_time,
    duration_seconds,
    json_value(payload, '$.accepted') as flag_accepted
  from {{ ref('fct_activity') }}
  where event_time >= timestamp_sub(current_timestamp(), interval 30 day)
),

entities as (
  select distinct user_id from activity
),

features as (
  select
    e.user_id,
    current_timestamp() as feature_timestamp,
    current_date() as feature_date,
    countif(a.event_type = 'lab_started'
      and a.event_time >= timestamp_sub(current_timestamp(), interval 7 day)
    ) as labs_started_7d,
    countif(a.event_type = 'lab_completed'
      and a.event_time >= timestamp_sub(current_timestamp(), interval 7 day)
    ) as labs_completed_7d,
    safe_divide(
      countif(a.event_type = 'lab_completed'
        and a.event_time >= timestamp_sub(current_timestamp(), interval 7 day)),
      countif(a.event_type = 'lab_started'
        and a.event_time >= timestamp_sub(current_timestamp(), interval 7 day))
    ) as completion_rate_7d,
    avg(if(
      a.event_type = 'lab_completed'
      and a.event_time >= timestamp_sub(current_timestamp(), interval 7 day),
      a.duration_seconds,
      null
    )) as avg_lab_duration_7d,
    safe_divide(
      countif(a.event_type = 'flag_submitted'
        and flag_accepted = 'false'
        and a.event_time >= timestamp_sub(current_timestamp(), interval 7 day)),
      countif(a.event_type = 'flag_submitted'
        and a.event_time >= timestamp_sub(current_timestamp(), interval 7 day))
    ) as failed_flag_rate_7d,
    timestamp_diff(current_timestamp(), max(a.event_time), day)
      as days_since_last_activity,
    'engagement_v1' as feature_definition_version,
    max(a.event_time) as source_watermark
  from entities e
  left join activity a using (user_id)
  group by e.user_id
)

select * from features
