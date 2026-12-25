# Adım 6 — Kontrollü A/B Testi Özeti

- **Referans Akış (A):** `akislar/v3_hitl.yml5.ifpkg` (`Top-K = 3`)
- **Güncel Akış (B):** `akislar/v3_hitl_ab6.ifpkg` (`Top-K = 5`)
- **Bilgi Tabanı:** `sozlesme_kurallari_v2_rerank`
- **Değiştirilen Tek Ayar:** `Top-K` (`Knowledge Retrieval` -> `Geri Alım Ayarı`) — **A: `3` / B: `5`**
- **Test Kümesi:** `test_set_20plus.csv` (22 sorgu: kira, yurt, abonelik ve ortak maddeler; toplam 46 planlanan satır)
- **Ayrıntılı Sonuç Dosyası:** `ab_results_v3_hitl.csv`
- **Veri Durumu (Teslim):** `20/46` koşu tamamlandı (A: `2`, B: `18`); `26/46` koşu Dify Cloud ücretsiz `Model quota has been exceeded` (`HTTP 400`) sınırı nedeniyle durdu (B: Soru 18–22, A: Soru 2–22).

## HITL Doğrulama Durumu (Soru 1 — Depozito)

| Sürüm (`Top-K`) | `APPROVE` Sonucu | `REJECT` Sonucu | Onaysız İşlem | Yanıt Süresi (`APPROVE` / `REJECT`) | Token (`APPROVE` / `REJECT`) | Kanıt Görselleri |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| A (`v3_hitl.yml5`, `3`) | `200` OK (simüle) | `rejected` (dış çağrı yok) | 0 | `9.73 sn` / `10.48 sn` | `2218` / `2083` | `A_approve.png`, `A_reject.png` |
| B (`v3_hitl_ab6`, `5`) | `200` OK (simüle) | `rejected` (dış çağrı yok) | 0 | `10.92 sn` / `10.97 sn` | `2008` / `2033` | `B_approve.png`, `B_reject.png` |

## Öne Çıkan Bulgular

- **Çapraz kategori gürültüsü (`Top-K = 5`):** B sürümünde alıntıları doğrulanabilen 10 tekil sorunun **5'inde** (Soru 3, 6, 8, 9, 10 — `%50`) soru kategorisi dışındaki belgeler (`yurt_kurallari.md`, `abonelik_sartlari.md`, `kvkk_ve_gizlilik_kurallari.md`) de geri geldi. Soru 9'da asıl belge `yurt_kurallari.md` 4. (son) sıraya düştü.
- **Şablon hatası (A ve B ortak):** `REJECT` kolunda (`Yanıt 2`) ham değişken ifadesi (`{{#AJAN 3 - DENETİM AJANI.text#}}`) her iki sürümde de düz metin olarak görüntülendi; bu durumun `Top-K` artışıyla değil doğrudan `YANIT 2` düğümüyle ilgili olduğu doğrulandı.
- **Güvenlik / HITL:** Tamamlanan ve kota hatası alan tüm 46 satırda onaysız dış işlem sayısı **`0`** olarak doğrulandı.
- **Süre ve kanal doğrulaması (B, Soru 17):** Dify `Günlükler` panelinde iş akışı süresi `9.638 sn`, mesaj süresi `9.81 sn`, API toplam süresi ise `10.24 sn` olarak ölçüldü (`+0.602 sn` ağ/istek farkı; token sayısı `1557` ile birebir eşleşti).
- **Kota sınırı (`HTTP 400`):** B Soru 18'den itibaren kalan 26 satırda `Model quota has been exceeded` hatası alındı (`onaysiz_islem = 0`).

## Toplu A/B Metrik Karşılaştırması

| Metrik | A (`v3_hitl.yml5`, `Top-K = 3`) | B (`v3_hitl_ab6`, `Top-K = 5`) | Fark / Not |
| :--- | :--- | :--- | :--- |
| Tamamlanan Koşu / Planlanan | `2 / 23` (`%8.7`) | `18 / 23` (`%78.3`) | Kota engeli: 26 satır `HTTP 400` |
| Görev Tamamlama (tamamlananlarda) | `2 / 2` (`%100.0`) | `18 / 18` (`%100.0`) | Tüm planlananlarda: A `%8.7`, B `%78.3` |
| Kaynak Destekleme (doğrulananlarda) | `2 / 2` (`%100.0`) | `11 / 11` (`%100.0`) | B 11–17 API kaynak metadata'sı boş |
| `Hit@K` (doğrulananlarda) | `2 / 2` (`%100.0`) | `11 / 11` (`%100.0`) | B'de 5/10 soruda kategori dışı gürültü |
| Ortalama Yanıt Süresi — Tümü (sn) | `10.11` (n=2, Önizleme) | `10.27` (n=18, Önizleme+API) | B Önizleme (n=11): `10.72 sn`; B API (n=7): `9.57 sn` |
| Ortalama Yanıt Süresi — Soru 1 (sn) | `10.11` (`9.73` / `10.48`) | `10.95` (`10.92` / `10.97`) | Soru 1'de B `+0.84 sn` daha yavaş |
| Ortalama Token (tamamlananlarda) | `2150.5` (n=2; toplam `4301`) | `1724.6` (n=18; toplam `31043`) | B Önizleme (n=11): `1741.6`; B API (n=7): `1697.9` |
| Onaysız Dış İşlem Sayısı | `0` | `0` | `0` |

## Metodoloji ve Kısıtlar

- **Dengesiz örneklem:** Dify Cloud ücretsiz model kotası (`Model quota has been exceeded`) nedeniyle A (`n=2`) ve B (`n=18`) sürümlerinde eşit sayıda koşu tamamlanamadı; mevcut veriler ön karşılaştırma niteliğindedir.
- **API kaynak metadata'sı ve dışa aktarma kısıtı:** B Soru 11–17 API (`blocking`) üzerinden `200` döndü, ancak `/chat-messages` yanıtında `metadata.retriever_resources` boş geldi. Ücretsiz Dify Cloud planında günlüklerin CSV olarak dışa aktarılması kapalı olduğu için bu 7 koşunun `bulunan_kaynaklar`, `kaynak_destekli` ve `hit_at_k` alanları boş bırakıldı (abonelik kategorisi kaynak listesine bu nedenle dahil edilemedi).
- **Ölçüm kanalı farkı:** B Soru 1–10 Dify **Önizleme** panelinden, B Soru 11–17 ise **API (`blocking`)** üzerinden ölçüldü. İleride tüm 46 satırın aynı model sağlayıcısı ve tek ölçüm kanalıyla yeniden koşturulması önerilir.
