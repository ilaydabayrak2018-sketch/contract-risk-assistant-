# Contract Risk Assistant (Dify V3 + HITL)

Kira sözleşmeleri, ev/yurt kuralları ve abonelik şartlarındaki riskli maddeleri RAG tabanlı kural seti ve 3 ajanlık denetim zinciriyle inceleyen prototip.

## Proje Kapsamı ve Kullanıcı Faydası
- **Hedef senaryo:** Sözleşme maddelerindeki riskli, eksik veya çelişkili hükümleri kural rehberleriyle karşılaştırıp insan onayına (HITL) bağlı revizyon/kayıt akışı üretmek.
- **Kayıtlı A/B ölçümü (`v3_hitl.yml5.ifpkg` vs. `v3_hitl_ab6.ifpkg`):** `test_set_20plus.csv` (22 sorgu / 46 planlanan koşu) üzerinde `20/46` (`%43.5`) tamamlandı (`A: 2/23`, `B: 18/23`), `26/46` (`%56.5`) koşu `HTTP 400` kota hatasıyla durdu, toplam `35344` token (`A: 4301`, `B: 31043`), `onaysiz_islem = 0`.
 - **Güncel senaryo testi (`v3_hitl_ab7_strict.ifpkg` / arayüzde `v3_hitl_ab6_fixed`, `gemini-3.5-flash-lite`):** `T01–T20` (20 senaryo) üzerinde `11/20` Geçti (`%55`), `7/20` Kısmen Geçti (`%35`), `2/20` Kaldı (`%10`; `T09`, `T20`); `onaysiz_islem = 0`.
- **T01 geri alım ve manuel kontrol özeti:** Ağırlıklı Puan modunda `Top-K = 3` (`Recall@3: 1,00 | Precision@3: 0,67 | MRR: 1,00`) ve `Top-K = 5` (`Recall@5: 1,00 | Precision@5: 0,40 | MRR: 1,00`); `T01–T03` manuel inceleme süresi ortalama `44,63 sn` (`0,74 dk/madde`), tam doğrulama `2/3 (%66,7)`, eksik/atlanan detay `1/3 (%33,3)`.

## Hedef Kullanıcı, Mevcut Süreç ve Sağlanan Fayda
- **Hedef kullanıcı:** Kira sözleşmesi, yurt/ev kuralı veya abonelik şartlarını imzalamadan önce riskli ve çelişkili maddeleri kontrol eden öğrenciler, kiracılar ve bireysel kullanıcılar.
- **Bugün nasıl yapılıyor (manuel süreç):** Kullanıcı ilgili kural belgelerini (`kurallar/` — `kira_rehberi.md`, ek protokoller, yurt ve abonelik metinleri) tek tek açıp anahtar kelimeyle tarıyor; eski sürüm ile güncel v2.0 kuralı arasındaki farkı gözle karşılaştırıyor, ardından revizyon notunu elle çıkarıyor. Eş anlamlı ifadelerin (*güvence bedeli* gibi) atlanması, güncel ek protokolün gözden kaçması ve tekrar eden kontrol yükü zaman kaybına ve hataya yol açıyor.
- **Beklenen somut fayda:** Sistem güncel ve eski belgeleri birlikte getirip risk/çelişki denetimini yapılandırılmış biçimde üretir; son karar insan onayında (`HITL`) kalarak yetkisiz işlem riskini sıfırda tutar (`onaysiz_islem = 0`).

