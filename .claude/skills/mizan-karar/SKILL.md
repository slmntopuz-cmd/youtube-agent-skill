---
name: mizan-karar
description: Türk hukuku olay metni için Mizan-27B karar modelinden kalibre olasılık al (hukuk alanı, temel mevzuat, yargı yolu, talebin yerindeliği, süre sorunu, karmaşıklık ya da özel tipli sorular). Kullanıcı "Mizan", "karar modeli", "bu davanın hangi mahkemede / hangi kanunla / kazanma olasılığı" gibi bir vaka sınıflandırması istediğinde kullan. Hukuki tavsiye değildir.
---

# Mizan Karar Modeli

Kaynak: Hugging Face Space `AlicanKiraz0/Mizan-27B-Turkish-Legal-Decision-Model` (lisans CC BY-NC 4.0, ticari kullanım yok).
Model **metin üretmez**: olay metni + tipli sorular → tek forward pass → her soru için kalibre olasılık.

## Ne zaman

- Kullanıcı bir Türk hukuku olayını anlatıp alan / kanun / yargı yolu / talebin yerindeliği gibi bir **sınıflandırma** istediğinde.
- Gerekçeli görüş, dilekçe ya da içtihat gerekiyorsa bu skill tek başına yetmez; sonucu Yargı PRO / Lexvira gibi kaynaklarla doğrula.

## Nasıl çalıştırılır

```bash
S=.claude/skills/mizan-karar/scripts/karar.py
python3 $S "İşçi üç yıl çalıştı, haklı neden gösterilmeden çıkarıldı; kıdem ve ihbar tazminatı istiyor."
python3 $S -f olay.txt                      # olay dosyadan
python3 $S -f olay.txt -q sorular.json      # özel sorular
python3 $S "..." --raw                      # ham JSON (DecisionResponse)
```

Boş soru verilirse soru bankasındaki 6 soru sorulur:
`hukuk_alani`, `temel_mevzuat`, `yargi_yolu`, `talep_sonucu`, `sure_sorunu`, `karmasiklik`.

### Özel sorular (`questions_json`)

```json
{
  "ihbar_suresinde": {"type": "noul", "instructions": "İhbar süresine uyulmuş mu?"},
  "mahkeme": {"type": "choice", "instructions": "Görevli mahkeme hangisi?",
              "criteria": {"is": "İş mahkemesi", "asliye": "Asliye hukuk", "tuketici": "Tüketici mahkemesi"}},
  "risk": {"type": "score", "instructions": "Davanın kaybedilme riski?", "criteria": ["düşük", "orta", "yüksek"]}
}
```

Tipler: `choice` (criteria: ad → açıklama, en çok 40), `noul` (evet/hayır, criteria yok), `score` (seviye listesi, en çok 10).

### Sınırlar

- Olay metni ≤ 20.000 karakter, ≤ 12 soru, `questions_json` ≤ 16 KB; ad ≤ 64, açıklamalar ≤ 500 karakter.
- ZeroGPU: ilk istek soğuk başlangıçta 30–60 sn sürer. Girişsiz kota çok düşük (`ZeroGPU runs limit` hatası); `HF_TOKEN` ortam değişkeni varsa kota hesaptan düşer.
- Ortam değişkenleri: `HF_TOKEN`, `MIZAN_URL` (varsayılan hf.space adresi), `MIZAN_TIMEOUT` (sn, varsayılan 600).
- Ağ: `alicankiraz0-mizan-27b-turkish-legal-decision-model.hf.space` erişilebilir olmalı.

## Çıktıyı sunarken

1. Her soru için: karar, olasılık / güven ve ilk 2–3 alternatif (tablo).
2. Güven düşükse (≈ %50 altı) bunu açıkça belirt.
3. Her zaman şunu ekle: **"Hukuki tavsiye değildir; model çıktısı uzman incelemesi için önceliklendirme sinyalidir."**
4. Olay metninde kişisel veri varsa göndermeden önce anonimleştir (Space herkese açık bir hizmettir).

## Alternatif: MCP

Space aynı `karar` aracını MCP olarak da sunar:
`https://alicankiraz0-mizan-27b-turkish-legal-decision-model.hf.space/gradio_api/mcp/`
