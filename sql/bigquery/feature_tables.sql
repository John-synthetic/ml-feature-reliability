CREATE TABLE IF NOT EXISTS `my-project.ml_features.user_engagement_features` (
  user_id STRING NOT NULL,
  feature_timestamp TIMESTAMP NOT NULL,
  feature_date DATE NOT NULL,
  labs_started_7d INT64,
  labs_completed_7d INT64,
  completion_rate_7d FLOAT64,
  avg_lab_duration_7d FLOAT64,
  failed_flag_rate_7d FLOAT64,
  days_since_last_activity INT64,
  feature_definition_version STRING NOT NULL,
  source_watermark TIMESTAMP NOT NULL,
  quality_status STRING NOT NULL
)
PARTITION BY feature_date
CLUSTER BY user_id;
