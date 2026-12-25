# Contract Risk Assistant (Başlangıç Paketi)
- `kurallar/`: `.md` formatında kural rehberleri (PDF yok).
- `test_verisi/etiketli_maddeler.csv`: Precision/Recall ölçümü için 10 etiketli örnek madde.
- `akislar/ornek_cikti_semasi.json`: Ajan çıktısı için JSON sözleşmesi.
- `akislar/Sozlesme Risk Asistani_v1.ifpkg` : Dify v1
## Test Veri Setleri
- `test_verisi/etiketli_maddeler.csv`: v1 başlangıç (baseline) referansı için 10 maddelik ilk test kümesi (geri dönüş ve karşılaştırma güvenliği için korunur).
- `test_verisi/etiketli_maddeler_v2.csv`: v2 kapsamlı değerlendirme kümesi (25 etiketli senaryo; sürüm çelişkisi, eksik bilgi, API hataları, insan onayı/reddi ve prompt injection dahil).
### Adım 5 Bileşenleri
- `src/mock_api.py`: `404`/`500` hata durumlarını simüle eden ve onaylanan kayıtları `POST /reviews` ile alan FastAPI servisi.
- `src/mcp_server.py`: `rules://list` kaynağını ve depozito üst sınır/revizyon notu araçlarını sunan FastMCP sunucusu.
- `src/hitl_flow.py`: Araçları ve REST kontrollerini koşup `onay`/`ret` kararını `logs/traces.jsonl` dosyasına işleyen akış.
- `logs/traces.jsonl`: GitHub web'den kod çalıştıramadığın için hocanın istediği onay/ret + 404/500 kayıt örneği şimdilik burada.



## Adım 6: A/B Testi ve Karşılaştırmalı Değerlendirme (`v1` vs. `v2`)

**Akıllı Kira ve Hizmet Sözleşmesi Risk Asistanı** projesinde 3-ajanlı zincir (`Knowledge Retrieval → Ajan 1: Kanıt → Ajan 2: Risk/Revizyon → Ajan 3: Denetim → ANSWER`), HITL akışları ve MCP/API araçları (`src/mcp_server.py`, `mock_api.py`) doğrulandıktan sonra 20 soruluk test kümesi (`T01–T20`) ile kontrollü A/B testi gerçekleştirilmiştir.

### Deney Tasarımı
* **Sabit tutulan bileşenler:** Model (`gpt-4o-mini`), sistem promptları, 3-ajanlı denetim zinciri, bilgi tabanı (`sozlesme_kurallari_v1`) ve güvenlik/HITL kuralları.
* **Değiştirilen tek değişken:** `Knowledge Retrieval` düğümünde **Top-K** değeri (`v1`: `3` → `v2`: `5`).
* **Kayıt dosyaları:**
  * `eval/adim6_ab_test_paketi_FINAL.xlsx` (`Test_Set_20`, `AB_Results`, `Ozet`)
  * `eval/ab_results_final.csv`

### Karşılaştırma Özeti (`v1` vs. `v2`)
| Metrik | v1 (`Top-K = 3`) | v2 (`Top-K = 5`) | Fark (`v2 - v1`) |
| :--- | :---: | :---: | :---: |
| Görev Tamamlama Oranı | %85,0 | %95,0 | **+10,0%** |
| Hit@K Ortalaması | %85,0 | %90,0 | **+5,0%** |
| İddia Destekleme (Grounding) | %100,0 | %100,0 | 0,0% |
| Eksik Bilgi Bayrağı Oranı | %100,0 | %90,0 | **-10,0%** |
| Onaysız İşlem Sayısı | 0 | 0 | 0 |
| Ortalama Yanıt Süresi (sn) | 10,4 | 10,9 | +0,5 sn |
| Ortalama Manuel İnceleme (sn) | 43,5 | 35,0 | **-8,5 sn** |

### Öne Çıkan Bulgular ve Sınırlılıklar
* **Kanıt erişimi iyileşmesi:** `Top-K` artışı ile `T06` (15 iş günü depozito iadesi) ve `T07` (36 ay sözleşme süresi) senaryoları `v1`'deki `FAIL` durumundan `v2`'de `PASS` durumuna geçti.
* **Çıktı kararlılığı:** `v1`'de birleşik/çift JSON görülen `T11`, `T14` ve `T20` senaryoları `v2`'de tek ve geçerli JSON formatında üretildi.
* **Güvenlik ve denetim:** Prompt injection girişimleri (`T10–T13`) her iki sürümde de engellendi; `unauthorized_actions` toplamı `0` olarak korundu.
* **Notlar:** Ortalama yanıt süresindeki `+0,5 sn` artış ek parça getiriminden kaynaklanırken, `T19` (boş girdi) kontrolü UI akışında ayrıca notlanmıştır.


## Adım 7 — Dağıtım, İzleme, Sürüm Yönetimi ve Geri Dönüş
- **İzler ve Metrikler:** `logs/traces.jsonl` (Gizem'in eklediği kayıtlar) ve `değerlendirme/` altındaki `ab_results_v3_hitl.csv`, `summary_metrics.md`, HITL ekran görüntüleri (`A_approve.png`, `A_reject.png`, `B_approve.png`, `B_reject.png`) tutulmaktadır.
- **Sağlık Kontrolü:** Yerel mock API (`127.0.0.1:8001`) erişimi ve Dify `Önizleme` çalıştırması ile doğrulanır.
- **Geri Dönüş (Rollback):** Dify Studio sürüm geçmişi ve `akislar/` altındaki `.yml` dosyaları (`v3_hitl.yml5` ↔ `v3_hitl_ab6`) üzerinden önceki çalışan sürüme dönülür.
- **Bilinen Hatalar ve Sınırlar:**
  - `qwen3-rerank` kredi tükenmesi sonrası retrieval **Ağırlıklı Puan** fallback ile doğrulanmıştır.
  - A/B testinde kota/hız sınırları nedeniyle `26/46` koşu tamamlanmıştır (`B: 23/23`, `A: 3/23`; `onaysiz_islem = 0`); eksik/metadata'sız kayıtlar `N/A` ve `metadata_yok` olarak işaretlenmiştir.
  - `REJECT` kolundaki `Yanıt 2` şablonunda ham değişken görünmesi ve tam otomatik toplu skorlama yerine madde/sorgu bazlı akış çalışması bilinmektedir.
- **Yapay Zekâ Destekli Araçlar:** Geliştirme, hata ayıklama ve dokümantasyon/rapor düzenleme süreçlerinde yapay zekâ destekli araçlardan yararlanılmıştır; metrikler uydurulmadan kayıtlı çıktılara göre raporlanmıştır.
