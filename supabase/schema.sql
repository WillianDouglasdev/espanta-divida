create extension if not exists pgcrypto;

create table if not exists public.profiles (
    id uuid primary key default gen_random_uuid(),
    demo_key text unique,
    display_name text not null,
    monthly_income numeric(12, 2) not null check (monthly_income >= 0),
    notes text,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table if not exists public.transactions (
    id uuid primary key default gen_random_uuid(),
    profile_id uuid not null references public.profiles(id) on delete cascade,
    transaction_type text not null check (transaction_type in ('income', 'expense')),
    description text not null,
    amount numeric(12, 2) not null check (amount > 0),
    category text check (
        category is null
        or category in (
            'Alimentacao',
            'Transporte',
            'Moradia',
            'Saude',
            'Educacao',
            'Lazer',
            'Assinaturas',
            'Outros'
        )
    ),
    transaction_date date not null,
    recurrence_group_id uuid,
    recurrence_months smallint check (recurrence_months is null or recurrence_months between 1 and 3),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    constraint expense_requires_category check (
        transaction_type <> 'expense'
        or category is not null
    )
);

create index if not exists transactions_profile_date_idx
    on public.transactions(profile_id, transaction_date);

create table if not exists public.debts (
    id uuid primary key default gen_random_uuid(),
    profile_id uuid not null references public.profiles(id) on delete cascade,
    name text not null,
    current_amount numeric(12, 2) not null check (current_amount >= 0),
    monthly_payment numeric(12, 2) not null check (monthly_payment >= 0),
    due_day smallint not null check (due_day between 1 and 31),
    status text not null default 'active' check (status in ('active', 'paused', 'paid')),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create index if not exists debts_profile_status_idx
    on public.debts(profile_id, status);

create table if not exists public.savings_goals (
    id uuid primary key default gen_random_uuid(),
    profile_id uuid not null references public.profiles(id) on delete cascade,
    name text not null,
    target_amount numeric(12, 2) not null check (target_amount > 0),
    current_amount numeric(12, 2) not null default 0 check (current_amount >= 0),
    monthly_saving numeric(12, 2) not null default 0 check (monthly_saving >= 0),
    status text not null default 'active' check (status in ('active', 'completed', 'paused')),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    constraint savings_goal_progress_limit check (current_amount <= target_amount)
);

create unique index if not exists savings_goals_one_active_per_profile_idx
    on public.savings_goals(profile_id)
    where status = 'active';

create table if not exists public.purchase_goals (
    id uuid primary key default gen_random_uuid(),
    profile_id uuid not null references public.profiles(id) on delete cascade,
    name text not null,
    target_amount numeric(12, 2) not null check (target_amount > 0),
    monthly_saving numeric(12, 2) not null check (monthly_saving > 0),
    status text not null default 'planned' check (status in ('planned', 'paused', 'completed')),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create unique index if not exists purchase_goals_one_planned_per_profile_idx
    on public.purchase_goals(profile_id)
    where status = 'planned';
