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
