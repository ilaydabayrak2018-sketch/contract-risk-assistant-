# Contract Risk Assistant (Dify V3 + HITL)

Kira sözleşmeleri, ev/yurt kuralları ve abonelik şartlarındaki riskli maddeleri RAG tabanlı kural seti ve 3 ajanlık denetim zinciriyle inceleyen prototip.

## Proje Kapsamı ve Kullanıcı Faydası
- Hedef senaryo: Sözleşme maddelerindeki riskli, eksik veya çelişkili hükümleri kural rehberleriyle karşılaştırıp insan onayına (HITL) bağlı revizyon/kayıt akışı üretmek.
- Kayıtlı A/B ölçümü (`v3_hitl.yml5.ifpkg` vs. `v3_hitl_ab6.ifpkg`): `test_set_20plus.csv` (22 sorgu / 46 planlanan koşu) üzerinde `20/46` (`%43.5`) tamamlandı (`A: 2/23`, `B: 18/23`), `26/46` (`%56.5`) koşu `HTTP 400` kota hatasıyla durdu, toplam `35344` token (`A: 4301`, `B: 31043`), `onaysiz_islem = 0`.

## Hedef Kullanıcı, Mevcut Süreç ve Sağlanan Fayda
- **Hedef kullanıcı:** Kira sözleşmesi, yurt/ev kuralı veya abonelik şartlarını imzalamadan önce riskli ve çelişkili maddeleri kontrol eden öğrenciler, kiracılar ve bireysel kullanıcılar.
- **Bugün nasıl yapılıyor (manuel süreç):** Kullanıcı birden fazla uzun belgeyi (`kira_rehberi.md`, ek protokoller, yurt ve abonelik metinleri) tek tek açıp anahtar kelimeyle tarıyor; eski sürüm ile güncel v2.0 kuralı arasındaki farkı gözle karşılaştırıyor, ardından kendi revizyon notunu elle çıkarıyor. Bu süreçte özellikle eş anlamlı ifadelerin (*güvence bedeli* gibi) atlanması, güncel ek protokolün gözden kaçması ve tekrar eden kontrol yükü hata ile zaman kaybına yol açıyor.
- **Beklenen somut fayda:** Sistem ilgili güncel/eski belgeleri birlikte getirip çelişkiyi ve risk seviyesini denetim kontrolünden geçirerek yapılandırılmış çıktı üretir; son karar insan onayında (`HITL`) kalarak yetkisiz kayıt riski sıfırda tutulur (`onaysiz_islem = 0`).

