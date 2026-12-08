# Configuração multiesportiva — FutPlay 0.3.0

## Supabase

1. Crie um projeto Supabase.
2. Em projeto novo, execute `supabase/schema.sql` no SQL Editor.
3. Em projeto existente da versão 0.2.0, execute `supabase/migrations/202612080001_multisport_quota.sql`.
4. Publique a função:

```bash
supabase login
supabase link --project-ref SEU_PROJECT_REF
supabase functions deploy sports-data
```

5. Em Project Settings → Edge Functions → Secrets, crie `API_SPORTS_KEY` com a chave da sua conta API-Sports.

A chave é usada somente no servidor. Nunca a coloque no frontend, no GitHub público ou em variável VITE.

## GitHub Actions

Configure os secrets `VITE_SUPABASE_URL` e `VITE_SUPABASE_ANON_KEY`, depois rode o workflow de build 0.3.0.

Se essas duas variáveis não estiverem definidas durante o build, o app continuará em modo demonstração.

## Cota e cache

O provedor publica 100 requisições por dia para cada API no plano gratuito. O FutPlay limita cada modalidade a 90 chamadas/dia e 9/minuto. A consulta do dia fica em cache por 20 minutos; outras datas, por 12 horas. Fórmula 1 consulta a temporada e filtra a data no backend, reaproveitando o cache da temporada.

## Teste

1. Abra o FutPlay e escolha uma modalidade.
2. Selecione a data atual.
3. Toque em Atualizar.
4. Quando a integração estiver ativa, o aviso de demonstração desaparece e o provedor aparece na tela.
5. Uma lista vazia pode ser normal se não houver evento coberto naquela data.
