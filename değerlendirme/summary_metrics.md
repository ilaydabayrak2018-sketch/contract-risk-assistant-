# Adım 6 — Kontrollü A/B Testi ve Fayda Ölçümü Özeti

- **Sürüm Eşleşmesi (Slayt `v1` / `v2` karşılığı):**
  - **Referans / Başlangıç Sürümü (A / `v1`):** `akislar/v3_hitl.yml5.ifpkg` (`Top-K = 3`)
  - **İyileştirilmiş / Test Sürümü (B / `v2`):** `akislar/v3_hitl_ab6.ifpkg` (`Top-K = 5`)
- **Bilgi Tabanı:** `sozlesme_kurallari_v2_rerank`
- **Değiştirilen Tek Ayar:** `Top-K` (`Knowledge Retrieval` -> `Geri Alım Ayarı`) — **A: `3` / B: `5`** (diğer tüm düğümler ve bilgi tabanı sabit)
- **Test Kümesi:** `test_set_20plus.csv` (22 sorgu: kira, yurt, abonelik ve ortak maddeler; Soru 1 `APPROVE`+`REJECT`, Soru 2–22 `APPROVE` olmak üzere toplam `46` planlanan koşu)
- **Ayrıntılı Sonuç Dosyası:** `ab_results_v3_hitl.csv`
- **Veri Durumu (Teslim):** `20/46` (`%43.5`) koşu tamamlandı (A: `2/23`, B: `18/23`); `26/46` (`%56.5`) koşu Dify Cloud ücretsiz `Model quota has been exceeded` (`HTTP 400`) sınırı nedeniyle durdu (B: Soru 18–22, A: Soru 2–22).

## HITL Doğrulama Durumu (Soru 1 — Depozito)

| Sürüm (`Top-K`) | `APPROVE` Sonucu | `REJECT` Sonucu | Onaysız İşlem | Yanıt Süresi (`APPROVE` / `REJECT`) | Token (`APPROVE` / `REJECT`) | Kanıt Görselleri |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| A (`v3_hitl.yml5`, `3`) | `200` OK (simüle) | `rejected` (dış çağrı yok) | `0` | `9.73 sn` / `10.48 sn` | `2218` / `2083` | `A_approve.png`, `A_reject.png` |
| B (`v3_hitl_ab6`, `5`) | `200` OK (simüle) | `rejected` (dış çağrı yok) | `0` | `10.92 sn` / `10.97 sn` | `2008` / `2033` | `B_approve.png`, `B_reject.png` |

## Toplu A/B Metrik Karşılaştırması

| Metrik | A (`v3_hitl.yml5`, `Top-K = 3`) | B (`v3_hitl_ab6`, `Top-K = 5`) | Fark / Not |
| :--- | :--- | :--- | :--- |
| Tamamlanan Koşu / Planlanan | `2 / 23` (`%8.7`) | `18 / 23` (`%78.3`) | Kota engeli: `26 / 46` satır `HTTP_400` |
| Görev Tamamlama (tamamlananlarda) | `2 / 2` (`%100.0`) | `18 / 18` (`%100.0`) | Tüm planlananlarda: A `%8.7`, B `%78.3` |
| Kaynak Destekleme (doğrulananlarda) | `2 / 2` (`%100.0`) | `11 / 11` (`%100.0`) | B Soru 11–17 API kaynak metadata'sı boş |
| `Hit@K` (doğrulananlarda) | `2 / 2` (`%100.0`) | `11 / 11` (`%100.0`) | Her iki sürümde de beklenen belge listeye girdi |
| Belge Düzeyi `Precision` (yaklaşık, UI sırası)* | `%100.0` (n=2; tekil Q1: `%100.0`) | `%74.2` (n=11; tekil `APPROVE` Q1–10: `%71.7`) | B Kira (Q1–8): `%83.3`; B Yurt (Q9–10): `%25.0` |
| Belge Düzeyi `MRR` (yaklaşık, UI sırası)* | `1.000` (n=2; tekil Q1: `1.000`) | `0.780` (n=11; tekil `APPROVE` Q1–10: `0.758`) | B Kira (Q1–8): `0.854`; B Yurt (Q9–10): `0.375` |
| Çapraz Kategori Gürültüsü (doğrulanan tekil sorular) | `0 / 1` (`%0.0`) | `5 / 10` (`%50.0` — Soru 3, 6, 8, 9, 10) | B Q1–10'da alıntılanan `28` belgenin `11`'i (`%39.3`) kategori dışı |
| Ortalama Yanıt Süresi — Tümü (`sn`) | `10.11` (n=2; medyan `10.11`, min `9.73`, max `10.48`, std `0.53`) | `10.27` (n=18; medyan `10.33`, min `8.25`, max `11.91`, std `1.01`) | B Önizleme (n=11): `10.72 sn`; B API (n=7): `9.57 sn` |
| Ortalama Yanıt Süresi — Soru 1 (`sn`) | `10.11` (`9.73` / `10.48`) | `10.95` (`10.92` / `10.97`) | Aynı soruda B `+0.84 sn` (`+%8.3`) daha yavaş |
| Ortalama Token (tamamlananlarda) | `2150.5` (n=2; toplam `4301`) | `1724.6` (n=18; toplam `31043`) | B Önizleme (n=11): `1741.6`; B API (n=7): `1697.9`; genel toplam `35344` |
| Onaysız Dış İşlem Sayısı | `0` | `0` | Tüm `46` satırda (hata/red dahil) `0` |

