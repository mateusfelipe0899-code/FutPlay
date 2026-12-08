#!/usr/bin/env python3
"""Apply FutPlay 0.3.1 backend compatibility and no-fake-data hotfix."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1]).resolve()
provider_path = root / "src/lib/provider.ts"
app_path = root / "src/App.tsx"
function_path = root / "supabase/functions/sports-data/index.ts"

provider = provider_path.read_text(encoding="utf-8")
provider = provider.replace("import { demoMatches } from '../data/demoMatches';\n", "")
provider = provider.replace("mode: 'demo' | 'api';", "mode: 'error' | 'api';")
provider, count = re.subn(
    r"function demoFeed\(sportId: SportId, message: string\): MatchFeed \{.*?\n\}",
    "function unavailableFeed(_sportId: SportId, message: string): MatchFeed {\n"
    "  // Nunca exibir placares fictícios quando o backend falhar.\n"
    "  return { matches: [], mode: 'error', message };\n}",
    provider, count=1, flags=re.S
)
if count != 1:
    raise SystemExit("Não encontrei demoFeed em provider.ts")
provider = provider.replace("demoFeed(", "unavailableFeed(")
helper = """
async function describeInvokeError(error: unknown): Promise<string> {
  const value = error as { message?: string; context?: unknown };
  const base = value?.message || 'Falha ao chamar a Edge Function.';
  if (value?.context instanceof Response) {
    const response = value.context;
    const payload = await response.clone().json().catch(() => null) as { error?: string; message?: string } | null;
    const detail = payload?.error || payload?.message;
    return `HTTP ${response.status}${detail ? `: ${detail}` : `: ${base}`}`;
  }
  if (value?.context instanceof Error) return `${base}: ${value.context.message}`;
  return base;
}

"""
marker = "function unavailableFeed(_sportId: SportId, message: string): MatchFeed {"
if marker not in provider:
    raise SystemExit("Não encontrei unavailableFeed em provider.ts")
provider = provider.replace(marker, helper + marker, 1)
old_error = """    if (error) {
      return unavailableFeed(sportId, `Não foi possível consultar ${sportById[sportId].name}: ${error.message}. Confira a Edge Function e os secrets do Supabase.`);
    }"""
new_error = """    if (error) {
      const detail = await describeInvokeError(error);
      return unavailableFeed(sportId, `Não foi possível consultar ${sportById[sportId].name}: ${detail}`);
    }"""
if old_error not in provider:
    raise SystemExit("Não encontrei tratamento do erro invoke em provider.ts")
provider_path.write_text(provider.replace(old_error, new_error, 1), encoding="utf-8")

app = app_path.read_text(encoding="utf-8")
app = app.replace("useState<'demo' | 'api'>('demo')", "useState<'error' | 'api'>('error')")
app = app.replace("demo={feedMode === 'demo' && sportId === 'football'}", "demo={false}")
app = re.sub(
    r"const emptyText = sportId === 'football' && feedMode === 'demo'\n"
    r"    \? 'Os cartões abaixo são apenas demonstrações; conecte o provedor para ver jogos reais\.'\n"
    r"    : `Não há \$\{selectedSport\.eventLabel\.toLocaleLowerCase\('pt-BR'\)\} para esta data e consulta\.`;",
    "const emptyText = feedMessage || `Não há ${selectedSport.eventLabel.toLocaleLowerCase('pt-BR')} para esta data e consulta.`;",
    app, count=1
)
old_banner = """        {feedMode === 'demo' && <div className="demo-banner"><CircleHelp size={16} /><span><strong>Modo de demonstração:</strong> {sportId === 'football' ? 'os jogos de futebol exibidos são fictícios.' : `os dados reais de ${selectedSport.name} ainda não foram conectados.`} {feedMessage}</span></div>}"""
new_banner = """        {feedMode === 'error' && <div className="demo-banner"><CircleHelp size={16} /><span><strong>Dados reais indisponíveis:</strong> {feedMessage || 'Não foi possível consultar o serviço esportivo.'} Nenhum placar fictício será exibido.</span></div>}"""
if old_banner not in app:
    raise SystemExit("Não encontrei o banner demo em App.tsx")
app = app.replace(old_banner, new_banner, 1)
app_path.write_text(app, encoding="utf-8")

function = function_path.read_text(encoding="utf-8")
function = function.replace(
    "'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',",
    "'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type, x-supabase-api-version',", 1
)
old_headers = """function serviceHeaders(serviceKey: string, extra: Record<string, string> = {}) {
  return { apikey: serviceKey, Authorization: `Bearer ${serviceKey}`, ...extra };
}"""
new_headers = """function serviceHeaders(serviceKey: string, extra: Record<string, string> = {}) {
  // sb_secret_ é uma API key, não um JWT: enviar somente no header apikey.
  const headers: Record<string, string> = { apikey: serviceKey, ...extra };
  if (serviceKey.startsWith('eyJ')) headers.Authorization = `Bearer ${serviceKey}`;
  return headers;
}

