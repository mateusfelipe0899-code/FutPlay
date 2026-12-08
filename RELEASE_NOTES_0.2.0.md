# FutPlay 0.2.0 — desenvolvimento

A versão 0.2.0 prepara o aplicativo para dados reais sem remover o modo demonstração.

Inclui React, TypeScript, Vite, Capacitor 7, Supabase Edge Function e API-Football; cache compartilhado com limites de cota; fallback para cache anterior; favoritos locais; notificações locais enquanto o app está aberto; catálogo de fontes HTTPS e testes Vitest.

Pendências para dados reais: projeto Supabase, schema aplicado, secret API_FOOTBALL_KEY e secrets VITE_SUPABASE_URL / VITE_SUPABASE_ANON_KEY.

O GitHub Actions executará os testes oficiais e o build Android após o commit desta branch.
