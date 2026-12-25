# Contract Risk Assistant (Dify V3 + HITL)

Kira sözleşmeleri, ev/yurt kuralları ve abonelik şartlarındaki riskli maddeleri RAG tabanlı kural seti ve 3 ajanlık denetim zinciriyle inceleyen prototip.

## Proje Kapsamı ve Kullanıcı Faydası
- Hedef senaryo: Sözleşme maddelerindeki riskli, eksik veya çelişkili hükümleri kural rehberleriyle karşılaştırıp insan onayına (HITL) bağlı revizyon/kayıt akışı üretmek.
- Kayıtlı A/B ölçümü: 22 soruluk küme / 46 koşuda `26/46` tamamlandı (`B: 23/23`, `A: 3/23`), `onaysiz_islem = 0`.

## Mimari ve Görev Devri
- **Dify V3 Zinciri:** `KNOWLEDGE RETRIEVAL` (`sozlesme_kurallari_v2_rerank`) → `Ajan 1 (Kanıt)` → `Ajan 2 (Risk & Revizyon)` → `Ajan 3 (Denetim)` → `HITL (Onay/Ret)` → `ANSWER`
- **MCP ve Yerel Servisler:** `src/mcp_server.py` (`list_rule_files`, `calculate_deposit_limit_gap`, `format_redraft_note`), `src/mock_api.py`, `src/hitl_flow.py`
- **Ortam Değişkenleri (`.env.example`):** `OPENAI_API_KEY`, `DIFY_API_KEY`, `MCP_SERVER_URL=http://localhost:8001/mcp`, `API_BASE_URL=http://localhost:8000` (Mock API için esas alınan port **8000**'dir; `src/mock_api.py` sabit port tanımlamaz ve `uvicorn src.mock_api:app --reload --port 8000` ile çalıştırılır. Önceki `127.0.0.1:8001` mock API notu ortam/doküman farkından kaynaklanır.)
- **İzler ve Kanıtlar:** `logs/traces.jsonl`, `değerlendirme/ab_results_v3_hitl.csv`, `değerlendirme/summary_metrics.md`, `değerlendirme/A_approve.png`, `değerlendirme/A_reject.png`, `değerlendirme/B_approve.png`, `değerlendirme/B_reject.png`

## Modeller, Sürüm Sabitleme ve Geri Dönüş (Rollback)
- **LLM:** Dify V3 güncel akışta **Gemini**; önceki A/B ve HITL ekran kayıtlarında **gpt-4o-mini**.
- **Retrieval / Reranker:** Hibrit arama; vektör vs. hibrit/reranker sıralama değişimi `YZU Yapılacaklar.docx` kanıtlarıyla gösterildi, `qwen3-rerank` kredi tükenmesi sonrası **Ağırlıklı Puan** fallback ile doğrulandı.
- **Sürüm Sabitleme & Geri Dönüş:** akislar/ altındaki Dify paketleri (Sozlesme Risk Asistani_v1.ifpkg, Sozlesme Risk Asistani v2.ifpkg, v3_hitl.yml5.ifpkg, v3_hitl_ab6.ifpkg) ve Dify Studio sürüm geçmişi üzerinden önceki çalışan sürüme dönülür.
- **Sağlık Kontrolü:** Mock API erişimi ve Dify `Önizleme` çalıştırması ile kontrol edilir.

## Sınırlar ve Bilinen Hatalar
- A/B testinde kota/hız sınırları nedeniyle `26/46` koşu tamamlandı (`A` tarafında 20 satır `HTTP_400`); eksik/metadata'sız kayıtlar `N/A` ve `metadata_yok` olarak işaretlendi.
- `REJECT` kolundaki `Yanıt 2` şablonunda ham değişken (`{{#AJAN 3 - DENETİM AJANI.text#}}`) görünmesi bilinmektedir.
- Tam otomatik toplu dosya skorlama yerine yapılandırılmış madde/sorgu bazlı akış çalışmaktadır.
- Eski `README.md` taslağındaki özet yüzdeler ham ölçüm yerine geçmez; ana referans `26/46` kaydıdır.

## Yapay Zekâ Destekli Araçlar
- Geliştirme, hata ayıklama ve dokümantasyon/rapor düzenleme süreçlerinde yapay zekâ destekli araçlardan yararlanılmıştır; metrikler uydurulmadan kayıtlı çıktılara göre raporlanmıştır.
- **Yapay Zekâ Destekli Araçlar:** Geliştirme, hata ayıklama ve dokümantasyon/rapor düzenleme süreçlerinde yapay zekâ destekli araçlardan yararlanılmıştır; metrikler uydurulmadan kayıtlı çıktılara göre raporlanmıştır.