function getSupabaseServerKey(): string | undefined {
  const raw = Deno.env.get('SUPABASE_SECRET_KEYS');
  if (raw) {
    try {
      const keys = JSON.parse(raw) as Record<string, unknown>;
      const defaultKey = keys.default;
      if (typeof defaultKey === 'string' && defaultKey) return defaultKey;
      const firstKey = Object.values(keys).find((value): value is string => typeof value === 'string' && value.length > 0);
      if (firstKey) return firstKey;
    } catch {
      // Fallback para projetos com a variável JWT legada.
    }
  }
  return Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') || undefined;
}

function isAuthorizedClient(req: Request): boolean {
  const presented = req.headers.get('apikey') || req.headers.get('authorization')?.replace(/^Bearer\\s+/i, '');
  if (!presented) return false;
  const raw = Deno.env.get('SUPABASE_PUBLISHABLE_KEYS');
  if (raw) {
    try {
      const keys = JSON.parse(raw) as Record<string, unknown>;
      if (Object.values(keys).some((value) => value === presented)) return true;
    } catch {
      // Fallback para a chave anon legada.
    }
  }
  return presented === Deno.env.get('SUPABASE_ANON_KEY');
}"""
if old_headers not in function:
    raise SystemExit("Não encontrei serviceHeaders na Edge Function")
function = function.replace(old_headers, new_headers, 1)
old_runtime = """  if (req.method !== 'POST') return json({ error: 'Método não permitido.' }, 405);

  const supabaseUrl = Deno.env.get('SUPABASE_URL');
  const serviceKey = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY');"""
new_runtime = """  if (req.method !== 'POST') return json({ error: 'Método não permitido.' }, 405);
  if (!isAuthorizedClient(req)) return json({ error: 'Chave publicável do aplicativo ausente ou inválida.' }, 401);

  const supabaseUrl = Deno.env.get('SUPABASE_URL');
  const serviceKey = getSupabaseServerKey();"""
if old_runtime not in function:
    raise SystemExit("Não encontrei a inicialização da Edge Function")
function_path.write_text(function.replace(old_runtime, new_runtime, 1), encoding="utf-8")

config = root / "supabase/config.toml"
config.parent.mkdir(parents=True, exist_ok=True)
config.write_text(
    "# FutPlay Edge Functions configuration.\n"
    "[functions.sports-data]\n"
    "# sb_publishable_ não é JWT; a função valida a chave apikey no handler.\n"
    "verify_jwt = false\n",
    encoding="utf-8"
)

migration = root / "supabase/migrations/202612080002_futplay_multisport_backend.sql"
migration.write_text("""-- FutPlay backend: cache compartilhado e cota independente por modalidade.
-- Idempotente para projetos novos e existentes.
create table if not exists public.provider_cache (
  cache_key text primary key,
  payload jsonb not null,
  expires_at timestamptz not null,
  updated_at timestamptz not null default now()
);
alter table public.provider_cache enable row level security;
revoke all on public.provider_cache from anon, authenticated;
grant all on public.provider_cache to service_role;
create index if not exists provider_cache_expires_idx on public.provider_cache(expires_at);

create table if not exists public.sports_provider_api_usage (
  sport_id text not null,
  usage_date date not null,
  request_count integer not null default 0,
  minute_bucket timestamptz not null,
  minute_count integer not null default 0,
  updated_at timestamptz not null default now(),
  primary key (sport_id, usage_date)
);
alter table public.sports_provider_api_usage enable row level security;
revoke all on public.sports_provider_api_usage from anon, authenticated;
grant all on public.sports_provider_api_usage to service_role;

create or replace function public.consume_sports_provider_request(
  p_sport_id text, p_usage_date date, p_minute_bucket timestamptz,
  p_daily_limit integer default 90, p_minute_limit integer default 9
) returns boolean
language plpgsql security definer set search_path = public
as $$
declare v_daily_count integer; v_minute_count integer;
begin
  if p_sport_id is null or length(trim(p_sport_id)) = 0 then return false; end if;
  insert into public.sports_provider_api_usage as current_usage
    (sport_id, usage_date, request_count, minute_bucket, minute_count, updated_at)
  values (p_sport_id, p_usage_date, 1, p_minute_bucket, 1, now())
  on conflict (sport_id, usage_date) do update set
    request_count = current_usage.request_count + 1,
    minute_count = case when current_usage.minute_bucket = p_minute_bucket then current_usage.minute_count + 1 else 1 end,
    minute_bucket = p_minute_bucket, updated_at = now()
  returning request_count, minute_count into v_daily_count, v_minute_count;
  return v_daily_count <= p_daily_limit and v_minute_count <= p_minute_limit;
end;
$$;
revoke all on function public.consume_sports_provider_request(text, date, timestamptz, integer, integer) from public, anon, authenticated;
grant execute on function public.consume_sports_provider_request(text, date, timestamptz, integer, integer) to service_role;
""", encoding="utf-8")

print("FutPlay hotfix 0.3.1 aplicado.")