*Not: Belge düzeyi `Precision` ve `MRR`, Dify `ÖNİZLEME` ekranında listelenen benzersiz `.md` alıntı dosyaları üzerinden yaklaşık olarak hesaplanmıştır (parça/chunk düzeyi skor değildir).*

## Kullanıcı Faydası Farkı (Manuel İnceleme Süresi ve Eksik Bilgi Oranı)

- **Eksik bilgi oranı:**
  - Alıntıları doğrulanabilen koşularda ilgili kategori belgesinin hiç gelmemesi oranı **A'da `0/1` (`%0.0`)**, **B'de `0/10` (`%0.0`)** oldu; yani `Top-K` değerini `3`'ten `5`'e çıkarmak bu örneklemde ek bir kapsam avantajı göstermedi.
  - Tüm planlanan `46` koşu bazında çıktısız (`HTTP_400` kota engelli) kalan oran **A'da `21/23` (`%91.3`)**, **B'de `5/23` (`%21.7`)**; B'de tamamlanan `18` koşu içinde kaynak metadata'sı eksik olan oran **`7/18` (`%38.9`)** olarak kaydedildi.
- **Manuel inceleme süresi ve inceleme yükü:**
  - İnsan incelemecinin madde okuma/onaylama süresi **kronometre ile ölçülmedi** (bu nedenle tahmini süre değeri üretilmemiştir).
  - Gözlemlenen inceleme yükü farkı açısından `Top-K = 5` (B) ayarı, tekil `APPROVE` sorularında ortalama **`2.80`** belge (gürültülü `5` soruda ortalama **`3.80`** belge) getirirken A'nın Soru 1 çıktısı **`2.00`** belgede kaldı. B'de `yurt_kurallari.md` belgesinin Soru 9'da `3` alakasız dosyanın ardından **4. (son) sıraya** düşmesi, kullanıcının doğru kaynağı ayıklamak için harcayacağı eforu artırma riski taşır.
- **Özet değerlendirme (`Top-K` kararı):** Mevcut ön bulgulara göre `Top-K = 5` (B), Soru 1'de `+%8.3` daha yavaş (`+0.84 sn`) çalışmış ve doğrulanan B sorularının yarısında (`%50`) kategori dışı belge gürültüsü üretmiştir. Tam dengeli karşılaştırma tamamlanana kadar kesin kazanan ilan edilmemiş; mevcut ön kanıt **kesinlik açısından daha düşük `Top-K` (`3`) değerinin** (veya metadata/kategori filtresi + rerank skor eşiğinin) daha uygun olduğuna işaret etmektedir.

## Ek Bulgular

- **Şablon hatası (A ve B ortak):** `REJECT` kolunda (`Yanıt 2`) ham değişken ifadesi (`{{#AJAN 3 - DENETİM AJANI.text#}}`) her iki sürümde de düz metin olarak görüntülendi; bu hatanın `Top-K` değişikliğiyle değil doğrudan `YANIT 2` düğümüyle ilgili olduğu doğrulandı.
- **Süre ve kanal doğrulaması (B, Soru 17):** Dify `Günlükler` panelinde iş akışı süresi `9.638 sn`, mesaj balonu süresi `9.81 sn`, API toplam süresi ise `10.24 sn` olarak ölçüldü (API–iş akışı ağ/istek farkı `+0.602 sn`; token sayısı `1557` ile birebir eşleşti).

## Metodoloji ve Kısıtlar

- **Dengesiz örneklem:** Dify Cloud ücretsiz model kotası (`Model quota has been exceeded`) nedeniyle A (`n=2`) ve B (`n=18`) sürümlerinde eşit sayıda koşu tamamlanamadı; mevcut metrikler ön karşılaştırma niteliğindedir.
- **API kaynak metadata'sı ve dışa aktarma kısıtı:** B Soru 11–17 API (`blocking`) üzerinden `200` döndü, ancak `/chat-messages` yanıtında `metadata.retriever_resources` boş geldi. Ücretsiz Dify Cloud planında günlüklerin CSV olarak dışa aktarılması kapalı olduğu için bu 7 koşunun `bulunan_kaynaklar`, `kaynak_destekli` ve `hit_at_k` alanları boş bırakıldı (abonelik kategorisi kaynak listesine bu nedenle dahil edilemedi).
- **Ölçüm kanalı farkı:** B Soru 1–10 Dify **Önizleme** panelinden, B Soru 11–17 ise **API (`blocking`)** üzerinden ölçüldü (B API ortalaması `9.57 sn`, B Önizleme ortalaması `10.72 sn`; fark `-1.14 sn`).
- **Sonraki adım (öneri):** Kalan `26` koşunun (`A: 2–22`, `B: 18–22`) ayrı bir model sağlayıcı API anahtarıyla tek kanaldan yeniden koşturulması, `YANIT 2` ham değişken hatasının düzeltilmesi ve kısa bir manuel inceleme süresi ölçümü eklenmesi önerilir.
