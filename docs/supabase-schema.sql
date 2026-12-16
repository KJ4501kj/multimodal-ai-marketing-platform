-- Supabase starter schema for the final project phase.
-- Use this later, after the local prototype is working.

create table if not exists public.campaigns (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  brand_name text not null,
  product_name text not null,
  target_audience text,
  campaign_goal text,
  tone text,
  platform text,
  language text,
  prompt_strategy text,
  input_data jsonb not null,
  output_data jsonb not null,
  overall_score int,
  generated_by text
);

create table if not exists public.prompt_experiments (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  brand_name text not null,
  product_name text not null,
  input_data jsonb not null,
  variants jsonb not null,
  winner_strategy text,
  experiment_metrics jsonb,
  comparison_summary text
);

create table if not exists public.feedback (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  campaign_id uuid references public.campaigns(id) on delete cascade,
  prompt_strategy text,
  user_rating int check (user_rating between 1 and 5),
  feedback_text text
);

-- Optional indexes for faster filtering later.
create index if not exists idx_campaigns_created_at on public.campaigns(created_at desc);
create index if not exists idx_campaigns_brand_name on public.campaigns(brand_name);
create index if not exists idx_campaigns_prompt_strategy on public.campaigns(prompt_strategy);
create index if not exists idx_experiments_created_at on public.prompt_experiments(created_at desc);
create index if not exists idx_feedback_campaign_id on public.feedback(campaign_id);
