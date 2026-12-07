# FutPlay

Repositório do aplicativo FutPlay. A branch `main` preserva a versão estável; o desenvolvimento 0.2.0 acontece em `feat/futplay-0.2.0`.

## Build Android 0.2.0

O workflow `.github/workflows/android-apk.yml`:
1. Extrai o pacote de código versionado.
2. Instala dependências Node.
3. Executa Vitest.
4. Gera o build web.
5. Sincroniza Capacitor.
6. Compila o APK Android debug.
7. Publica APK, web dist e fonte como artifacts por 7 dias.

## Ativar dados reais

Configure os secrets `VITE_SUPABASE_URL` e `VITE_SUPABASE_ANON_KEY` no GitHub Actions.

No Supabase:
- Execute `supabase/schema.sql`.
- Cadastre `API_FOOTBALL_KEY` como secret da Edge Function.
- Publique `supabase/functions/football-data`.

Nunca exponha `SUPABASE_SERVICE_ROLE_KEY` nem `API_FOOTBALL_KEY` no app ou no GitHub Actions.

## Limitações conhecidas

- APK debug, não release assinado.
- Notificações locais exigem o app aberto; push em segundo plano ainda não está implementado.
- A atualização de placares depende da cota do provedor.
- Só cadastrar fontes de transmissão autorizadas.
