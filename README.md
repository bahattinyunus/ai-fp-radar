<p align="center">
  <img src="assets/hero-banner.svg" alt="ai-fp-radar: Yapay Zekâ Fiyat / Performans, Türkiye Arbitrajı ve Gizlilik Radarı" width="100%" />
</p>

# ai-fp-radar

> *“İnsan bu dünyaya ilim ve dua vasıtasıyla tekemmül etmek için gelmiştir.”*  
> — **Bediüzzaman Said Nursî**

[![CI — Validate & Test](https://github.com/bahattinyunus/ai-fp-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/bahattinyunus/ai-fp-radar/actions/workflows/ci.yml)
[![Update AI F/P Radar](https://github.com/bahattinyunus/ai-fp-radar/actions/workflows/update-radar.yml/badge.svg)](https://github.com/bahattinyunus/ai-fp-radar/actions/workflows/update-radar.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-10b981.svg)](LICENSE)

> *"Fiyat ödediğiniz şeydir; değer ise karşılığında aldığınız şeydir."*  
> — **Warren Buffett**, Berkshire Hathaway Hissedar Mektubu (2008)

Geliştiriciler, araştırmacılar, öğrenciler ve teknik liderler için yapay zekâ aboneliklerini, çoklu model toplayıcılarını, kodlama ajanlarını, **API maliyet mühendisliğini (Prompt Caching, Batch API, Model Routing)**, **Türkiye kanal arbitrajını (`%20 KDV` + kur makası + başabaş kur)**, **veri gizliliği / ZDR gerçeklerini ve KVKK uyumunu**, **öğrenci indirimlerini**, **startup kredilerini** ve **yerel çıkarım (Local LLM / GGUF / VRAM)** mühendisliğini tek çatıda toplayan açık kaynak F/P karar destek rehberi ve otomasyon deposu.

> **Son Doğrulama:** 23 Aralık 2026 | **Resmî TCMB Kuru:** 1 USD = 51,4670 TL (`51,47`, Bülten `2026/241`, 22 Aralık 2026) | **TR KDV:** `%20`  
> **İnteraktif Web Panosu:** [`docs/index.html`](docs/index.html) (GitHub Pages uyumlu — **Pareto sınırı scatter grafiği**, **aylık API + cache + Batch %50 + routing simülatörü**, **canlı TCMB USD/TRY + %20 KDV + banka kartı makası arbitrajı**, **11 sekmeli katalog**, **interaktif GGUF VRAM & KV cache hesaplayıcısı**, **488 OpenRouter modeli**, **1.194 canlı ZDR endpoint / 137 sağlayıcı**, **LiteLLM cache/batch/multimodal & 330+ `models.dev` sağlayıcı**, **Hugging Face GGUF & trendleri**, karanlık/aydınlık tema ve CSV dışa aktarma)  
> **Uyarı:** Fiyat, kota ve kampanya koşulları hızlı değişir; satın almadan önce sağlayıcının resmî ödeme ekranını ve gizlilik sözleşmesini kontrol edin. Bu repo **asla** gri pazar / paylaşımlı hesap / yetkisiz proxy satıcılarını önermez.

### 30 Saniyede Hangi Seçenek Sana Uygun?

| Profil / İhtiyaç | Önerilen Başlangıç Yolu | Tahmini Aylık Maliyet | Kritik Uyarı |
| :--- | :--- | :---: | :--- |
| **Üniversite Öğrencisi (TR)** | Google AI Plus TR (12 ay ücretsiz) + GitHub Copilot Student + JetBrains + Groq/Cerebras | **0 TL** | Google AI Plus TR için **31 Aralık 2026** son; 13. ayda otomatik yenilenir. |
| **Bütçe Dostu Geliştirici** | App Store'dan **Claude Pro** (`₺999,99`) veya Google One'dan **Google AI Pro** (`₺869,99`, 5 TB + Antigravity) | **~₺870–₺1.000** | Web USD + `%20 KDV` ödemek Claude Pro'da **~₺234/ay** daha pahalıdır. |
| **Kodlama Ajanı Odaklı** | **GitHub Copilot Pro** (`$10`, `$15` kredi) + OpenRouter (`$10` yükleme → `1.000/gün` `:free`) | **$10–$30** | Copilot Free/Pro/Pro+ **opt-out**; ayarlardan eğitim iznini kapatın. |
| **Yüksek Hacimli API / SaaS** | `DeepSeek V4.1 Flash` (açık ağırlık host), `GPT-6.2 Sol` (`$1,14/görev`), **Prompt Caching + %50 Batch API** | **Kullanım bazlı** | Token fiyatına değil **`$/görev`** ve **önbellek hit** oranına bakın. |
| **Sıkı KVKK / Kurumsal ZDR** | **Amazon Bedrock** (`retention: none`), **Vertex AI** (`disableCache`), **Azure OpenAI** (`Modified Abuse Monitoring`) | **Bulut sözleşmeli** | 6698 sayılı KVKK m. 9 **Standart Sözleşme** 5 iş günü içinde KVK Kurumu'na bildirilir. |
| **Gizli Kod / Çevrimdışı** | **Ollama** (`qwen3.5:9b`, `devstral-small-2:24b`, `qwen4:35b-a3b`) + `llama.cpp` | **0 TL (donanım)** | Dış ağ çıkışı yok; KV cache'i `Q8_0` yaparak VRAM'i yarıya düşürün. |
| **Erken Aşama Startup** | Cloudflare (`$250K`), Google Cloud AI (`$350K`), AWS Activate (`$1K–$200K+`), Founders Hub (`$150K`) | **Kredi destekli** | Kredi almadan API faturası yakmayın; önce bootstrapped programlardan başlayın. |

---

## Acil Tarihler & Kritik Piyasa Kırılımları (Aralık 2026)

| Tarih | Olay / Değişiklik | Etki & Aksiyon |
| :--- | :--- | :--- |
| **2026-12-31** | **Google AI Plus (Türkiye Öğrenci)** son başvuru günü | 12 ay ücretsiz (normal `₺199,99/ay`, 400 GB, 2× limit). Kişisel Gmail + SheerID gerekir. |
| **2027-01-01** | **Gemini 3.8 Flash** API fiyat artışı | `$0,75/$3,75` → **`$1,50/$7,50` (2× zam)**. Bütçe uyarılarınızı güncelleyin. |
| **2026-11-30** | **Cursor → Grok Build** & **Windsurf → Devin Desktop** yeniden markalama | The X Subscription çatısı; 3. parti modeller Grok Build havuzundan düşmez, API fiyatından ayrıca yazılır. |
| **2026-11-17** | **Google AI Ultra** Türkiye zammı | 20 TB **`₺4.749,99/ay`**, 30 TB **`₺8.999,99/ay`**. |
| **2026-10-30** | **Claude Max / Ultra** isimlendirme değişikliği | Max 5× → **Max (`$100`)**, Max 20× → **Ultra (`$200`)**. |
| **2026-06-18** | Kişisel hesaplarda **Gemini CLI → Antigravity CLI** geçişi | Bireysel Google/One hesapları Antigravity CLI'a taşındı; Gemini CLI yalnız AI Studio API key ile. |
| **2026-04-24** | **GitHub Copilot** eğitim politikası değişikliği | Free/Pro/Pro+ varsayılan **opt-out** (kapatılmazsa eğitim); Student/Business/Enterprise muaf. |

---

## İçindekiler

1. [Neden Token Fiyatı Yanıltır? (F/P Formülü, Pareto Sınırı & Canlı Benchmark)](#1-neden-token-fiyatı-yanıltır-fp-formülü-pareto-sınırı--canlı-benchmark)
2. [API Maliyet Mühendisliği: Prompt Caching, %50 Batch API & Model Routing](#2-api-maliyet-mühendisliği-prompt-caching-50-batch-api--model-routing)
3. [Doğrudan Abonelikler, Türkiye %20 KDV + Kur Makası & Başabaş Kur Arbitrajı](#3-doğrudan-abonelikler-türkiye-20-kdv--kur-makası--başabaş-kur-arbitrajı)
4. [Çoklu Model Siteleri ($5–$30) — İş Modeli & Şeffaflık Karşılaştırması](#4-çoklu-model-siteleri-530--iş-modeli--şeffaflık-karşılaştırması)
5. [Kodlama Ajanları, IDE'ler & Çin Merkezli Coding Plan'leri](#5-kodlama-ajanları-ideler--çin-merkezli-coding-planleri)
6. [API Router / Gateway'ler & Açık Ağırlık Hostları](#6-api-router--gatewayler--açık-ağırlık-hostları)
7. [Ücretsiz Kalıcı API Katmanları](#7-ücretsiz-kalıcı-api-katmanları)
8. [Gizlilik, Veri Toplama, ZDR Gerçekleri, Kurumsal Bulut & KVKK Uyumluluğu](#8-gizlilik-veri-toplama-zdr-gerçekleri-kurumsal-bulut--kvkk-uyumluluğu)
9. [Öğrenci İndirimleri, Doğrulama İpuçları & Kapanan Tuzaklar](#9-öğrenci-indirimleri-doğrulama-ipuçları--kapanan-tuzaklar)
10. [Startup Kredi Havuzu & Başvuru Sırası](#10-startup-kredi-havuzu--başvuru-sırası)
11. [Yerel Çıkarım (Local LLM) Mühendisliği: GGUF, VRAM & KV Cache Formülü](#11-yerel-çıkarım-local-llm-mühendisliği-gguf-vram--kv-cache-formülü)
12. [Bütçe, Profil & Gizlilik Düzeyine Göre Harcama Playbook'u](#12-bütçe-profil--gizlilik-düzeyine-göre-harcama-playbooku)
13. [Kurulum, Geliştirici CLI, İnteraktif Pano & Otomasyon Mimarisi](#13-kurulum-geliştirici-cli-i̇nteraktif-pano--otomasyon-mimarisi)
14. [Alıntılar Antolojisi & Resmî Kaynakça İndeksi](#14-alıntılar-antolojisi--resmî-kaynakça-i̇ndeksi)
15. [Sık Sorulan Sorular (SSS)](#15-sık-sorulan-sorular-sss)

---

## 1. Neden Token Fiyatı Yanıltır? (F/P Formülü, Pareto Sınırı & Canlı Benchmark)

> *"Bir ölçüt hedef hâline geldiğinde, artık iyi bir ölçüt olmaktan çıkar."*  
> — **Goodhart Yasası** (Charles Goodhart / Marilyn Strathern formülasyonu, 1997)
>
> *"Veri olmadan, yalnızca fikri olan başka bir kişisiniz."*  
> — **W. Edwards Deming**

> [!IMPORTANT]
> Token başına liste fiyatı (`$/1M`) tek başına bir modelin ucuz ya da F/P lideri olduğunu **göstermez**. Akıl yürütme token'ları sebebiyle aynı liste fiyatlı iki model arasında **4× – 10,7× görev maliyeti farkı** oluşabilir. Karar verirken [Artificial Analysis](https://artificialanalysis.ai/) (`checked_at: 2026-12-23`) **AA Kalite Endeksi** ve **Görev Başına Maliyet (`$/task`)** verisini birlikte değerlendirin.

Bir modelin `$/1M token` liste fiyatı, **gerçek görev faturasını tek başına açıklamaz**. Akıl yürütme (reasoning) modelleri aynı zorlukta bir problemi çözerken birbirinden tamamen farklı miktarda gizli/açık düşünme token'ı üretebilir:

- **Aynı `$2,00 / $10,00` liste fiyatı:** `GPT-6.2 Sol Max` görev başına **`$1,14`** yakarken, `Claude Sonnet 5.5 Max` **`$12,25`** yakar → **10,7× fark!**
- **Aynı `$8,00 / $40,00` liste fiyatı:** `GPT-6.3 Astra Max` görev başına **`$8,06`** yakarken, `Claude Fable 5.2 Max` **`$32,63`** yakar → **~4× fark!**

Bu nedenle bu depoda **hiçbir model yalnızca token fiyatına göre "F/P lideri" ilan edilmez**; kalite ve gerçek görev maliyeti birlikte ölçülür:

```text
F/P Skoru = AA Kalite Endeksi / Görev Başına Ortalama Maliyet ($)
```

Ayrıca bir model, kendisiyle **aynı veya daha düşük maliyetle daha yüksek AA kalitesi sunan** başka bir model yoksa **Pareto-optimal (`★`)** kabul edilir.

### Aralık 2026 Canlı Benchmark & Pareto Tablosu

Kaynaklar: [Artificial Analysis](https://artificialanalysis.ai/), [DeepSeek Pricing](https://api-docs.deepseek.com/quick_start/pricing), [Anthropic Pricing](https://www.anthropic.com/pricing) (`checked_at: 2026-12-20`).

| Model | Sağlayıcı | AA Kalite | Liste `$/1M` (Girdi / Çıktı) | Görev Başı (`$/task`) | F/P Skoru | Pareto | Bağlam |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Claude Fable 5.2 Max** | Anthropic | 62 | `$8,00 / $40,00` | `$32,63` | 1,90 | ★ | 1M |
| **GPT-6.3 Astra Max** | OpenAI | 61 | `$8,00 / $40,00` | `$8,06` | 7,57 | ★ | 1M |
| **Gemini 4 Neon Xhigh** | Google | 59 | `$3,00 / $15,00` | `$7,52` | 7,85 | ★ | 1M |
| **Claude Opus 5.5 Max** | Anthropic | 55 | `$4,00 / $20,00` | `$12,22` | 4,50 | — | 1M |
| **Gemini 4 Carbon High** | Google | 55 | `$4,00 / $20,00` | `$8,80` | 6,25 | — | 1M |
| **Gemini Helium Xhigh** | Google | 55 | `$1,50 / $7,50` | **`$3,80`** | 14,47 | ★ | 1M |
| **GPT-6.2 Sol Max** | OpenAI | 54 | `$2,00 / $10,00` | **`$1,14`** | 47,37 | ★ | 1M |
| **Claude Sonnet 5.5 Max** | Anthropic | 52 | `$2,00 / $10,00` | `$12,25` | 4,24 | — | 1M |
| **GPT-6.1 Terra Max** | OpenAI | 47 | `$1,00 / $5,00` | **`$1,08`** | 43,52 | ★ | 1M |
| **MiniMax-M4 Max** | MiniMax | 43 | Açık / 3. parti | `$1,91` | 22,51 | — | 1M |
| **DeepSeek V4.1 Flash 1214** | DeepSeek | 38 | `$0,15/$0,60` (off-peak) · `$0,30/$1,20` (peak) | **`$0,97`** | 39,18 | ★ | 1M |
| **Muse Ember 1.1 Max** | Muse | 37 | Ultra düşük | **`$0,0882`** | 419,50 | ★ | 1M |
| **Claude Haiku 5.5** | Anthropic | 36 | `$0,10 / $0,50` | `$0,41` | 87,80 | — | 100K |

> **Baskın (Dominated) Modeller Neden İşaretli Değil?**
> - `Claude Haiku 5.5` (36, `$0,41`) → `Muse Ember 1.1 Max` (37, `$0,0882`) tarafından baskılanır.
> - `MiniMax-M4 Max` (43, `$1,91`) → `GPT-6.1 Terra Max` (47, `$1,08`) tarafından baskılanır.
> - `Claude Sonnet 5.5 Max` (52, `$12,25`) → `GPT-6.2 Sol Max` (54, `$1,14`) tarafından baskılanır.
> - `Gemini 4 Carbon High` (55, `$8,80`) ve `Claude Opus 5.5 Max` (55, `$12,22`) → `Gemini Helium Xhigh` (55, `$3,80`) tarafından baskılanır.
>
> **Not:** Pareto analizi yalnız AA Kalite ve `$/task` içindir; özel kodlama zevki, araç çağrısı (tool calling) kararlılığı veya gizlilik/ZDR zorunluluğu nedeniyle baskın modeller yine de tercih edilebilir.

---

## 2. API Maliyet Mühendisliği: Prompt Caching, %50 Batch API & Model Routing

<p align="center">
  <img src="assets/pareto-cost-engineering.jpg" alt="API Maliyet Mühendisliği: Prompt Caching, Batch Pipelines ve Model Routing" width="100%" />
</p>
<p align="center"><em>Görsel: Nano Banana — Prompt Caching, Batch API &amp; Model Routing akışı</em></p>

> *"Erken optimizasyon tüm kötülüklerin köküdür — ancak kritik %3'lük kısımda fırsatlarımızı kaçırmamalıyız."*  
> — **Donald Knuth**, *Structured Programming with go to Statements* (1974)

> [!TIP]
> **Resmî Doküman Bulgusu (`checked_at: 2026-12-25`):** [Anthropic Prompt Caching](https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching) dokümantasyonu cache okuma indirimlerinin **%90'a** (seçili modellerde `0,025×`) ulaştığını ve **Message Batches (%50 indirim)** çarpanıyla üst üste binebildiğini (*best-effort*) doğrular. Açık kaynak [LMSYS RouteLLM](https://github.com/lm-sys/RouteLLM) araştırması ise MT-Bench üzerinde **~%95 kalite korunumuyla %85'e varan maliyet düşüşü** raporlar.

Üretim ortamında API faturasını düşürmenin üç kaldıraç noktası vardır: **önbellekleme (caching)**, **asenkron toplu işleme (batch)** ve **kademeli yönlendirme (routing)**.

### 2.1 Prompt / Context Caching Karşılaştırması

Uzun sistem prompt'ları, araç (tool/MCP) şemaları, kod tabanı özetleri veya doküman bağlamları tekrar gönderildiğinde KV durumlarının önbelleğe alınması girdi maliyetini radikal biçimde düşürür:

| Sağlayıcı | Önbellek Mekanizması | Minimum Eşik | Okuma İndirimi | Yazma Maliyeti / TTL | Resmî Kaynak |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **Anthropic** | Açık & otomatik önbellek | Model bazlı | **%90** (`0,1×`; seçili modellerde `0,025×`) | `1,25×` (5 dk TTL) · `2×` (1 sa TTL) | [Anthropic Docs](https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching) |
| **OpenAI** | Otomatik / açık prefix cache | ≥1.024 token | Model katmanına göre ağır indirim | Model katmanına göre | [OpenAI Docs](https://platform.openai.com/docs/guides/prompt-caching) |
| **Google Gemini** | Implicit & explicit context cache | ≥4.096 token (Gemini 4) | **%95** (`0,05×` yeni nesillerde) | Depolama + kullanım bazlı | [Gemini Docs](https://ai.google.dev/gemini-api/docs/caching) |
| **DeepSeek V4.1 Flash** | Otomatik disk KV prefix cache | Otomatik | Off-peak hit **`$0,003/M`** | **Kapatılamaz** (saatler/günler) | [DeepSeek Docs](https://api-docs.deepseek.com/quick_start/pricing) |

> **Önbellek Uçurumu:** `DeepSeek V4.1 Flash` off-peak cache hit **`$0,003/M`**, `GPT-6 Luna` cache **`$0,01/M`**, `GPT-6 Astra` uncached **`$10/M`** → **1.000× – 3.333× fark!**

#### Somut Hesap Örneği (`fp_cli.py estimate`)

Senaryo: **1.000 istek/ay**, istek başı **4.000 girdi / 1.000 çıktı token**, **%70 cache hit**, kur **1 USD = 51,42 TL** (`DeepSeek` resmî `$0,003/M` cache fiyatı; diğerlerinde `%90` indirim varsayımı):

| Model | AA | Cache'siz (`$`) | Cache'li (`$`) | Cache'li (`TL`) | Tasarruf |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Claude Haiku 5.5** | 36 | `$0,90` | **`$0,65`** | `₺33,32` | `%28,0` |
| **DeepSeek V4.1 Flash 1214\*** | 38 | `$1,20` | **`$0,79`** | `₺40,54` | **`%34,3`** |
| **GPT-6.1 Terra Max** | 47 | `$9,00` | **`$6,48`** | `₺333,20` | `%28,0` |
| **Gemini Helium Xhigh** | 55 | `$13,50` | **`$9,72`** | `₺499,80` | `%28,0` |
| **GPT-6.2 Sol Max** | 54 | `$18,00` | **`$12,96`** | `₺666,40` | `%28,0` |
| **Gemini 4 Neon Xhigh** | 59 | `$27,00` | **`$19,44`** | `₺999,60` | `%28,0` |
| **Claude Opus 5.5 Max** | 55 | `$36,00` | `$25,92` | `₺1.332,81` | `%28,0` |
| **Claude Fable 5.2 Max** | 62 | `$72,00` | `$51,84` | `₺2.665,61` | `%28,0` |

*Çıkarım:* Ayda 1.000 orta boyutlu çağrı ve %70 cache hit ile **`Gemini 4 Neon Xhigh` (AA 59)** bile `~₺999,60` yani tek bir `Claude Pro / ChatGPT Plus` App Store aboneliğiyle (`₺999,99`) aynı fiyattadır.

### 2.2 %50 Batch API & Flex / Spot İndirimleri

Anlık yanıt gerektirmeyen (veri sınıflandırma, toplu özetleme, çevrimdışı değerlendirme/eval, doküman indeksleme) iş yüklerinde asenkron Batch API'ler standart fiyatı yarıya indirir:

| Sağlayıcı / Host | İndirim | Tamamlanma SLA | Limit / Format | Caching ile Birleşir mi? |
| :--- | :---: | :--- | :--- | :--- |
| **OpenAI Batch API** | **%50** (in + out) | 24 saat | 50.000 istek / 200 MB JSONL | Ortak prefix önerilir; ayrı fiyat kuralı |
| **Anthropic Message Batches** | **%50** (in + out) | Çoğu <1 saat (max 24 sa; 29 gün saklama) | 100.000 istek / 256 MB | **Evet** — resmî dokümanda çarpanlar üst üste biner (best-effort hit) |
| **Google Gemini Batch** | **%50** (in + out) | 24 saat hedef | Dosya / Cloud Storage | Model nesline bağlı |
| **Fireworks AI** | Batch **%50** · Spot **%30** | Asenkron / kapasite bazlı | Açık ağırlık modelleri | — |
| **DeepInfra Flex** | **0,8×** (`%20` indirim) | Düşük öncelikli senkron | Açık ağırlık modelleri | — |

### 2.3 Model Routing / Kademeli Yönlendirme (Cheap-to-Frontier Cascade)

Gerçek kullanıcı trafiğinin büyük bölümü biçimlendirme, özetleme, sınıflandırma veya basit kod düzeltmelerinden oluşur. LMSYS tarafından yayımlanan açık kaynak [RouteLLM](https://github.com/lm-sys/RouteLLM) araştırması, öğrenilmiş yönlendiricilerle **MT-Bench üzerinde ~%95 kalite korunumuyla %85'e varan maliyet düşüşü** raporlamıştır; tipik çoklu-görev üretim trafiğinde ise **%40–%75 net tasarruf** elde edilir (matematik/çok adımlı akıl yürütmede tasarruf daha düşüktür, ~%35).

```mermaid
flowchart LR
    U["Kullanıcı İsteği"] --> R["Router / Gateway (LiteLLM · OpenRouter · Kural/Embedding)"]
    R -->|"Basit / Sınıflandırma"| T1["Katman 1: Yerel Ollama / :free / Haiku / Flash"]
    R -->|"Standart Kodlama"| T2["Katman 2: Pareto Yıldızı (GPT-6.2 Sol · Gemini Helium)"]
    R -->|"Karmaşık Mimari / Kritik Hata"| T3["Katman 3: Sınır Model (Neon · Astra · Fable)"]
```

> **Üretim Tuzağı — Cache-Busting (Önbellek Bozma) Cezası:** Çok turlu bir sohbetin ortasında model değiştirmek (ör. 1–4. turlar ucuz model, 5. tur sınır model), sınır modelde **KV cache'in soğuk baştan (cold-start)** hesaplanmasına yol açar ve önceki turlardan elde edilen tasarrufu silebilir. Pratikte **tur bazlı değil, oturum/aşama bazlı sabit yönlendirme (*session-sticky routing*)** kullanın.

---

## 3. Doğrudan Abonelikler, Türkiye %20 KDV + Kur Makası & Başabaş Kur Arbitrajı

<p align="center">
  <img src="assets/turkey-arbitrage-vault.jpg" alt="Türkiye Kanal Arbitrajı ve Başabaş Kur Dengesi" width="100%" />
</p>
<p align="center"><em>Görsel: Nano Banana — Yerel TL Mağaza vs. Küresel USD Kanal Dengesi</em></p>

> *"Ölçemediğiniz şeyi yönetemezsiniz."*  
> — **Peter Drucker** (yaygın yönetim ilkesi)
>
> *"Ölçüp sayılarla ifade edemediğiniz sürece bilginiz yetersiz ve tatmin edici olmaktan uzaktır."*  
> — **Lord Kelvin** (1883)

> [!NOTE]
> Resmî referans döviz kuru olarak [TCMB Gösterge Niteliğindeki Kurlar (`today.xml`)](https://www.tcmb.gov.tr/kurlar/today.xml) (`checked_at: 2026-12-23`, Bülten `2026/241`) kullanılır. Web üzerinden USD ödeme yaparken **`%20 KDV` + kredi kartı döviz makasını** hesaba katmadan yerel TL mağaza fiyatlarıyla kıyaslama yapmayın.

Türkiye'de bir yapay zekâ aboneliğinin gerçek maliyeti üç katmandan oluşur:

1. **%20 Katma Değer Vergisi (KDV):** Yurt dışı dijital aboneliklerde tüketici fiyatına uygulanır.
2. **%5 Dijital Hizmet Vergisi (DHV):** Mükellefi platform şirketleridir; ancak mağazalar (ör. Apple) bu maliyeti geliştirici/fiyat politikasına yansıtabilir.
3. **Kredi Kartı Döviz Makası (FX Spread):** Web'den USD ile ödeme yaparken banka satış kuru ve kur farkları spot kurdan daha yüksek yansıyabilir. Buna karşılık **App Store / Google One / Resmi TR** ödemeleri TL olarak sabitlendiği için kur yükseldikçe avantaj yaratır.

### Başabaş Kur Formülü

```text
Başabaş Kur (TL/USD) = Yerel Mağaza TL Fiyatı / (ABD Web Fiyatı $ × 1,20)
```

- Güncel kur **başabaş kurun üzerindeyse** → **Yerel mağaza (App Store / Google One / Resmi TR)** daha ucuzdur.
- Güncel kur **başabaş kurun altındaysa** → **Web (USD + %20 KDV)** daha ucuzdur.

### Türkiye Kanal Arbitrajı Tablosu (`1 USD ≈ 51,42 TL`, 18 Aralık 2026)

Kaynaklar: [Anthropic Pricing](https://www.anthropic.com/pricing), [OpenAI Pricing](https://openai.com/chatgpt/pricing), [Google One Plans](https://one.google.com/about/plans), [Perplexity Pro](https://www.perplexity.ai/pro), [xAI Grok](https://x.ai/grok) (`checked_at: 2026-12-20`).

| Plan | Sağlayıcı | ABD Web (`$`) | Web TR (`+%20 KDV`) | Yerel / Mağaza (`TL`) | Kanal | Başabaş Kur | Avantajlı Kanal & Not |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: | :--- |
| **Claude Pro (Aylık)** | Anthropic | `$20` | `~₺1.234` | **`₺999,99`** | App Store | `₺41,67` | **App Store ~₺234/ay ucuz** (`~₺2.808/yıl`) |
| **Claude Pro (Yıllık)** | Anthropic | `$200` | `~₺12.341` | **`₺11.999,99`** | App Store | `₺50,00` | **App Store ~₺341/yıl ucuz** (51+ kurda) |
| **Claude Max (eski 5×)** | Anthropic | `$100` | **`~₺6.170`** | `₺6.999,99` | App Store | `₺58,33` | **Web ~₺830/ay ucuz** (`~₺9.960/yıl`) |
| **Claude Ultra (eski 20×)** | Anthropic | `$200` | **`~₺12.341`** | `₺12.999,99` | App Store | `₺54,17` | **Web ~₺659/ay ucuz** (`~₺7.908/yıl`) |
| **ChatGPT Go** | OpenAI | `$8` (`$6` TR KDV dh.) | **`~₺309`** | — | — | — | Web TR KDV dahil `$6`; reklam içerebilir |
| **ChatGPT Plus** | OpenAI | `$20` | `~₺1.234` | **`₺999,99`** | App Store | `₺41,67` | **App Store ~₺234/ay ucuz** |
| **ChatGPT Pro (100/200/500)** | OpenAI | `$200` (Pro 200) | **`~₺12.341`** | — | — | — | Pro 100 `$120` dh., Pro 500 `$600` dh. |
| **Google AI Plus (400 GB / 2 TB)** | Google | Yerel TL | — | **`₺199,99`** | Google One | — | 2 TB `₺359,99/ay` (`~$3,89` KDV dh.) |
| **Google AI Pro (5 TB / 10 TB)** | Google | `$19,99` | `~₺1.233` | **`₺869,99`** | Google One | `₺36,27` | **Google One ~₺363/ay ucuz** (10 TB `₺979,99`, Antigravity + Claude 5.5 dahil) |
| **Google AI Ultra (20 TB / 30 TB)** | Google | `$199,99` | `~₺12.340` | **`₺4.749,99`** | Google One | `₺19,79` | **Google One ~₺7.590/ay ucuz** (30 TB `₺8.999,99`, 17 Kas 2026 zamlı) |
| **Perplexity Pro / Max** | Perplexity | `$20` | `~₺1.234` | **`₺999,99`** | Resmi TR | `₺41,67` | **Resmi TR ~₺234/ay ucuz** (Max `₺8.999,99/ay`) |
| **The X Subscription** | xAI / X | `$30` (Premium) | `~₺1.851` | — | — | — | Plus `$8` · Premium `$30` · Super `$100` · Ultra `$200` (yıllık ≈ 2 ay avantaj) |

---

## 4. Çoklu Model Siteleri ($5–$30) — İş Modeli & Şeffaflık Karşılaştırması

> *"Bedava öğle yemeği diye bir şey yoktur."*  
> — **Milton Friedman**, *There's No Such Thing as a Free Lunch* (1975)

Resmî çoklu model siteleri çoğunlukla veri satarak değil şu dört ekonomik mekanizma ile kâr eder:
1. **Kullanılmayan kota (*breakage*):** Pasif aboneler, yoğun kullanıcıları sübvanse eder.
2. **Puan/kredi çarpanları:** Ağır akıl yürütme ve video modelleri yüksek kredi tüketir.
3. **Bağlam, ajan görevi ve önbellek sınırları:** Uzun geçmişlerde her mesaj ağır çarpan yakabilir.
4. **Toptan API havuzu:** Çoklu sağlayıcı erişimi tek abonelikte sunulur.

| Platform | Fiyat | Kota Birimi | Şeffaflık & Limitler | Kime Uygun? |
| :--- | :--- | :--- | :--- | :--- |
| **[T3 Chat](https://t3.chat)** | Free / Pro `$8` / Premier `$50` | Yayımlanmayan aylık limit | Uzun sohbet/büyük dosya `~$0,05–0,30` yakar; `$20` paketi, video ve takım faturası yok. | Düşük bütçeyle hızlı sohbet arayüzü |
| **[Abacus ChatLLM](https://abacus.ai/chatllm)** | Basic `$10` (ilk `$7`) / Pro `$20` / Max `$100` | 20K / 30K kredi/ay | 100+ model, görsel/video dahil. Basic'te AI Agent ayda 3 sohbetle sınırlı. | Çoklu sohbet + uygun görsel/video denemesi |
| **[Poe (Quora)](https://poe.com)** | `$4,99` – `$249,99` | `$4,99`: 10K/gün · `$19,99`: 660K/ay (devreder) | Mesaj başı puanı şeffaf yayımlayan tek büyük platform (~700 kısa Opus 5.5 / 660K). | Modelleri şeffaf puanla yan yana kıyaslama |
| **[Mammouth AI](https://mammouth.ai)** | €/`$12` / `24` / `72` (+KDV; yıllık `10/20/60`) | 1× / 3× / 10× (3 saatte yenilenir) | Her plana Mammouth Code + `$2/$4/$10` API kredisi dahil; "10" fiyatı yıllık taahhüttür. | Avrupa merkezli çoklu model + küçük API kredisi |
| **[Venice.ai](https://venice.ai)** | Free / Pro `$18` / Plus `$68` / Max `$200` | Pro: sınırsız metin + 1.000 görsel/gün + 100 kredi | Gizlilik odaklı, şifreli sohbet yedeği; Plus (`$75`) ve Max (`$225`) devreden API kredisi. | Gizlilik odaklı / açık ağırlık sohbet |
| **[Monica](https://monica.im)** | Pro `$8,3` / Max `$16,6` / Ultra `$82,9` (yıllık) | Sorgu + 1.500–20.000 Advanced Credit | Tarayıcı eklentisi, ChatPDF, görsel/video (Veo 3.1, Seedance 2.5); yıllık kilitli. | Tarayıcı içi asistan + çoklu medya |
| **[Raycast Pro+](https://www.raycast.com/pricing)** | `$16/ay` (yıllık `$192`) | 3.000 kredi/ay (Max 7.500) | Geliştirici launcher + tüm büyük modeller + **BYOK** desteği. | Klavye odaklı geliştirici iş akışı |
| **[Kagi Assistant](https://kagi.com/pricing)** | `$5` / `$10` / `$25` (yıllık `$54/$108/$270`) | Plan ücreti ≈ AI ödeneği | Özel/reklamsız arama + çoklu model; Research modu Ultimate'da. | Reklamsız arama + şeffaf AI ödeneği |
| **[Zemith](https://zemith.com)** | Free / Plus `₺809` / Pro `₺1.499` | 1,5M / 3M kredi (ek 800K = `₺499`, süresiz) | GPT-6.2, Claude 5.5 Opus, Gemini 4 Neon, DeepSeek, Kimi, Qwen + video tek TL faturada. | Türkiye'de yerel TL fatura ile çoklu model |

---

## 5. Kodlama Ajanları, IDE'ler & Çin Merkezli Coding Plan'leri

> *"Sadelik, güvenilirliğin ön koşuludur."*  
> — **Edsger W. Dijkstra**, *How Do We Tell Truths That Might Hurt?* (1975)

> [!WARNING]
> Ajanik IDE'lerde kontrolsüz bağlam şişmesi ve "havuza dahil olmayan 3. parti modeller" (ör. [Grok Build / xAI](https://x.ai) üzerinde Claude/GPT/Gemini API aşımı, `checked_at: 2026-12-23`) tek bir uzun oturumda aylık abonelik bedelini aşabilir. Küçük/sabit hedefli oturumlar kullanın.

### 5.1 Küresel Kodlama Ajanları & IDE'ler

| Araç | Ücretsiz Katman | Ücretli Planlar | Kota, Eğitim Politikası & Tuzaklar | Kaynak |
| :--- | :--- | :--- | :--- | :--- |
| **GitHub Copilot** | 2.000 tamamlama/ay, CLI & agent | Pro `$10` (`$15` kredi) · Pro+ `$39` (`$70`) · Max `$100` (`$200`) · Bus. `$19` · Ent. `$39` | 1 kredi = `$0,01`. Claude Code & Codex 3. parti ajanları dahil. Free/Pro/Pro+ **opt-out** (Student muaf). | [Docs](https://github.com/features/copilot/plans) |
| **Claude Code** | Yok | Claude Pro `$20` (`$17` yıl.) · Max `$100` · Ultra `$200` | 5 saatlik + haftalık pencere; Fable Pro'da ek kredi ister (lansman promosyonu 16 Kas 2026'da bitti). | [Docs](https://www.anthropic.com/claude-code) |
| **OpenAI Codex** | ChatGPT Free (hızlı iş) | Go `$8` · Plus `$20` · Pro `$100 / $200 / $500` | 5 saatlik pencere (Plus'ta ~15–160 yerel GPT-6.1 Sol mesajı); Pro'da 5 saat limiti yok. | [Docs](https://openai.com/codex) |
| **Grok Build (eski Cursor)** | Sınırlı (yalnız Grok/Composer) | Plus `$8` · Premium `$30` (4×) · Super `$100` (15×) · Ultra `$200` (50×) | 30 Kas 2026'da yeniden markalandı. **Tuzak:** Claude/GPT/Gemini havuza dahil değil, API fiyatından düşer. | [Docs](https://x.ai) |
| **Devin Desktop (eski Windsurf)** | Hafif kota, sınırsız Tab | Pro `$20` · Max `$200` · Teams `$80 + $40/koltuk` | 30 Kas 2026'da Cognition altında yeniden markalandı. Yuvarlanan kota; aşım API fiyatından. | [Docs](https://cognition.ai) |
| **Google Antigravity** | Bireysel ücretsiz | Google AI Pro (`₺869,99` / `$19,99`) · AI Ultra | Ücretli (deneme dışı) Pro planda Claude 5.5 dahil; 5 saat + haftalık yenileme. | [Docs](https://antigravity.google) |
| **Gemini CLI** | AI Studio unpaid API key (~250 RPD Flash) | Code Assist Std/Ent (9 Eki 2026'da yeni satış durdu) | Kişisel Google/One hesapları 18 Haz 2026'da Antigravity CLI'a taşındı. | [GitHub](https://github.com/google-gemini/gemini-cli) |
| **Zed / Kiro / Augment / Replit / Lovable** | Zed / Kiro / Lovable ücretsiz katman var | Zed `$10` (`$5` token) · Kiro `$20–$200` · Augment `$20` · Replit Core `$20` · Lovable `$25` | Replit/Lovable tam uygulama üretim; Zed hafif BYOK editör. | [Zed](https://zed.dev/pricing) |

### 5.2 Çin Merkezli Coding Plan'leri (Yargı Bölgesi Uyarılı)

| Plan | Fiyatlandırma | Modeller | Limitler | Yargı Bölgesi / Kısıt Uyarısı |
| :--- | :--- | :--- | :--- | :--- |
| **[Z.ai (Zhipu) GLM Coding Plan](https://z.ai)** | Lite `$18` (yıllık `$12,60`) · Pro `$80` · Max `$168` | GLM-5.3, Flash, GLM-5.4 | Lite: 2.000 kredi/5 sa, 10.000/hafta (`~$66–$133` API değeri). | Çin merkezli sağlayıcı; hassas kod öncesi gizlilik politikasını doğrulayın. |
| **[Kimi Code](https://www.kimi.com)** | Plus `$19` (yıl. `$15`) · Pro `$39` · Max `$99` · Ultra `$199` | Kimi K3 | Üyelik kotasını paylaşan API anahtarı üretilebilir. | Çin merkezli (Moonshot AI). |
| **[Alibaba Model Studio Coding Plan](https://www.alibabacloud.com/product/modelstudio)** | Pro `$50/ay` (CN `¥200`; Lite kapandı) | Qwen, GLM, Kimi, MiniMax | 6.000 istek/5 sa · 45.000/hafta · 90.000/ay. | **Yalnız etkileşimli kullanım!** Otomasyon betiği / custom backend **yasaktır**. |
| **[MiniMax M Plan / Token Plan](https://www.minimax.io)** | Plus `$22` / Max `$55` / Ultra `$132` (yıllık `$220/$550/$1.320`) | MiniMax-M4 | Claude Code / Codex / OpenCode uyumlu API anahtarı. | Çin merkezli sağlayıcı. |

---

## 6. API Router / Gateway'ler & Açık Ağırlık Hostları

> *"Bilgisayar bilimindeki her problem, bir soyutlama katmanı daha eklenerek çözülebilir — çok fazla soyutlama katmanı problemi hariç."*  
> — **David Wheeler**

### 6.1 API Gateway'ler

| Gateway | Kredi Komisyonu | BYOK Ücreti | ZDR / Gizlilik Desteği | Öne Çıkan Özellik |
| :--- | :---: | :---: | :--- | :--- |
| **[OpenRouter](https://openrouter.ai/docs/faq)** | `%5,5` (Business `%8`; min `$0,80`) | `$25K/ay`'a ücretsiz, sonra `%5` | Sözleşmesel ZDR routing (eklentiler hariç, CSAM taraması dahil) | En geniş katalog (479 model snapshot'ı), otomatik fallback |
| **[Vercel AI Gateway](https://vercel.com/docs/ai-gateway)** | **`%0`** | **`%0`** | Alt sağlayıcı politikasına bağlı | Ekip/proje bütçe limiti, tek SDK |
| **[Cloudflare AI Gateway](https://developers.cloudflare.com/ai-gateway/)** | `%5` (Unified Billing) | **`%0`** | Loglama kapatılabilir; edge cache kontrolü | Edge önbellekleme, rate limit, ücretsiz 100K log |
| **[RouterPlus](https://routerplus.ai)** | **`%0`** | **`%0`** | Sağlayıcıya bağlı | Otomatik failover, sıfır komisyon |
| **[LiteLLM](https://docs.litellm.ai/)** | **`%0`** (self-hosted) | **`%0`** | **Tam ağ ve veri izolasyonu** | Açık kaynak; kendi sunucunuzda anahtar, bütçe, yönlendirme |

### 6.2 Açık Ağırlık (Open-Weight) Çıkarım Hostları

| Host | Fiyat Avantajları | İndirimler | En Uygun Senaryo |
| :--- | :--- | :--- | :--- |
| **[DeepInfra](https://deepinfra.com/pricing)** | Genellikle en düşük liste fiyatı + H100 `$2,90/sa` | Flex (`0,8×`) | Maliyet odaklı açık ağırlık API & GPU kiralama |
| **[Fireworks AI](https://fireworks.ai/pricing)** | Düşük gecikmeli çıkarım | Batch `%50`, Spot `%30` | Yüksek hız ve toplu (batch) iş yükleri |
| **[Together AI](https://www.together.ai/pricing)** | Batch API, Dedicated/PTU, fine-tuning | Batch & kurumsal PTU | Özel ince ayar ve öngörülebilir kurumsal kapasite |

---

## 7. Ücretsiz Kalıcı API Katmanları

> *"Bir ürün için ödeme yapmıyorsanız, ürün sizsiniz."*  
> — **Andrew Lewis** (2010)

> [!CAUTION]
> [Google AI Studio](https://ai.google.dev/gemini-api/terms) ücretsiz katmanı (AB/AEA/UK dışı) ve [Mistral Experiment](https://mistral.ai/technology/#pricing) ücretsiz katmanı verilerinizi model eğitiminde kullanabilir (`checked_at: 2026-12-23`). Yalnızca sentetik test ve öğrenme verisi gönderin.

Kredi kartı gerektirmeyen prototip ve öğrenme amaçlı kalıcı ücretsiz katmanlar ([`data/free_apis.json`](data/free_apis.json)):

| Sağlayıcı | Örnek Modeller | Limitler | Bağlam | Eğitim? | Kart? | Kaynak |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Google AI Studio** | Gemini Flash, Flash-Lite, Gemma 4, Helium | 5–15 RPM · 20–1.500 RPD | 1M | **EVET** (AB/AEA/UK dışı) | Hayır | [Docs](https://ai.google.dev/gemini-api/docs/pricing) |
| **Groq** | GPT OSS 120B/20B, Llama 3.3 70B (~320 tok/s) | 30 RPM · 1.000 RPD (200K TPD) | 128K | Hayır | Hayır | [Docs](https://console.groq.com/docs/rate-limits) |
| **Cerebras** | GPT OSS 120B, Qwen 3.8 27B, Llama 3.3 70B | Free Trial: 5 RPM · 1M tok/gün | 1M | Hayır | Hayır | [Docs](https://inference-docs.cerebras.ai/) |
| **OpenRouter (`:free`)** | 18+ ücretsiz model (`Gemma 4`, `Nemotron` vb.) | 20 RPM · 50 RPD (`$10` → 1.000 RPD) | 1M | Sağlayıcıya bağlı | Hayır | [Docs](https://openrouter.ai/docs/api-reference/limits) |
| **Mistral (Experiment)** | Codestral, Mistral Small/Large | Konsola göre (telefon şart) | 32K–256K | **EVET** | Hayır | [Docs](https://mistral.ai/technology/#pricing) |
| **Cloudflare Workers AI** | 20+ açık ağırlıklı model | 10.000 Neuron/gün (aşım `$0,011/1K`) | 2K–8K | Hayır | Hayır | [Docs](https://developers.cloudflare.com/workers-ai/platform/pricing/) |
| **GitHub Models** | Llama, Phi, çeşitli frontier modeller | 15 RPM · 150–1.000 RPD | 8K–128K | Hayır | Hayır | [Docs](https://github.com/marketplace/models) |
| **Cohere (Trial)** | Command R+, Embed, Rerank | 20 RPM · 1.000 çağrı/ay (ticari değil) | 128K | Hayır (test) | Hayır | [Docs](https://cohere.com/pricing) |
| **NVIDIA NIM** | Nemotron, Llama | Prototip / araştırma amaçlı | 128K | Hayır | Hayır | [Docs](https://build.nvidia.com) |

---

## 8. Gizlilik, Veri Toplama, ZDR Gerçekleri, Kurumsal Bulut & KVKK Uyumluluğu

<p align="center">
  <img src="assets/privacy-zdr-shield.jpg" alt="Zero Data Retention (ZDR), Gizlilik Kalkanı ve KVKK Uyumluluğu" width="100%" />
</p>
<p align="center"><em>Görsel: Nano Banana — ZDR ve KVKK Gizlilik Kalkanı</em></p>

> *"Güvenlik bir ürün değil, bir süreçtir."*  
> — **Bruce Schneier**, *Secrets and Lies* (2000)
>
> *"Tamamen kendiniz yazmadığınız koda güvenemezsiniz."*  
> — **Ken Thompson**, *Reflections on Trusting Trust* (ACM Turing Ödülü Konuşması, 1984)
>
> *"Gizlilik hakkına önem vermemek, saklayacak bir şeyin olmadığı için ifade özgürlüğüne önem vermemek gibidir."*  
> — **Edward Snowden** (2015)

> [!CAUTION]
> **Altın Gizlilik Kuralı:** Müşteri verisi, şirket içi gizli kod, savunma/sağlık verisi veya kimlik bilgilerini ücretsiz API katmanlarına, gri pazar proxy'lere ve varsayılan yönlendirici ayarlarına **asla göndermeyin**. Kurumsal uyum için [AWS Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html), [Vertex AI Data Governance](https://cloud.google.com/vertex-ai/generative-ai/docs/data-governance), [Azure OpenAI Abuse Monitoring](https://learn.microsoft.com/en-us/azure/ai-services/openai/concepts/abuse-monitoring) ve [KVK Kurumu](https://www.kvkk.gov.tr) (`6698 sayılı KVKK m. 9`, `checked_at: 2026-12-23`) dokümanlarını doğrudan doğrulayın.

### 8.1 Hizmet Bazlı Gizlilik & ZDR Matrisi

| Hizmet | Yargı Bölgesi | Risk | Varsayılan Eğitim / Risk | Disk KV Cache | ZDR İstisnaları | Önlem |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| **Gri Pazar / Paylaşımlı Hesaplar** | Bilinmeyen 3. parti | **Kritik** | Anthropic Eyl 2026 raporu: trafik yönlendirme + **credential harvester** | 3. parti kontrolünde | Doğrudan ihlal riski | **Asla kullanmayın.** |
| **Resmî DeepSeek API / Web** | Çin (Hangzhou) | **Yüksek** | 11 Kas 2026 Çince politika (EN 404): aksi sözleşme yoksa eğitim izni | Kapatılamayan disk cache + ≥6 ay log | Resmî uçta ZDR yok | Açık ağırlığı yerelde / ABD-AB ZDR hostta çalıştırın. |
| **Google AI Studio (Ücretsiz)** | Google Küresel | **Yüksek** | AB/AEA/UK dışında eğitim & insan incelemesi | Saklanabilir | Ücretsizde ZDR yok | Cloud Billing / Vertex AI'a geçin. |
| **OpenRouter** | Alt sağlayıcıya göre | **Orta** | Varsayılanda eğiten/Çin uçlarına gidebilir | Alt sağlayıcıya bağlı | Sözleşmesel beyan; eklentiler kapsam dışı; **CSAM taraması** açık | `provider.only`, `zdr: true`, `data_collection: "deny"` + hesap kilidi. |
| **GitHub Copilot** | Microsoft / GitHub | **Orta** | 24 Nis 2026'dan beri Free/Pro/Pro+ **opt-out** | Eğitim izni açıksa saklanır | Student/Business/Enterprise muaf | Gizlilik ayarından eğitim iznini kapatın. |
| **OpenAI API** | ABD / seçilen bölge | **Düşük** | Varsayılan eğitim yok; Private Safety Processing | GPU-local ≤24 sa; disk ~10 dk | CSAM istisnası sürer | Sohbet yerine API + ZDR kullanın. |
| **Anthropic API** | ABD / Bedrock / Vertex | **Düşük** | Varsayılan eğitim yok | Prompt cache 5 dk (extended opsiyonel) | Covered Models (ör. Fable) **30 gün güvenlik saklama** | API + ZDR veya Bedrock/Vertex tercih edin. |
| **Yerel (Ollama / vLLM)** | Kendi donanımınız | **Yerel** | Ağ çıkışı yok, eğitim yok | Yalnız yerel disk/RAM | Yok — tam izolasyon | En yüksek gizlilik çözümü. |

### 8.2 Kurumsal Bulut Platformlarında Gerçek ZDR Nasıl Açılır?

Doğrudan tüketici abonelikleri yerine regüle kurumlar için üç büyük bulut platformunun ZDR mekanizmaları ve varsayılan tuzakları:

| Platform | Varsayılan Eğitim | Varsayılan Saklama Tuzağı | Gerçek ZDR Açma Yolu | Resmî Kaynak |
| :--- | :---: | :--- | :--- | :--- |
| **Amazon Bedrock (AWS)** | Hayır | Küçük bir model alt kümesi güvenlik/inceleme saklaması ister | Native **Data Retention Modes (`none`)** API/CLI/SCP ile açılır; saklama gerektiren modeller otomatik bloklanır | [AWS Bedrock Docs](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html) |
| **Google Cloud Vertex AI** | Hayır (ücretli) | 1) 24 sa model caching · 2) İşaretli prompt'larda 90 gün AUP log · 3) Grounding (Search/Maps) 30 gün | API ile `cacheConfig.disableCache: true`, kurumsal faturalamada AUP log opt-out ve Search/Maps Grounding kapatma | [Vertex AI Governance](https://cloud.google.com/vertex-ai/generative-ai/docs/data-governance) |
| **Azure AI Foundry / Azure OpenAI** | Hayır | **30 günlük** otomatik + insan destekli *abuse monitoring* saklaması | Self-servis düğme yok: **Modified Abuse Monitoring** için Microsoft Support başvurusu ve onay gerekir (`ContentLogging: false`) | [Azure OpenAI Privacy](https://learn.microsoft.com/en-us/azure/ai-services/openai/concepts/abuse-monitoring) |

### 8.3 Türkiye KVKK (6698 Sayılı Kanun Madde 9) & Yapay Zekâ Uyumluluğu

Bulut tabanlı yabancı bir LLM API'sine kişisel veri göndermek (veya yurt dışından uzaktan erişime açmak), **6698 sayılı KVKK** kapsamında yurt dışına veri aktarımı sayılır. 7499 sayılı Kanun ve *Kişisel Verilerin Yurt Dışına Aktarılmasına İlişkin Usul ve Esaslar Hakkında Yönetmelik* (10 Temmuz 2024 Resmî Gazete) ile üç aşamalı aktarım rejimi uygulanır:

1. **Yeterlilik Kararı:** Aktarım yapılacak ülke/sektör hakkında KVK Kurulu kararı bulunması.
2. **Uygun Güvenceler (Yeterlilik yoksa):** Kurul onaylı tip **Standart Sözleşmeler** (SS-1: Veri Sorumlusundan Veri Sorumlusuna, SS-2: Veri Sorumlusundan Veri İşleyene, SS-3: Veri İşleyenden Veri İşleyene, SS-4: Veri İşleyenden Veri Sorumlusuna) veya Bağlayıcı Şirket Kuralları.
   - **Kritik Süre:** İmzalanan Standart Sözleşme, **imza tarihinden itibaren 5 iş günü içinde** [KVK Kurumu](https://www.kvkk.gov.tr)'na bildirilmelidir.
3. **Arızi (İstisnai) Aktarım:** Yalnız sınırlı, sürekli olmayan istisnai hâller.

**Geliştirici Uyumluluk Kontrol Listesi:**
- Prompt'a gitmeden önce TCKN, ad-soyad, telefon, e-posta ve IBAN gibi PII alanlarını **maskeleyin / anonimleştirin**.
- Bireysel/ücretsiz hesap değil; **Veri İşleme Sözleşmesi (DPA)** ve model eğitiminde kullanmama taahhüdü veren kurumsal API katmanı kullanın.
- Yüksek gizlilikli veya özel nitelikli kişisel verilerde (sağlık, biyometrik, savunma) **on-premise / yerel çıkarım (`vLLM` / `Ollama`)** mimarisi kurun.

---

## 9. Öğrenci İndirimleri, Doğrulama İpuçları & Kapanan Tuzaklar

> *"Bilgiye yapılan yatırım en yüksek faizi öder."*  
> — **Benjamin Franklin**, *The Way to Wealth* (1758)

### 9.1 Aktif Öğrenci Fırsatları (20 Aralık 2026)

| Program | Teklif | Normal Değer | TR Uygun? | Doğrulama | Son Tarih |
| :--- | :--- | :--- | :---: | :--- | :---: |
| **[Google AI Plus (TR)](https://one.google.com/about/plans)** | 12 ay ücretsiz (Gemini Omni, 2× limit, 400 GB) | `₺199,99/ay` | **Evet** | Kişisel Gmail + SheerID | **`2026-12-31`** |
| **[Google AI Pro (TR)](https://one.google.com/about/plans)** | Hesaba özel öğrenci indirimi | `₺869,99/ay` | **Evet** | Kişisel Gmail + SheerID | — |
| **[GitHub Copilot Student](https://education.github.com/pack)** | Ücretsiz sınırsız tamamlama + 200 AI kredisi/ay | `$10/ay` | **Evet** | GitHub Education (`.edu.tr`) | — |
| **[JetBrains All Products](https://www.jetbrains.com/community/education/)** | Tüm IDE'ler ücretsiz + JetBrains AI | `~$289/yıl` | **Evet** | `.edu.tr` veya ISIC | — |
| **[Microsoft 365 Eğitim](https://www.microsoft.com/en-us/education/products/office)** | Okul hesabıyla ücretsiz Copilot Chat; Bireysel %50 | `₺329,99/ay` | **Evet** | Okul e-postası | — |
| **[Adobe Creative Cloud Pro](https://www.adobe.com/tr/creativecloud/buy/students.html)** | İlk yıl `₺669,00/ay` (KDV dh.) | `₺1.339,20/ay` | **Evet** | Öğrenci doğrulaması | — |
| **[Perplexity Education Pro](https://www.perplexity.ai/hub/blog/perplexity-education)** | Pro %50 indirim (`$10/ay`) | `$20/ay` | **Evet** | SheerID | — |
| **[Azure for Students](https://azure.microsoft.com/en-us/free/students/)** | Kartsız `$100` kredi / 12 ay | `$100/yıl` | **Evet** | Üniversite e-postası | — |
| **[Notion for Education](https://www.notion.so/product/notion-for-education)** | Ücretsiz Plus planı (Notion AI hariç) | `$10/ay` | **Evet** | `.edu.tr` e-postası | — |
| **[AWS Yeni Hesap (Herkese)](https://aws.amazon.com/free/)** | `$200` kredi / 6 ay (Bedrock dahil) | `$200` | **Evet** | Kredi kartı (alarm kurun) | — |
| **[Mistral Vibe Education](https://mistral.ai)** | `$5,99/ay` | `$14,99/ay` | Kontrol | Okul e-postası | — |
| **[Lovable (Öğrenci)](https://lovable.dev)** | %50 indirim (`$12,50/ay`, max 12 ay) | `$25/ay` | Kontrol | Öğrenci doğrulaması | — |
| **[Figma for Education](https://www.figma.com/education/)** | 1 yıl ücretsiz Pro (3.000 AI kredi/ay) | `~$144/yıl` | Kontrol | Okul e-postası + SheerID | — |

> **İpucu:** Otomatik yenilenen kampanyalarda (özellikle Google AI Plus TR) başvuru günü takviminize **12. ay sonunda iptal hatırlatıcısı** ekleyin.

### 9.2 Kapanmış / Bölge Kısıtlı Tuzaklar (Silinmez, İzlenir)

| Program | Kapanış | Neden / Uyarı |
| :--- | :---: | :--- |
| **Cursor → Grok Build (1 yıl ücretsiz öğrenci)** | `2026-06-25` | Dolandırıcılık sebebiyle kapatıldı; yalnız etkinlik/akademik form mevcut. |
| **ChatGPT Plus (4 ay ücretsiz)** | `2026-10-31` | Yalnız ABD öğrencilerine özeldi ve bitti; TR bireysel indirimi yok. |
| **Google AI Pro (12 ay ücretsiz, 5 TB)** | `2026-12-31` | Yalnız ABD öğrencilerine açık; TR'deki ücretsiz teklif **Google AI Plus**'tır. |
| **Microsoft Ultimate College Bundle** | `2026-09-30` | Satış 31 Ağu 2026, kullanım 30 Eyl 2026'da bitti. |
| **Google AI Pro TR 2025 ücretsiz yılı** | `2025-12-09` | Kapandı; 2026'da yerini Google AI Plus aldı. |
| **Claude Bireysel Öğrenci İndirimi** | Yok | Bireysel öğrenci indirimi yok (`$20/ay`, yıllık `$17/ay`); yalnız kurumsal Claude for Education. |

---

## 10. Startup Kredi Havuzu & Başvuru Sırası

> *"Varsayılan olarak hayatta kal (Default Alive)."*  
> — **Paul Graham**, *Default Alive or Default Dead?* (2015)

| Program | Maks. Kredi | Özet & Uygunluk |
| :--- | :---: | :--- |
| **[Google for Startups Cloud](https://cloud.google.com/startup)** | **`$350.000`** | Standart `$200K` · AI Track `$350K` (`<2 yıl`, `<$5M` yatırım) |
| **[Cloudflare for Startups](https://www.cloudflare.com/forstartups/)** | **`$250.000`** | Bootstrapped / stealth `≤5 yıl` (kabul görece erişilebilir) |
| **[AWS Activate](https://aws.amazon.com/activate/)** | **`$200.000+`** | Founders `$1K–$5K` (yatırımcısız) · Portfolio `$100K–$200K+` |
| **[Microsoft Founders Hub](https://www.microsoft.com/en-us/startups)** | **`$150.000`** | Azure OpenAI + GitHub Enterprise (yatırım şartı olmadan giriş) |
| **[Retool for Startups](https://retool.com/startups)** | `$60.000` | İç araç / admin panel kredisi |
| **[Notion for Startups](https://www.notion.so/startups)** | Paket | 6 ay ücretsiz Plus + AI eklentisi |
| **[Airtable for Startups](https://www.airtable.com/startups)** | `$2.000` | Operasyon & veritabanı kredisi |
| **[Stripe Startups](https://stripe.com/startups)** | `$500` + muafiyet | `$500` kredi + `$20.000` hacme kadar komisyon muafiyeti |
| **[DigitalOcean Hatch / PostHog / Datadog](https://www.digitalocean.com/hatch)** | Paket | Bulut altyapı, analitik ve gözlemlenebilirlik kredileri |

> **Önerilen Başvuru Sırası:** Yatırımsız aşamada önce **Cloudflare for Startups + Microsoft Founders Hub + AWS Activate Founders** üçlüsüne başvurun; hızlandırıcı/yatırım aldığınızda **Google Cloud AI Track (`$350K`)** ve **AWS Activate Portfolio (`$100K–$200K+`)** ile ölçekleyin.

---

## 11. Yerel Çıkarım (Local LLM) Mühendisliği: GGUF, VRAM & KV Cache Formülü

> *"Yazılımı gerçekten ciddiye alan insanlar kendi donanımlarını üretmelidir."*  
> — **Alan Kay** (1982)
>
> *"Bir doğru ölçüm, bin uzman görüşüne bedeldir."*  
> — **Grace Hopper**

Tam gizlilik, sıfır ağ çıkışı ve sabit sıfır token faturası için yerel çıkarım hesapları iki ayrı bellek havuzuna bölünür: **Model Ağırlıkları** ve **Dinamik KV Cache**.

### 11.1 Model Ağırlık VRAM Formülü (`GGUF`)

```text
Weight VRAM (GB) ≈ (Parametre Sayısı [Milyar] × bpw) / 8
```

Blok ölçekleme/offset yükü nedeniyle efektif bit/ağırlık (`bpw`) değerleri:
- **`Q4_K_M`:** `~4,85 bpw` (8B model → `~4,85 GB`) — hız/kalite tatlı noktası
- **`Q6_K`:** `~6,6 bpw` (8B model → `~6,6 GB`) — kodlamada daha düşük kalite kaybı
- **`Q8_0`:** `~8,5 bpw` (8B model → `~8,5 GB`) — FP16'ya çok yakın çıktı

### 11.2 KV Cache Bellek Formülü

```text
KV Cache (Byte) = 2 × n_layers × n_kv_heads × d_head × Context Length × Bytes/Element
```

- `FP16 / BF16` (varsayılan): **`2 byte`** · `Q8_0`: **`1 byte`** · `Q4_0`: **`0,5 byte`**
- **Örnek (8B GQA model, `32` katman, `8` KV head, `128` head dim @ `32K` bağlam):**
  - `FP16` KV cache: **`~4,0 GB`**
  - `Q8_0` KV cache: **`~2,0 GB`** (neredeyse kayıpsız **%50 tasarruf**)
  - `Q4_0` KV cache: **`~1,0 GB`** (agresif tasarruf)
  - Toplam VRAM = `Ağırlık + KV Cache + 0,5–1,0 GB runtime buffer`.

```bash
# Ollama ile Q8_0 KV cache (bellek yarıya düşer)
OLLAMA_KV_CACHE_TYPE=q8_0 ollama run qwen3.5:9b

# llama.cpp sunucusu ile K/V kuantizasyonu
llama-server -m model-Q4_K_M.gguf -c 32768 --cache-type-k q8_0 --cache-type-v q8_0
```

### 11.3 Çıkarım Motorları & Donanım Katmanları

| Motor | Platform | En Uygun Senaryo |
| :--- | :--- | :--- |
| **[Ollama](https://ollama.com/)** | Windows, macOS, Linux | Varsayılan `localhost` API, tek komut kurulum |
| **[vLLM](https://docs.vllm.ai/)** | Linux (CUDA / ROCm) | Çoklu kullanıcı, yüksek throughput üretim servisi |
| **[LM Studio](https://lmstudio.ai/)** | Windows, macOS, Linux | Masaüstü GUI, GGUF/MLX yönetimi ve yerel sunucu |
| **[llama.cpp](https://github.com/ggml-org/llama.cpp)** | Windows, macOS, Linux | CPU/hibrit çalışma ve ince kuantizasyon kontrolü |
| **[Jan](https://jan.ai/)** | Windows, macOS, Linux | Tamamen çevrimdışı, gizlilik odaklı sohbet |

| Donanım Belleği | Önerilen `ollama run` Etiketleri | Boyut | Kullanım Amacı |
| :--- | :--- | :---: | :--- |
| **8 GB VRAM** | `qwen3.5:4b` | `4,0 GB` | Hızlı genel sohbet ve hafif kod tamamlama |
| **16 GB RAM / VRAM** | `qwen3.5:9b` · `gemma4:12b` | `7,6` / `8,0 GB` | Dengeli günlük geliştirici asistanı & güçlü Türkçe |
| **24 GB VRAM / 32 GB RAM** | `devstral-small-2:24b` · `qwen3-coder:30b` · `gemma4:26b` | `15` / `19` / `19 GB` | Ajanik geliştirme, refactoring, derin akıl yürütme |
| **64 GB RAM (Hibrit MoE)** | `qwen4:35b-a3b` · `qwen3.6:35b` | `37` / `23 GB` | MoE ile düşük aktif parametre, yüksek hız ve kalite |

---

## 12. Bütçe, Profil & Gizlilik Düzeyine Göre Harcama Playbook'u

> *"İşleyen karmaşık bir sistem, istisnasız olarak işleyen basit bir sistemden evrilmiştir."*  
> — **John Gall** (Gall Yasası), *Systemantics* (1975)

| Bütçe | Standart Geliştirici Stack | Sıkı Gizlilik / ZDR Modu |
| :--- | :--- | :--- |
| **0 TL** | Google AI Plus TR (31 Ara öncesi) + GitHub Copilot Student + JetBrains + Groq/Cerebras/AI Studio | Yalnız yerel **Ollama** (`qwen3.5:9b` / `devstral-small-2:24b`) + Copilot Student (eğitimden muaf) |
| **~₺870–₺1.000/ay** | App Store'dan **Claude Pro (`₺999,99`)** veya Google One'dan **Google AI Pro (`₺869,99`)** + `:free` API'ler | Üstteki abonelik + hassas işlerde yerel Ollama veya Cloud Billing ücretli API |
| **`$20–$40`/ay** | GitHub Copilot Pro (`$10`, opt-out) + OpenRouter (`$10` → 1.000/gün `:free`) + `GPT-6.2 Sol` / `Gemini Helium` | OpenRouter'da `provider.only` + `zdr: true` + `data_collection: "deny"`, Çin uçları kapalı |
| **`$100+`/ay** | Web'den **Claude Max (`$100`+KDV ≈ `~₺6.170`)** veya ChatGPT Pro 100 + self-hosted **LiteLLM (`%0`)** | OpenAI Private Safety Processing / **Bedrock `none`** / Vertex `disableCache` + yerel `vLLM` |

> **Profil Eklentileri:** **Öğrenciyseniz** Azure for Students (`$100/yıl`, kartsız) + Notion for Education ekleyin. **Startup/ekipseniz** doğrudan [Startup Kredi Havuzu](#10-startup-kredi-havuzu--başvuru-sırası) ile başlayın.

---

## 13. Kurulum, Geliştirici CLI, İnteraktif Pano & Otomasyon Mimarisi

> *"Tek bir işi iyi yapan ve birbirleriyle metin akışları üzerinden birlikte çalışan programlar yazın."*  
> — **Doug McIlroy** (Unix Felsefesi)

<p align="center">
  <img src="assets/fp-architecture.svg" alt="ai-fp-radar Veri ve Otomasyon Mimarisi" width="100%" />
</p>

### Canlı Çoklu Kaynak Veri Hattı (`v0.3.0`)

Tek komutla (`python -m scripts.fetch_all`) **sıfır API anahtarı** ve **saf Python stdlib** ile 6+ resmî açık kaynaktan canlı veri çekilir, doğrulanır ve `docs/data/radar-bundle.{json,js}` (~902 KB) paketine derlenir:

| Kaynak | Betik | Çıktı | Kapsam (23 Ara 2026) |
| :--- | :--- | :--- | :--- |
| **[TCMB `today.xml`](https://www.tcmb.gov.tr/kurlar/today.xml)** (+ Frankfurter / ER-API fallback) | `scripts/fetch_fx.py` | `data/snapshots/fx_rates.json` | USD `₺51,4670`, EUR `₺55,0624`, GBP `₺65,8509` + 90 günlük geçmiş |
| **[OpenRouter Providers & ZDR](https://openrouter.ai/api/v1/endpoints/zdr)** | `scripts/fetch_zdr_providers.py` | `zdr_endpoints.json`, `provider_jurisdictions.json` | **137 sağlayıcı** (68 ZDR), **1.194 ZDR endpoint** (**418 benzersiz model**), HQ/bölge (`US: 89`, `EU/EEA: 11`, `CN: 7`, `Other: 30`) |
| **[OpenRouter Models](https://openrouter.ai/api/v1/models)** | `scripts/fetch_prices.py` | `latest_models.json`, `price_history.json`, `last_diff.md` | **488 model** (`18` ücretsiz, `193` açık ağırlık, `262` ZDR kapsamlı, `358` cache fiyatlı) |
| **[`models.dev`](https://models.dev/api.json) & [LiteLLM](https://github.com/BerriAI/litellm)** | `scripts/fetch_models_catalog.py` | `models_dev_catalog.json`, `litellm_pricing.json` | **330 sağlayıcı / 10.761 model** (`models.dev`) + **7.696 fiyat kaydı** (`2.567` cache, `2.124` batch, `1.585` emeklilik, embedding/image/video/audio/realtime) |
| **[Hugging Face Hub](https://huggingface.co/models)** | `scripts/fetch_hf_local.py` | `hf_local_models.json` | **60 popüler GGUF** + **50 trend LLM** + **40 trend VLM** + tahmini Q4 VRAM |
| **Son Tarih & Deprecation** | `scripts/check_deadlines.py` | `deadlines_report.md` | Öğrenci/fiyat tarihleri + **266 yaklaşan model emekliliği** (≤90 gün) |

```bash
# Tüm canlı veri hattını tek seferde çalıştır (fetch + validate + bundle)
python -m scripts.fetch_all

# Doğrulama (AGENTS.md + canlı snapshot'lar + bundle senkronu)
python scripts/validate_data.py --check-bundle --check-snapshots
node --check docs/app.js
python -m unittest discover -s tests -v
```

### Geliştirici CLI (`scripts/fp_cli.py`)

İsteğe bağlı olarak `pip install -e .` ile `ai-fp-radar` komutu olarak kurulabilir (sıfır dış bağımlılık, saf Python stdlib). **15 alt komutun tümü `--json` çıktısını destekler.**

```bash
# Repo veri envanteri ve resmî TCMB döviz kurları
python scripts/fp_cli.py stats
python scripts/fp_cli.py fx

# Görev başı maliyete göre F/P ve Pareto (★) liderlik tablosu
python scripts/fp_cli.py benchmarks --sort fp --min-aa 50 --limit 10

# Özel kur, KDV ve banka kartı döviz makasıyla Türkiye kanal arbitrajı
python scripts/fp_cli.py arbitrage --fx 52.5 --spread 2.5
python scripts/fp_cli.py arbitrage --fx 51.47 --no-vat --json

# Aylık API token maliyeti, prompt cache ve %50 Batch API simülasyonu
python scripts/fp_cli.py estimate --requests 1000 --in-tokens 4000 --out-tokens 1000 --cache-hit 0.7 --batch

# Canlı ZDR endpoint ve yargı bölgesi sorgusu
python scripts/fp_cli.py zdr --hq EU/EEA --limit 15
python scripts/fp_cli.py zdr --model deepseek --max-out 1.0 --json

# LiteLLM cache/batch/multimodal/deprecation ve models.dev sağlayıcı indeksi
python scripts/fp_cli.py catalog --mode cache_batch --provider openai --limit 10
python scripts/fp_cli.py catalog --mode embedding --limit 15
python scripts/fp_cli.py catalog --mode deprecations --limit 15
python scripts/fp_cli.py catalog --mode providers --limit 20

# Hugging Face popüler GGUF / trend modeller ve interaktif VRAM hesaplayıcı
python scripts/fp_cli.py hf --category gguf_top --max-vram 16 --limit 15
python scripts/fp_cli.py vram --params 14 --quant q4_k_m --context 32768 --kv-quant q8_0

# Canlı OpenRouter snapshot'ında ZDR / açık ağırlık / reasoning / tools filtreleri
python scripts/fp_cli.py openrouter --zdr-only --open-weight --reasoning --limit 15
python scripts/fp_cli.py openrouter --free --limit 10

# Bütçe, profil, öğrenci fırsatları, gizlilik ve yerel öneriler
python scripts/fp_cli.py playbook --budget 30 --profile startup --strict-privacy
python scripts/fp_cli.py deals --tr-only --include-traps
python scripts/fp_cli.py deadlines
python scripts/fp_cli.py privacy --query bedrock
python scripts/fp_cli.py local --vram 24
```

### Dizin Yapısı

```text
ai-fp-radar/
├── README.md                       # Kapsamlı F/P, arbitraj, gizlilik/KVKK ve yerel LLM rehberi
├── AGENTS.md                       # Veri kalitesi ve katkı kuralları (6 zorunlu kural)
├── CONTRIBUTING.md                 # Katkıcı rehberi ve PR kontrol listesi
├── pyproject.toml                  # Saf stdlib Python paket tanımı (`ai-fp-radar` CLI)
├── LICENSE                         # MIT Lisansı
├── assets/
│   ├── hero-banner.svg             # Kapak vektör banner
│   ├── fp-architecture.svg         # Veri ve otomasyon mimarisi diyagramı
│   ├── pareto-cost-engineering.jpg # Nano Banana: Caching, Batch & Routing
│   ├── turkey-arbitrage-vault.jpg  # Nano Banana: Türkiye %20 KDV & kur dengesi
│   └── privacy-zdr-shield.jpg      # Nano Banana: ZDR & KVKK gizlilik kalkanı
├── docs/                           # GitHub Pages interaktif dashboard
│   ├── .nojekyll
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   ├── assets/
│   └── data/
│       ├── radar-bundle.json
│       └── radar-bundle.js
├── data/
│   ├── benchmarks.json
│   ├── subscriptions.json
│   ├── aggregators.json
│   ├── coding_tools.json
│   ├── gateways_and_hosts.json
│   ├── student_deals.json
│   ├── privacy_matrix.json
│   ├── free_apis.json
│   ├── startup_credits.json
│   ├── local_llms.json
│   └── snapshots/
│       ├── fx_rates.json           # Resmî TCMB USD/EUR/GBP + geçmiş
│       ├── latest_models.json      # 488 zenginleştirilmiş OpenRouter modeli
│       ├── price_history.json      # Tarihsel model/fiyat medyan takibi
│       ├── zdr_endpoints.json      # 1.194 canlı ZDR endpoint + HQ/bölge
│       ├── provider_jurisdictions.json # 137 sağlayıcı yargı bölgesi ve politika URL'leri
│       ├── models_dev_catalog.json # 330 sağlayıcı / 10.761 model indeksi
│       ├── litellm_pricing.json    # Cache/batch/multimodal/deprecation indeksi
│       ├── hf_local_models.json    # Hugging Face GGUF & trend LLM/VLM
│       ├── last_diff.md
│       └── deadlines_report.md
├── scripts/
│   ├── __init__.py
│   ├── fetch_all.py                # Tek komut canlı veri hattı orkestratörü
│   ├── fetch_fx.py                 # TCMB XML (+ Frankfurter / ER-API fallback)
│   ├── fetch_zdr_providers.py      # OpenRouter ZDR + sağlayıcı yargı bölgeleri
│   ├── fetch_prices.py             # OpenRouter model fiyatları + geçmiş + diff
│   ├── fetch_models_catalog.py     # models.dev + LiteLLM multimodal/cache/batch
│   ├── fetch_hf_local.py           # Hugging Face GGUF & VRAM hesaplayıcı
│   ├── validate_data.py            # AGENTS.md + snapshot + bundle doğrulayıcı
│   ├── build_dashboard_data.py     # GitHub Pages kompakt veri paketleyici
│   ├── fp_cli.py                   # 15 alt komutlu sıfır bağımlılıklı CLI
│   └── check_deadlines.py          # Kampanya, fiyat & LiteLLM emeklilik takibi
├── tests/
│   └── test_radar.py
└── .github/
    └── workflows/
        ├── ci.yml                  # Python validation + bundle sync + node --check + unittest
        └── update-radar.yml        # Her Pazartesi 06:00 UTC otomatik OpenRouter & deadline güncelleme
```

---

## 14. Alıntılar Antolojisi & Resmî Kaynakça İndeksi

Depodaki tüm karar kurallarını ve hesaplamaları şekillendiren seçkin ilkeler ile birincil resmî dokümanlar (`checked_at: 2026-12-25` itibarıyla doğrulanmış URL indeksi):

### Seçkin Mühendislik, Ekonomi ve Gizlilik İlkeleri

| Kategori | Alıntı | Kaynak / Yazar | Repodaki Karşılığı |
| :--- | :--- | :--- | :--- |
| **F/P & Ekonomi** | *"Fiyat ödediğiniz şeydir; değer ise karşılığında aldığınız şeydir."* | Warren Buffett (2008) | `$/1M` yerine `$/task` + AA Kalite |
| **F/P & Ekonomi** | *"Bir ölçüt hedef hâline geldiğinde, artık iyi bir ölçüt olmaktan çıkar."* | Goodhart Yasası (1997) | Liste fiyatı tuzağına karşı Pareto sınırı |
| **F/P & Ekonomi** | *"Veri olmadan, yalnızca fikri olan başka bir kişisiniz."* | W. Edwards Deming | Canlı JSON snapshot + birim testler |
| **F/P & Ekonomi** | *"Ölçemediğiniz şeyi yönetemezsiniz."* | Peter Drucker (yaygın atıf) | Başabaş kur ve `%20 KDV` hesabı |
| **F/P & Ekonomi** | *"Ölçüp sayılarla ifade edemediğiniz sürece bilginiz yetersizdir."* | Lord Kelvin (1883) | `fp_cli.py estimate` & `arbitrage` |
| **F/P & Ekonomi** | *"Bedava öğle yemeği diye bir şey yoktur."* | Milton Friedman (1975) | Toplayıcılarda breakage & çarpan ekonomisi |
| **Maliyet Mühendisliği** | *"Erken optimizasyon tüm kötülüklerin köküdür — ancak kritik %3'te fırsatları kaçırmamalıyız."* | Donald Knuth (1974) | Prompt Caching + Batch %50 + Session-sticky routing |
| **Maliyet Mühendisliği** | *"Sadelik, güvenilirliğin ön koşuludur."* | Edsger W. Dijkstra (1975) | Kontrolsüz ajan bağlam şişmesini önleme |
| **Maliyet Mühendisliği** | *"Her problem bir soyutlama katmanı daha eklenerek çözülebilir — çok fazla soyutlama hariç."* | David Wheeler | Gateway komisyonu vs. self-hosted LiteLLM |
| **Gizlilik & KVKK** | *"Bir ürün için ödeme yapmıyorsanız, ürün sizsiniz."* | Andrew Lewis (2010) | Ücretsiz API katmanlarında veri eğitimi riski |
| **Gizlilik & KVKK** | *"Güvenlik bir ürün değil, bir süreçtir."* | Bruce Schneier (2000) | Sürekli `zdr_endpoints.json` & politika denetimi |
| **Gizlilik & KVKK** | *"Tamamen kendiniz yazmadığınız koda güvenemezsiniz."* | Ken Thompson (1984) | Sözleşmesel ZDR vs. yerel çıkarım; gri pazar yasağı |
| **Gizlilik & KVKK** | *"Gizlilik hakkına önem vermemek, saklayacak bir şeyin olmadığı için ifade özgürlüğüne önem vermemek gibidir."* | Edward Snowden (2015) | PII maskeleme ve KVKK m. 9 uyumu |
| **Yerel LLM & Sistemler** | *"Yazılımı gerçekten ciddiye alan insanlar kendi donanımlarını üretmelidir."* | Alan Kay (1982) | Ollama / `llama.cpp` / vLLM ile tam veri egemenliği |
| **Yerel LLM & Sistemler** | *"Bir doğru ölçüm, bin uzman görüşüne bedeldir."* | Grace Hopper | GGUF `bpw` + KV cache `Q8_0` VRAM hesabı |
| **Yerel LLM & Sistemler** | *"İşleyen karmaşık bir sistem, istisnasız olarak işleyen basit bir sistemden evrilmiştir."* | John Gall (1975) | 0 TL'den `$100+`'a kademeli Harcama Playbook'u |
| **Yerel LLM & Sistemler** | *"Tek bir işi iyi yapan ve metin akışlarıyla birlikte çalışan programlar yazın."* | Doug McIlroy | Saf stdlib, `--json` çıktılı 15 alt komutlu CLI |
| **Kariyer & Büyüme** | *"Bilgiye yapılan yatırım en yüksek faizi öder."* | Benjamin Franklin (1758) | Öğrenci indirimleri & doğrulama rehberi |
| **Kariyer & Büyüme** | *"Varsayılan olarak hayatta kal (Default Alive)."* | Paul Graham (2015) | API faturası yakmadan startup kredisi stratejisi |

### Resmî Kaynakça İndeksi

| Alan | Resmî Kaynak | Kullanım / Doğrulanan Kapsam | `checked_at` |
| :--- | :--- | :--- | :---: |
| **Benchmark & Kalite** | [Artificial Analysis](https://artificialanalysis.ai/) | AA Kalite Endeksi & `$/task` metodolojisi | `2026-12-23` |
| **API Caching & Batch** | [Anthropic Prompt Caching](https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching) | `%90` / `0,025×` cache okuma, TTL & Batch birleşimi | `2026-12-25` |
| **API Caching & Batch** | [OpenAI Prompt Caching](https://platform.openai.com/docs/guides/prompt-caching) | Prefix cache & Batch `%50` kuralları | `2026-12-25` |
| **API Caching & Batch** | [Google Gemini Caching](https://ai.google.dev/gemini-api/docs/caching) | Implicit/explicit context caching | `2026-12-25` |
| **Model Routing** | [LMSYS RouteLLM](https://github.com/lm-sys/RouteLLM) | Ucuz→sınır yönlendirme kalite/maliyet bulguları | `2026-12-25` |
| **Resmî Döviz Kuru** | [TCMB `today.xml`](https://www.tcmb.gov.tr/kurlar/today.xml) | Resmî USD/EUR/GBP döviz satış kurları | `2026-12-23` |
| **Fiyat & ZDR Verisi** | [OpenRouter Models & ZDR](https://openrouter.ai/docs/features/privacy-and-logging) | Model kataloğu, ZDR uç noktaları & CSAM istisnası | `2026-12-23` |
| **Çoklu Sağlayıcı** | [`models.dev`](https://models.dev/api.json) · [LiteLLM](https://github.com/BerriAI/litellm) | 330+ sağlayıcı, cache/batch/multimodal/emeklilik | `2026-12-23` |
| **Kurumsal ZDR** | [AWS Bedrock Data Protection](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html) | Native `Data Retention Mode: none` | `2026-12-23` |
| **Kurumsal ZDR** | [Vertex AI Data Governance](https://cloud.google.com/vertex-ai/generative-ai/docs/data-governance) | `disableCache: true`, AUP log & Grounding | `2026-12-23` |
| **Kurumsal ZDR** | [Azure OpenAI Abuse Monitoring](https://learn.microsoft.com/en-us/azure/ai-services/openai/concepts/abuse-monitoring) | `Modified Abuse Monitoring` & 30 gün varsayılan | `2026-12-23` |
| **KVKK Mevzuatı** | [KVK Kurumu](https://www.kvkk.gov.tr) | 6698 sayılı Kanun m. 9 & 5 iş günü bildirimi | `2026-12-25` |
| **Yerel Çıkarım** | [Ollama](https://ollama.com/) · [llama.cpp](https://github.com/ggml-org/llama.cpp) · [Hugging Face](https://huggingface.co/models) | GGUF kuantizasyonu, KV cache `q8_0` & trendler | `2026-12-23` |

---

## 15. Sık Sorulan Sorular (SSS)

1. **App Store neden Claude Pro'da ucuzken Claude Max'te pahalı?**  
   App Store TL fiyatları yerel kademelere sabitlenir. `Claude Pro` (`₺999,99`) için başabaş kur `₺41,67`'dir; kur bunun üzerindeyken App Store ucuzdur. `Claude Max` (`₺6.999,99`) için başabaş kur `₺58,33`'tür; `51,42` kurda Web (`~₺6.170`) daha ucuzdur.
2. **DeepSeek V4.1 Flash açık ağırlığını güvenle nasıl kullanabilirim?**  
   Resmî Çin uç noktası yerine ABD/AB merkezli ZDR garantili açık ağırlık hostlarını (ör. DeepInfra/Fireworks/Together + sözleşme doğrulaması) veya yerel donanımı (`Ollama` / `vLLM`) tercih edin.
3. **Prompt Caching ve %50 Batch API indirimleri birlikte çalışır mı?**  
   Anthropic resmî dokümantasyonu cache çarpanlarının Batch API `%50` indirimiyle **üst üste bindiğini** doğrular (eşzamanlı işlemlerde *best-effort*). Diğer sağlayıcılarda batch içi caching davranışını güncel API dokümanından doğrulayın.
4. **Ücretsiz Google AI Studio ile ticari proje geliştirilir mi?**  
   AB/AEA/UK dışındaki ücretsiz katmanda veriler model eğitiminde kullanılabilir ve insan incelemesine girebilir. Hassas veya müşteri verili ticari projelerde Cloud Billing bağlı ücretli katman veya Vertex AI kullanın.
5. **Yerel LLM'de bağlamı büyütünce neden aniden VRAM taşıyor?**  
   KV cache bağlam uzunluğuyla doğrusal büyür. 8B modelde 32K bağlam tek başına FP16'da `~4 GB` tüketir; `OLLAMA_KV_CACHE_TYPE=q8_0` veya llama.cpp `--cache-type-k q8_0 --cache-type-v q8_0` kullanarak bunu yarıya indirebilirsiniz.
6. **Bu veriler nasıl güncel tutuluyor?**  
   [`.github/workflows/update-radar.yml`](.github/workflows/update-radar.yml) her Pazartesi `06:00 UTC`'de OpenRouter fiyatlarını çekip fark raporunu, kampanya son tarih raporunu ve dashboard paketini otomatik günceller; her PR'da [`ci.yml`](.github/workflows/ci.yml) `AGENTS.md` kurallarını ve test paketini doğrular.

---

Katkı kuralları için [`AGENTS.md`](AGENTS.md) ve [`CONTRIBUTING.md`](CONTRIBUTING.md) dosyalarına bakın. Lisans: [MIT](LICENSE).

---

<p align="center">
  <em>“İnsan bu dünyaya ilim ve dua vasıtasıyla tekemmül etmek için gelmiştir.”</em><br>
  <sub>— Bediüzzaman Said Nursî</sub>
</p>
