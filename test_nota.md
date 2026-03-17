---
context: tech:security:network
constraints: Richiede TLS 1.3 o superiore.
tags: [sicurezza, crittografia, web]
---
# Protocollo HTTPS

Il protocollo HTTPS (HyperText Transfer Protocol Secure) è l'estensione sicura dell'HTTP.

## Implementazione Standard
```bash
# Verifica certificato di un dominio
openssl s_client -connect google.com:443
```

Questa nota è strettamente correlata al concetto di [[Certificati-SSL]] e alla [[Crittografia-Asimmetrica]].
