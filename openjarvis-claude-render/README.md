# OpenJarvis: Claude ile Render kurulumu

OpenJarvis'i Render'da OpenAI yerine **Claude (Anthropic)** ile çalıştırmak için gereken değişiklikler.

## Değişen dosyalar

| Dosya | Değişiklik |
|---|---|
| `deploy/docker/Dockerfile` | Docker imajına `inference-cloud` ek paketi eklendi. Bu ek, `anthropic` SDK'sını kurar; resmi imajda bu SDK yok |
| `render.yaml` | Model `gpt-4o-mini` yerine `claude-sonnet-5-5` yapıldı; istenen anahtar `OPENAI_API_KEY` yerine `ANTHROPIC_API_KEY` oldu |
| `claude.patch` | Aynı değişikliklerin `git apply` ile uygulanabilen hâli |

## Fork'una uygulama

**Seçenek 1: GitHub web arayüzünden (telefonda da olur)**
1. OpenJarvis fork'unda `render.yaml` dosyasını aç, kalem simgesine bas ve içeriği bu klasördeki `render.yaml` ile değiştirip kaydet (commit).
2. Aynı işlemi `deploy/docker/Dockerfile` için yap.

**Seçenek 2: Bilgisayarda terminalden**
```bash
git clone https://github.com/<KULLANICI_ADIN>/OpenJarvis.git
cd OpenJarvis
git apply /yol/claude.patch
git commit -am "Render: Claude (Anthropic) kullan"
git push
```

## Render'da kurulum
1. Render'da **New → Blueprint** menüsünden fork'unu seç.
2. `ANTHROPIC_API_KEY` alanına console.anthropic.com adresinden aldığın anahtarı gir.
3. **Apply** düğmesine bas ve durum **Live** olana kadar bekle.
4. **Environment** sekmesinden `OPENJARVIS_API_KEY` değerini al ve istek gönderirken `Authorization: Bearer <anahtar>` başlığıyla kullan.

## Modeli değiştirmek
`render.yaml` içindeki `--model` değerini değiştir:
- `claude-sonnet-5-5`: varsayılan, dengeli
- `claude-haiku-5-5`: daha hızlı ve ucuz
- `claude-opus-5-5`: en güçlü, en pahalı