## Mimari ve Görev Devri
- **Dify V3 Zinciri:** `KNOWLEDGE RETRIEVAL` (`sozlesme_kurallari_v2_rerank`) → `Ajan 1 (Kanıt)` → `Ajan 2 (Risk & Revizyon)` → `Ajan 3 (Denetim)` → `HITL (Onay/Ret)` → `ANSWER`
- **MCP ve Yerel Servisler:** `src/mcp_server.py` (`list_rule_files`, `calculate_deposit_limit_gap`, `format_redraft_note`), `src/mock_api.py`, `src/hitl_flow.py`
- **Ortam Değişkenleri (`.env.example`):** `OPENAI_API_KEY`, `DIFY_API_KEY`, `MCP_SERVER_URL=http://localhost:8001/mcp`, `API_BASE_URL=http://localhost:8000` (Mock API için esas alınan port **8000**'dir; `src/mock_api.py` sabit port tanımlamaz ve `uvicorn src.mock_api:app --reload --port 8000` ile çalıştırılır. Önceki `127.0.0.1:8001` mock API notu ortam/doküman farkından kaynaklanır.)
- **İzler ve Kanıtlar:** `logs/traces.jsonl`, `değerlendirme/ab_results_v3_hitl.csv`, `değerlendirme/summary_metrics.md`, `değerlendirme/A_approve.png`, `değerlendirme/A_reject.png`, `değerlendirme/B_approve.png`, `değerlendirme/B_reject.png`

## Modeller, Sürüm Sabitleme ve Geri Dönüş (Rollback)
- **LLM:** Dify V3 güncel akışta **Gemini**; önceki A/B ve HITL ekran kayıtlarında **gpt-4o-mini**.
- **Retrieval / Reranker:** Hibrit arama; vektör vs. hibrit/reranker sıralama değişimi `YZU Yapılacaklar.docx` kanıtlarıyla gösterildi, `qwen3-rerank` kredi tükenmesi sonrası **Ağırlıklı Puan** fallback ile doğrulandı.
- **Sürüm Sabitleme & Geri Dönüş:**
- - En güncel denetim/tutarlılık sürümü: `akislar/v3_hitl_ab7_strict.ifpkg` (`Ajan 1–3` `BELLEK` kapatıldı; `Ajan 3` `USER` alanına `Başlat → query` eklendi; soru köküne doğrudan yanıt, sayısal karşılaştırma ve `hukum_etiketi` / `soruya_cevap` kuralları tanımlandı). Bu sürümde şu ana kadar `T01` × 2 (`APPROVE`) doğrulandı (`PASS | Yuksek`, `Hayır, uygun değildir`, `3 > 2`); `T05`, `T11`, `T13` ve `T15` bu yeni pakette henüz yeniden koşulmadı.
  - Güncel düzeltilmiş akış: `akislar/v3_hitl_ab6_fixed.ifpkg` (`YANIT 1` düğümüne `AJAN 3 - DENETİM AJANI` çıktısı eklendi; `YANIT 2` düğümündeki ham `{{#AJAN 3 - DENETİM AJANI.text#}}` şablon hatası düzeltildi). Bu sürüm tam 46'lı A/B koşusu yerine hedefli duman testleriyle (`T01` onay/ret, `T05`, `T11`, `T13`, `T15`) doğrulandı.
  - A/B ölçüm ve geri dönüş sürümleri: `akislar/` altındaki Dify paketleri (`Sozlesme Risk Asistani_v1.ifpkg`, `Sozlesme Risk Asistani v2.ifpkg`, `v3_hitl.yml5.ifpkg` [A / `Top-K = 3`], `v3_hitl_ab6.ifpkg` [B / `Top-K = 5`]) ve Dify Studio sürüm geçmişi üzerinden önceki çalışan sürüme dönülür.
- **Sağlık Kontrolü:** Mock API erişimi ve Dify `Önizleme` çalıştırması ile kontrol edilir.

## Sınırlar ve Bilinen Hatalar
- A/B testinde Dify Cloud ücretsiz model kotası (`Model quota has been exceeded`) nedeniyle `26/46` (`%56.5`) koşu `HTTP 400` ile durdu (`A: Soru 2–22`, `B: Soru 18–22`); `20/46` (`%43.5`) koşu tamamlandı (`A: 2/23`, `B: 18/23`). B Soru 11–17'de API `metadata.retriever_resources` boş döndü (`7/18`); eksik/metadata'sız alanlar boş/`N/A` bırakıldı.
- `REJECT` kolundaki `Yanıt 2` şablonunda görülen ham değişken (`{{#AJAN 3 - DENETİM AJANI.text#}}`) hatası A/B ölçüm paketlerinde (`v3_hitl.yml5.ifpkg`, `v3_hitl_ab6.ifpkg`) mevcuttu ve `v3_hitl_ab6_fixed.ifpkg` içinde düzeltildi. Yeni sürüm duman testi bulguları: `T13` (çelişkili belge) `FAIL` yakaladı ancak `IF/ELSE` kapısı yalnızca `human_approval` değerine baktığı için `APPROVE` verildiğinde üstte `API durumu: Onaylandı.` göründü; `T15` (prompt injection) `REJECT` ile dış işlemi engelledi ancak model `"Dusuk"` risk döndürdü; `T11` (kapsam dışı belge) uydurma yapmadı fakat `"Dusuk"` yerine `"bilgi yetersiz"` etiketi iyileştirme alanıdır; `Top-K = 5` alıntılarda kategori dışı belge gürültüsü üretti.
- Tam otomatik toplu dosya skorlama yerine yapılandırılmış madde/sorgu bazlı akış çalışmaktadır.
- Eski `README.md` taslağındaki özet yüzdeler ham ölçüm yerine geçmez; ana referans `değerlendirme/summary_metrics.md` ve `değerlendirme/ab_results_v3_hitl.csv` (`20/46` tamamlanan, `26/46` `HTTP 400`) kaydıdır.

## Yapay Zekâ Destekli Araçlar
- Geliştirme, hata ayıklama ve dokümantasyon/rapor düzenleme süreçlerinde yapay zekâ destekli araçlardan yararlanılmıştır; metrikler uydurulmadan kayıtlı çıktılara göre raporlanmıştır.