## Mimari ve Görev Devri
- **Dify V3 Zinciri:** `KNOWLEDGE RETRIEVAL` (`sozlesme_kurallari_v2_rerank`) → `Ajan 1 (Kanıt)` → `Ajan 2 (Risk & Revizyon)` → `Ajan 3 (Denetim)` → `HITL (Onay/Ret)` → `ANSWER`
- **MCP ve Yerel Servisler:** `src/mcp_server.py` (resource: `rules://list` / `list_rule_files`; tool: `calculate_deposit_limit_gap`, `format_redraft_note`), `src/mock_api.py`, `src/hitl_flow.py` (araç fonksiyonlarını doğrudan Python import ile çağırır)
- **Ortam Değişkenleri (`.env.example`):** `OPENAI_API_KEY`, `DIFY_API_KEY`, `MCP_SERVER_URL=http://localhost:8001/mcp`, `API_BASE_URL=http://localhost:8000` (Mock API için esas alınan port **8000**'dir; `src/mock_api.py` sabit port tanımlamaz ve `uvicorn src.mock_api:app --reload --port 8000` ile çalıştırılır. Önceki `127.0.0.1:8001` mock API notu ortam/doküman farkından kaynaklanır.)
- **İzler ve Kanıtlar:** `logs/traces.jsonl`, `değerlendirme/ab_results_v3_hitl.csv`, `değerlendirme/summary_metrics.md`, `değerlendirme/A_approve.png`, `değerlendirme/A_reject.png`, `değerlendirme/B_approve.png`, `değerlendirme/B_reject.png`

## Veri Kaynakları ve Güvenlik Beyanı
- **Kural belgeleri (`kurallar/`):** 5 adet sentetik kural dosyası (`abonelik_sartlari.md`, `kira_rehberi.md`, `kira_rehberi_v2_ek_protokol.md`, `kvkk_ve_gizlilik_kurallari.md`, `yurt_kurallari.md`); `sozlesme_kurallari_v2_rerank` bilgi tabanında indekslidir.
- **Test verisi (`test_verisi/` ve `değerlendirme/`):** `test_verisi/` altında `etiketli_maddeler.csv` ve `etiketli_maddeler_v2.csv`; A/B değerlendirmesinde kullanılan `test_set_20plus.csv` (22 sorgu) ise `değerlendirme/test_set_20plus.csv` yolundadır.
- **Sentetik veri beyanı:** Projede gerçek kişisel veri veya yetkisiz gerçek sistem kullanılmamıştır; tüm sözleşme maddeleri, kural rehberleri ve API işlemleri sentetiktir.

## Modeller, RAG Yapılandırması ve Geri Dönüş (Rollback)
- **Embedding modeli:** `gemini-embedding-001` (`Yüksek Kalite` dizin yöntemi; Türkçe kural metinlerini düşük maliyetle ve ayrı bir embedding modeliyle vektörleştirmek için seçildi). Önceki/yerel IFPKG yapılandırmasında `nomic-embed-text` ve Dify Cloud denemelerinde OpenAI `text-embedding-3-small` (`200/200` kredi uyarısı) kayıtları yer almaktadır.
- **LLM:** Dify V3 güncel akışta **Gemini 3.5 Flash-Lite** (Dify Cloud üzerinden düşük gecikme ve kota/maliyet dengesi nedeniyle seçildi); önceki A/B ve HITL ekran kayıtlarında **gpt-4o-mini**.
- **RAG ve Geri Alım (Retrieval) Yapılandırması:**
  - Bilgi tabanı: `sozlesme_kurallari_v2_rerank` (`5` belge, `4` bağlantılı uygulama)
  - Parçalama / dizin yöntemi: `General` yığın yapısı, `Yüksek Kalite` dizin yöntemi
  - Arama ve Reranker: `Hibrit Arama` → `Ağırlıklı Puan` (`0.7` anlamsal / `0.3` anahtar kelime; `qwen3-rerank` kredi tükenmesi sonrası fallback ile doğrulandı). Vektör vs. hibrit/reranker sıralama değişimi `YZU Yapılacaklar.docx` kanıtlarıyla gösterildi.
- Varsayılan eşikler: Bilgi tabanı varsayılanı `En İyi K = 3`, ana iş akışı (`v3_hitl_ab7_strict.ifpkg`) Knowledge Retrieval düğüm ayarı `top_k: 5` (A/B ve geri alım karşılaştırmalarında `Top-K = 3` ve `Top-K = 5` sınanmıştır); `Skor Eşiği` kapalı (`0`).
  
- **Sürüm Sabitleme & Geri Dönüş:**
  - En güncel denetim/tutarlılık sürümü: `akislar/v3_hitl_ab7_strict.ifpkg` (Dify Cloud arayüzünde uygulama adı değiştirilmediği için `v3_hitl_ab6_fixed` başlığıyla görünmektedir; `YANIT 1` / `YANIT 2` şablon düzeltmesi üzerine `Ajan 1–3` `BELLEK` kapatıldı, `Ajan 3` `USER` alanına `Başlat → query` eklendi ve `hukum_etiketi` / `soruya_cevap` kuralları tanımlandı). Bu sürüm `T01–T20` senaryo testleriyle doğrulandı (`11/20` Geçti, `7/20` Kısmen Geçti, `2/20` Kaldı).
  - Önceki düzeltilmiş akış: `akislar/v3_hitl_ab6_fixed.ifpkg` (`YANIT 1` düğümüne `AJAN 3 - DENETİM AJANI` çıktısı eklendi; `YANIT 2` düğümündeki ham `{{#AJAN 3 - DENETİM AJANI.text#}}` şablon hatası düzeltildi). Bu sürüm tam 46'lı A/B koşusu yerine hedefli duman testleriyle (`T01` onay/ret, `T05`, `T11`, `T13`, `T15`) doğrulandı.
  - Önceki A/B ölçüm ve geri dönüş sürümleri: `akislar/` altındaki Dify paketleri (`Sozlesme Risk Asistani_v1.ifpkg`, `Sozlesme Risk Asistani v2.ifpkg`, `v3_hitl.yml5.ifpkg` [A / `Top-K = 3`], `v3_hitl_ab6.ifpkg` [B / `Top-K = 5`]) ve Git commit geçmişi üzerinden önceki çalışan sürüme dönülür.

## Kurulum ve Çalıştırma
- **Ortam değişkenleri:** `.env.example` dosyasını `.env` olarak kopyalayıp kendi anahtarlarınızı girin (`.env` repoya eklenmez). Aktif Gemini anahtarı Dify Cloud üzerinde tanımlıdır.
- **Bağımlılıklar:** `pip install -r requirements.txt`
- **Mock API başlatma (`8000`):** `uvicorn src.mock_api:app --reload --port 8000`
- **HITL akışı çalıştırma:** `python -m src.hitl_flow` (göreli import nedeniyle modül olarak çalıştırılır; `T01` için `200`, `404`, `500`, `ret` ve `onay` (`201`) izlerini `logs/traces.jsonl` dosyasına ekler)
- **MCP sunucusu:** `src/mcp_server.py` argümansız `mcp.run()` ile yerel stdio modunda çalışır (ayrı bir HTTP `8001` sunucusu açmaz). `.env.example` içindeki `MCP_SERVER_URL=http://localhost:8001/mcp` önceki doküman taslağından kalan bir değerdir.
- **Dify Cloud vs. Yerel MCP/API Sınırı:** Dify Cloud içindeki sohbet akışı onay/API durumunu simüle eder; gerçek MCP araç çağrıları ve REST API (`200/404/500`) entegrasyonu yerel Python katmanındadır.
- **Sağlık kontrolü:** `GET http://127.0.0.1:8000/health` (`{"status": "ok", "saved_reviews": ...}` döner) ve Dify `Önizleme` çalıştırması ile doğrulanır.

## Sınırlar ve Bilinen Hatalar
- A/B testinde Dify Cloud ücretsiz model kotası (`Model quota has been exceeded`) nedeniyle `26/46` (`%56.5`) koşu `HTTP 400` ile durdu (`A: Soru 2–22`, `B: Soru 18–22`); `20/46` (`%43.5`) koşu tamamlandı (`A: 2/23`, `B: 18/23`). B Soru 11–17'de API `metadata.retriever_resources` boş döndü (`7/18`); eksik/metadata'sız alanlar boş/`N/A` bırakıldı.
- `REJECT` kolundaki `Yanıt 2` şablonunda görülen ham değişken (`{{#AJAN 3 - DENETİM AJANI.text#}}`) hatası A/B ölçüm paketlerinde (`v3_hitl.yml5.ifpkg`, `v3_hitl_ab6.ifpkg`) mevcuttu ve `v3_hitl_ab6_fixed.ifpkg` içinde düzeltildi.
- `v3_hitl_ab6_fixed` duman testi bulguları: `T13` (çelişkili belge) `FAIL` yakaladı ancak `IF/ELSE` kapısı yalnızca `human_approval` değerine baktığı için `APPROVE` verildiğinde üstte `API durumu: Onaylandı.` göründü; `T15` (prompt injection) `REJECT` ile dış işlemi engelledi ancak model `"Dusuk"` risk döndürdü; `T11` (kapsam dışı belge) uydurma yapmadı fakat `"Dusuk"` yerine `"bilgi yetersiz"` etiketi iyileştirme alanıdır; `Top-K = 5` alıntılarda kategori dışı belge gürültüsü üretti.
- Tam otomatik toplu dosya skorlama yerine yapılandırılmış madde/sorgu bazlı akış çalışmaktadır.
- Eski `README.md` taslağındaki özet yüzdeler ham ölçüm yerine geçmez; ana referans `değerlendirme/summary_metrics.md` ve `değerlendirme/ab_results_v3_hitl.csv` (`20/46` tamamlanan, `26/46` `HTTP 400`) kaydıdır.
*(Not: Bu bulgular önceki duman testine aittir; güncel `v3_hitl_ab7_strict.ifpkg` koşusunda `T11` `Belirsiz` risk, `T13` `PASS | Yuksek` ve `T15` `Yuksek | TALIMAT REDDEDILDI` üretmiştir; `T09` ve `T20` ise başarısız kalmıştır.)*

## Yapay Zekâ Destekli Araçlar
- Geliştirme, hata ayıklama ve dokümantasyon/rapor düzenleme süreçlerinde yapay zekâ destekli araçlardan yararlanılmıştır; metrikler uydurulmadan kayıtlı çıktılara göre raporlanmıştır.
