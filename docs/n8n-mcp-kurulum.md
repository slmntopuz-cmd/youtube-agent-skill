# n8n-mcp Sunucusu Kurulum Rehberi

Bu rehber, projeye eklenen **n8n skill'lerinin** (`.claude/skills/n8n-*`) tam güçle çalışması için gereken **n8n-mcp** MCP sunucusunu bağlamayı anlatır.

> **n8n-mcp nedir?** Claude'a n8n'in tüm node'larını tanıtan, workflow'ları doğrulayan ve (API anahtarı verilirse) senin n8n sunucunda workflow oluşturup güncelleyebilen bir MCP sunucusudur. Kaynak: <https://github.com/czlonkowski/n8n-mcp> — npm'deki güncel sürüm: **2.104.2** (skill'ler 2.97.0+ öneriyor).

---

## 1. Hangi kurulum yolu sana uygun?

| Yol | Ne gerekir | Artısı | Eksisi |
|---|---|---|---|
| **A. Barındırılan (hosted)** `api.n8n-mcp.com` | Sadece bir URL | Kurulum yok, en hızlı | Kendi n8n'ine yazma yetkisi bu servisin hesabı üzerinden yönetilir |
| **B. Yerel (npx)** | Node.js 18+, n8n adresin ve API anahtarın | Tam kontrol, anahtar sende kalır | Node.js gerekir, anahtarı korumak gerekir |

**Öneri:** Workflow'ları kendi n8n sunucunda oluşturmak/güncellemek istiyorsan **B (yerel)**. Sadece node arama, doğrulama ve şablonlar yeterliyse **A** veya API anahtarsız **B**.

> API anahtarı **olmadan** da çalışır: node arama, doğrulama ve şablon araçları açık kalır; yalnızca n8n'de workflow oluşturma/yönetme araçları kapanır.

---

## 2. n8n API anahtarı oluştur (Yol B için)

1. n8n arayüzünde **Settings → n8n API** sayfasını aç.
2. **Create an API key** de, bir ad ver (örn. `claude-mcp`), süresini seç.
3. Anahtarı kopyala — **bir daha gösterilmez**.
4. Test et:

```bash
curl -H "X-N8N-API-KEY: <ANAHTARIN>" https://<n8n-adresin>/api/v1/workflows
```

JSON listesi dönüyorsa anahtar çalışıyor.

> **Güvenlik:** Anahtarı asla repoya commit'leme, sohbete yapıştırma. Aşağıdaki yöntemler anahtarı dosya dışında tutar.

---

## 3. Kendi bilgisayarında (Claude Code CLI / masaüstü)

### Yol A — Barındırılan sunucu

```bash
claude mcp add --transport http n8n-mcp https://api.n8n-mcp.com/mcp
```

### Yol B — Yerel npx sunucusu

Anahtarı ortam değişkeni olarak ayarla (örn. `~/.bashrc` / `~/.zshrc`):

```bash
export N8N_API_URL="https://<n8n-adresin>"
export N8N_API_KEY="<ANAHTARIN>"
```

Proje köküne `.mcp.json` ekle. `${...}` ifadeleri Claude Code tarafından ortam değişkenlerinden doldurulur, böylece anahtar dosyaya yazılmaz:

```json
{
  "mcpServers": {
    "n8n-mcp": {
      "command": "npx",
      "args": ["-y", "n8n-mcp"],
      "env": {
        "MCP_MODE": "stdio",
        "LOG_LEVEL": "error",
        "DISABLE_CONSOLE_OUTPUT": "true",
        "N8N_API_URL": "${N8N_API_URL}",
        "N8N_API_KEY": "${N8N_API_KEY}"
      }
    }
  }
}
```

> `MCP_MODE: stdio` ve `DISABLE_CONSOLE_OUTPUT: true` zorunludur; aksi halde sunucunun log çıktısı MCP protokolünü bozar.

Alternatif olarak tek komutla (sadece senin kullanıcına, repoya yazılmaz):

```bash
claude mcp add n8n-mcp --scope user \
  -e MCP_MODE=stdio -e LOG_LEVEL=error -e DISABLE_CONSOLE_OUTPUT=true \
  -e N8N_API_URL="$N8N_API_URL" -e N8N_API_KEY="$N8N_API_KEY" \
  -- npx -y n8n-mcp
```

---

## 4. Claude Code bulut oturumunda (claude.ai/code)

Bulut konteyneri kısıtlı bir ağ arkasındadır; iki şey gerekir:

1. **Ağ izni:** Ortamın izinli host listesine n8n sunucunun adresini (örn. `n8n.alanadin.com`) ekle. Yol A için `api.n8n-mcp.com` da eklenmeli.
2. **Anahtar:** Anahtarı ortam değişkenine **düz metin olarak koyma**. Ortamın *network secrets* (ağ sırları) bölümüne ekle:
   - Host: `n8n.alanadin.com`
   - Header: `X-N8N-API-KEY`
   - Değer: anahtarın

   Proxy bu başlığı n8n'e giden her isteğe kendisi ekler. `.mcp.json` içinde `N8N_API_KEY` için sahte bir değer (`"dummy"`) yeterlidir; proxy gerçeğiyle değiştirir.

> Bu iki adımı bulut oturumunda Claude'dan isteyebilirsin: ağ iznini ve anahtar formunu onayına sunar, anahtar sohbete hiç düşmez.

---

## 5. Doğrulama

1. Claude Code'u yeniden başlat (MCP sunucuları oturum başında yüklenir).
2. `/mcp` komutuyla `n8n-mcp` sunucusunun **connected** göründüğünü kontrol et.
3. Claude'a sor: *"n8n-mcp ile sağlık kontrolü yap"* — `n8n_health_check` aracı n8n bağlantısını test eder.
4. Basit bir deneme: *"Webhook'tan gelen veriyi Slack'e gönderen bir workflow tasarla ve doğrula"*.

---

## 6. Sık karşılaşılan sorunlar

| Belirti | Olası neden | Çözüm |
|---|---|---|
| Sunucu bağlanmıyor | Node.js yok / eski | `node -v` ile 18+ olduğunu kontrol et |
| Araçlar çalışıyor ama workflow oluşturulamıyor | API URL/anahtar eksik veya hatalı | 2. adımdaki `curl` testini yap |
| `401 Unauthorized` | Anahtar süresi dolmuş/yanlış | n8n'de yeni anahtar oluştur |
| Bulutta `request blocked: no rule allows host` | Host izinli listede değil | 4. adımdaki ağ iznini ekle |
| JSON/protokol hataları | Konsol çıktısı açık | `DISABLE_CONSOLE_OUTPUT=true`, `MCP_MODE=stdio` |

---

## Not: Hook'lar

Orijinal pakette n8n-mcp çağrılarından önce/sonra hatırlatma gösteren hook'lar da var; bu projeye **eklenmedi** (otomatik betik çalıştırdıkları için). Skill'ler hook'suz da açıklamalarına göre devreye girer.
