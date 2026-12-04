---
name: wrap-up
description: "Oturumu düzgün kapatır: bu oturumda yapılanları özetler, açık kalan işleri ve riskleri listeler, git durumunu (commit edilmemiş/push edilmemiş değişiklikler) kontrol eder, graphify grafiğini günceller ve bir sonraki oturum için kısa bir devir notu yazar. Tetikleyiciler: /wrap-up, 'oturumu kapat', 'toparla', 'günü bitir', 'wrap up', 'session summary', 'end of session'."
---

# /wrap-up — Oturum Kapanışı

Kullanıcı oturumu bitirmek istediğinde bu adımları **sırayla** uygula. Kısa ve doğrudan ol; yanıt Türkçe olsun.

## 1. Durumu topla (sadece oku)

```bash
git status -sb
git log --oneline @{u}..HEAD 2>/dev/null || git log --oneline -10
git diff --stat
git stash list
```

- Push edilmemiş commit, commit edilmemiş değişiklik ve stash var mı tespit et.
- Konuşma geçmişinden bu oturumda **yapılan**, **yarım kalan** ve **kararlaştırılan** şeyleri çıkar. Konuşmada geçmeyen bir şeyi uydurma.

## 2. Grafiği güncelle

Kod değiştiyse ve `graphify-out/graph.json` varsa:

```bash
graphify update .
```

Komut yoksa veya hata verirse bunu raporda belirt, durdurma.

## 3. Git işlemleri — onay iste

- Commit edilmemiş değişiklik varsa: önerilen commit mesajını göster ve **kullanıcı onaylamadan commit/push yapma**.
- Onay gelirse: mevcut geliştirme dalına commit at, `git push -u origin <dal>` ile gönder (ağ hatasında üstel bekleme ile en fazla 4 deneme).
- Asla force-push yapma, varsayılan dala doğrudan push etme.

## 4. Devir notu yaz

`docs/sessions/YYYY-MM-DD.md` dosyasına (aynı gün varsa sona ekle) şu şablonu yaz:

```markdown
## Oturum — <saat>

**Yapılanlar**
- ...

**Açık işler / Sonraki adımlar**
- [ ] ...

**Kararlar**
- ...

**Riskler / Dikkat**
- ...

**Git durumu:** <dal>, <son commit kısa hash + mesaj>, push: evet/hayır
```

Kullanıcı not dosyası istemezse bu adımı atla.

## 5. Kullanıcıya rapor

Şu formatta, kısa:

| Başlık | Durum |
|---|---|
| Yapılanlar | 2–5 madde |
| Açık işler | öncelik sırasıyla |
| Git | temiz / commit bekliyor / push bekliyor |
| Graphify | güncellendi / gerek yok / hata |

Sonunda **tek** somut "sonraki adım" önerisi ver. Belirsiz kalan bir şey varsa tahmin yürütme, açıkça "doğrulanmadı" de.
