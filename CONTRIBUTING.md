# ai-fp-radar'a Katkı Rehberi

Katkıda bulunduğunuz için teşekkürler! Bu repo tamamen açık kaynak, şeffaf ve doğrulanabilir fiyat/gizlilik verilerine dayanır.

## Temel Kurallar (`AGENTS.md`)

Her PR ve veri güncellemesi şu 6 kurala uymalıdır:

1. **Kaynak ve tarih:** Fiyat, kota, son tarih veya gizlilik maddesi eklerken/güncellerken **resmî `source_url`** (`https://...`) ve geçerli **`checked_at` (`YYYY-MM-DD`)** ekleyin.
2. **Token fiyatı tek başına yetmez:** Benchmark verilerinde **Görev Başına Maliyet (`cost_per_task_usd`)** ve **Kalite Puanı (`aa_index`)** birlikte yer alır.
3. **Türkiye kanallarını ayırın:** `Web USD + %20 KDV` ile `App Store / Google One / Resmi TR TL` fiyatlarını `subscriptions.json` içinde ayrı alanlarda ve `local_channel_name` ile belirtin; kur tarihini (`reference_fx.date`) güncel tutun.
4. **Kapanmış kampanyaları silmeyin:** Süresi dolan veya yalnız ABD'ye açık öğrenci kampanyalarını `student_deals.json` içindeki `expired_or_trap_deals` listesine taşıyın.
5. **Gizlilik / ZDR şeffaflığı:** `privacy_matrix.json` içinde yargı bölgesi (`jurisdiction`), `disk_kv_cache`, eğitim varsayılanı (`default_training_or_risk`), `risk_level` (`critical` | `high` | `medium` | `low` | `local`) ve `zdr_exceptions` alanlarını açıkça doldurun.
6. **Gri pazar yasağı:** Paylaşımlı hesap, yetkisiz proxy veya gri pazar satıcılarını **asla** önermeyin.

## Yerel Geliştirme ve Doğrulama

Değişiklik yaptıktan sonra PR açmadan önce aşağıdaki komutların hatasız geçtiğinden emin olun:

```bash
# 1. Veri şema ve AGENTS.md doğrulaması
python scripts/validate_data.py

# 2. Son tarih raporu ve interaktif pano paketini yenile
python scripts/check_deadlines.py
python scripts/build_dashboard_data.py

# 3. Dashboard bundle senkronizasyon kontrolü
python scripts/validate_data.py --check-bundle

# 4. Frontend sözdizimi kontrolü (Node yüklüyse)
node --check docs/app.js

# 5. Birim testler
python -m unittest discover -s tests -v
```

## PR Kontrol Listesi

- [ ] Tüm yeni/değişen kayıtlarda resmî `source_url` ve `checked_at` var.
- [ ] Tahmini veya uydurma fiyat/kota yok.
- [ ] `docs/data/radar-bundle.json` ve `docs/data/radar-bundle.js` yeniden üretildi.
- [ ] `validate_data.py --check-bundle` ve birim testler geçti.
- [ ] `node --check docs/app.js` hatasız tamamlandı.
