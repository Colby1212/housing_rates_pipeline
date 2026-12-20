CREATE TABLE IF NOT EXISTS series (
    series_id   text PRIMARY KEY,
    source      text NOT NULL CHECK (source IN ('boc', 'statcan')),
    code        text NOT NULL,
    frequency   text NOT NULL CHECK (frequency IN ('daily', 'weekly', 'monthly', 'quarterly')),
    unit        text NOT NULL,
    start_date  date NOT NULL,
    UNIQUE (source, code)
);


CREATE TABLE IF NOT EXISTS raw_observations (
    series_id   text NOT NULL REFERENCES series (series_id),
    obs_date    date NOT NULL,
    value       numeric NOT NULL,
    fetched_at  timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (series_id, obs_date)
);


CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id       integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    started_at   timestamptz NOT NULL DEFAULT now(),
    finished_at  timestamptz,
    status       text NOT NULL DEFAULT 'running'
                 CHECK (status IN ('running', 'success', 'failed')),
    rows_loaded  integer
);

CREATE SCHEMA IF NOT EXISTS analytics;