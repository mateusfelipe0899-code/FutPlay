# FutPlay — versão 0.3.0 Multiesportiva

O FutPlay está sendo ampliado de futebol para 12 modalidades da API-Sports: Futebol, AFL, Baseball, Basquete, Fórmula 1, Handebol, Hockey, MMA, NBA, NFL/NCAA, Rugby e Vôlei.

## Publicar o código e gerar o APK

1. Abra Actions → **FutPlay 0.3.0 - Build Android APK**.
2. Execute **Run workflow** na branch `feat/futplay-0.2.0`.
3. Ao terminar, baixe o artifact **FutPlay-0.3.0-debug-APK**.

A URL do Supabase e a chave publicável já estão configuradas no workflow. Elas são configuração pública do cliente; não use uma chave `sb_secret_` no aplicativo.

## Ativar dados reais

No projeto Supabase:

1. Se o projeto ainda não tem as tabelas do FutPlay, execute `supabase/schema.sql` no SQL Editor. Se ele já usa o schema anterior do FutPlay 0.2.0, execute `supabase/migrations/202612080001_multisport_quota.sql`.
2. Publique a Edge Function `supabase/functions/sports-data`.
3. Em Edge Functions → Secrets, cadastre `API_SPORTS_KEY` com a chave da conta API-Sports.

A chave API-Sports e a chave interna do Supabase ficam somente no servidor. Nunca coloque nenhuma delas no aplicativo, no repositório público ou em variável `VITE_*`.

Sem o schema, a Edge Function publicada e o secret `API_SPORTS_KEY`, o app continua em modo de demonstração.

## Plano gratuito

A integração aplica cache compartilhado e limite interno de 90 chamadas/dia por modalidade, com 9 por minuto, para manter margem em relação à cota gratuita publicada pelo provedor. Não promete atualização segundo a segundo.

Veja `docs/MULTISPORT_SETUP.md` dentro do pacote para o passo a passo completo.
