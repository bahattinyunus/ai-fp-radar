# AGENTS.md — ai-fp-radar

Bu repoda çalışan her AI ajanı ve katkıcı şu kurallara uyar:

1. Fiyat, kota, son tarih veya gizlilik maddesi güncellerken **resmî kaynak URL'si** ve `checked_at` (`YYYY-MM-DD`) ekle.
2. Token fiyatını tek başına "F/P lideri" ilan etme; varsa **Görev Başına Maliyet ($/task)** ve **Kalite Puanı** ile birlikte yaz.
3. Türkiye'ye özel kanalları (`Web USD + %20 KDV` vs `App Store TL` vs `Doğrudan TL`) ayrı sütunlarda tut; kur tarihini belirt.
4. Kapanmış veya yalnız ABD'ye açık öğrenci kampanyalarını silme — `Kapanmış / Tuzak` bölümüne (`expired_or_trap_deals`) taşı.
5. Gizlilik değerlendirmelerinde yargı bölgesi, disk KV cache, eğitim varsayılanı ve ZDR istisnalarını (Safety Retention, CSAM taraması, eklentiler) açıkça ayırt et.
6. Gri pazar / paylaşımlı hesap / yetkisiz proxy satıcılarını **asla** önerme.
