-- Books table holds project and stage statuses
create table if not exists public.books (
  id uuid default gen_random_uuid() primary key,
  created_at timestamp with time zone default now(),
  title text not null,
  notes_on_outline_before text not null,
  outline text,
  notes_on_outline_after text,
  status_outline_notes text check (status_outline_notes in ('yes','no','no_notes_needed')),
  -- chapter and final review gating
  chapter_notes_status text check (chapter_notes_status in ('yes','no','no_notes_needed')),
  final_review_notes_status text check (final_review_notes_status in ('yes','no','no_notes_needed')),
  book_output_status text check (book_output_status in ('ready','paused')),
  status text default 'outline_pending' -- outline_pending | chapters_pending | completed | paused
);

-- Chapters table stores chapter content and summaries
create table if not exists public.chapters (
  id uuid default gen_random_uuid() primary key,
  created_at timestamp with time zone default now(),
  book_id uuid references public.books(id) on delete cascade,
  chapter_number int not null,
  content text not null,
  summary text,
  unique (book_id, chapter_number)
);

-- Helpful indices
create index if not exists idx_chapters_book_id on public.chapters(book_id);


