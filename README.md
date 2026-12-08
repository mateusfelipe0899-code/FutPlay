# FutPlay — versão 0.3.0 Multiesportiva

O FutPlay está sendo ampliado de futebol para 12 modalidades da API-Sports: Futebol, AFL, Baseball, Basquete, Fórmula 1, Handebol, Hockey, MMA, NBA, NFL/NCAA, Rugby e Vôlei.

## Publicar o código e gerar o APK

1. Baixe o pacote `FutPlay_MVP_0.3.0_Multisport.zip` disponibilizado nesta conversa.
2. Envie esse arquivo para a raiz deste repositório, mantendo exatamente esse nome.
3. Abra Actions → **FutPlay 0.3.0 - Build Android APK** → Run workflow.
4. Ao terminar, baixe o artifact **FutPlay-0.3.0-debug-APK**.

## Ativar dados reais

No Supabase:
- Execute `FutPlay/supabase/migrations/202612080001_multisport_quota.sql` (ou o schema completo num projeto novo).
- Publique `FutPlay/supabase/functions/sports-data`.
- Cadastre `API_SPORTS_KEY` nos Edge Function Secrets.

No GitHub, configure os Actions secrets:
- `VITE_SUPABASE_URL`
- `VITE_SUPABASE_ANON_KEY`

Sem esses passos, o app continua em modo de demonstração. A chave API-Sports nunca deve ser colocada no app ou em variável `VITE_*`.

## Plano gratuito

A integração aplica cache compartilhado e limite interno de 90 chamadas/dia por modalidade, com 9 por minuto, para manter margem em relação à cota gratuita publicada pelo provedor. Não promete atualização segundo a segundo.

Veja `docs/MULTISPORT_SETUP.md` dentro do pacote para o passo a passo completo.
