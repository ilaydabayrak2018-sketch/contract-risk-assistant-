# Contract Risk Assistant (Başlangıç Paketi)
- `kurallar/`: `.md` formatında kural rehberleri (PDF yok).
- `test_verisi/etiketli_maddeler.csv`: Precision/Recall ölçümü için 10 etiketli örnek madde.
- `akislar/ornek_cikti_semasi.json`: Ajan çıktısı için JSON sözleşmesi.
- `akislar/Sozlesme Risk Asistani_v1.ifpkg` : Dify v1
## Test Veri Setleri
- `test_verisi/etiketli_maddeler.csv`: v1 başlangıç (baseline) referansı için 10 maddelik ilk test kümesi (geri dönüş ve karşılaştırma güvenliği için korunur).
- `test_verisi/etiketli_maddeler_v2.csv`: v2 kapsamlı değerlendirme kümesi (25 etiketli senaryo; sürüm çelişkisi, eksik bilgi, API hataları, insan onayı/reddi ve prompt injection dahil).
