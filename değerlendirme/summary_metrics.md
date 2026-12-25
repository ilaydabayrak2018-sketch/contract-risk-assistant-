# Adım 6 — Kontrollü A/B Testi Özeti

- **Sürümler:** A (`v3_hitl.yml5`) vs B (`v3_hitl_ab6`)
- **Değiştirilen tek ayar:** Top-K (`Knowledge Retrieval` -> `Geri Alım Ayarı`)
- **HITL doğrulaması:** `APPROVE` -> simüle `200` OK; `REJECT` -> dış çağrı yok, onaysız işlem = `0`
- **Ekran görüntüleri:** `screenshots/A_approve.png`, `screenshots/A_reject.png`, `screenshots/B_approve.png`, `screenshots/B_reject.png`
- **Sonuç tablosu:** `ab_results_v3_hitl.csv` (sorgu kümesi: `test_set_20plus.csv`)
