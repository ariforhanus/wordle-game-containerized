# Wordle — Önceliklendirilmiş geliştirme ve production hazırlık listesi

Bu liste `develop` tabanı üzerindeki değişiklikler ve `VALIDATION.md` sonuçları esas alınarak güncellendi. `[x]` yalnızca uygulanmış ve yerelde doğrulanmış işi gösterir; production kurulumu veya başarılı uzak CI anlamına gelmez. Kısmen mevcut özelliklerin yeni kabul koşulları açık bırakıldı.

Önerilen geliştirme sırası: **süre adaleti → toplam puan sıralaması → dil bazlı streak → veri modeli/performans → günlük oyun UX/erişilebilirlik → mevcut dillerin kelime rotasyonu → hesap/operasyon politikaları**. Kullanıcının son kararıyla yeni dil ekleme ertelendi. CI ve yayın güvenliği engelleri bu sıraya paralel çözülür ve production çıkışını engeller. Yerel uygulama/test adımları ile dış ortamda gereken doğrulamaları ayrı izliyoruz.

## PR #4 — Bağımlılık güvenliği ve uzak E2E engelleri

Kapsam: `feat/en-tr-dictionary-refresh`; PR #4 **taslak**, hedef **develop**. Bu
kontrol noktası önceki sözlük sonuçlarını değiştirmez; tam komutlar ve sınırlar
`VALIDATION.md` içindedir. Yeni push sonrası uzak işlerin gerçek durumları mevcut
[PR #4 açıklamasında](https://github.com/ariforhanus/wordle-game-containerized/pull/4)
ayrı ayrı güncellenir; yerel başarı uzak CI başarısı sayılmaz.

- [x] `i18next 24.2.3 → 26.3.4` ve geçişli `ws 8.22.2 → 8.23.0` için ilk düzeltilmiş uyumlu sürümleri seç; diğer paketleri/word pool'ları değiştirme. Temiz kurulum ve tam `npm audit`: **0 açık**; force/override/bastırma yok.
- [x] Sözlük/casing/cevap-tahmin ayrımını koru: **27 pipeline + 14 importer + 147 frontend + 24 production/cache** testi; TypeScript ve release build geçti. Bu tur backend testi yeniden çalıştırılmış sayılmıyor.
- [x] Gerçek Nginx ve backend ile **24 desktop/mobile Chromium** testi geçti; KÖPEK/EKMEK offline seçimi/kazanması ve yönlendirme regresyonu dahil. Kelime dosyaları, raporlar ve orijinal yedekler byte düzeyinde aynı.
- [x] Önceki hosted E2E iptalini incele: sağlayıcı annotation'ı **15 dakika job timeout**; 212 test/tek worker, test adımında hata/tekrarlar var. Yerelde `/themes` dizin yönlendirmesini yeniden üret ve tek satırlık Nginx fallback düzeltmesi/regresyon kontrolü ekle. Dört mevcut tarayıcı projesini ayrı job'lara böl; timeout/test/retry/güvenlik kontrollerini azaltma; line reporter ve iptalde artifact desteği ekle.
- [x] İlk yeni hosted push/PR koşularını gerçekten incele: `6066142` için frontend/backend/preview geçti (backend **267 test**); dört E2E ve security başarısızdı, iptal değildi. Nginx ortak-IP `429` fixture çakışması ve Jammy glibc **CVE-2026-136270** ayrı kök nedenler olarak kaydedildi.
- [x] Production/preview kotalarını değiştirmeden yalnızca işlevsel E2E imajında dry-run accounting kullan. Önce gerçek kota ile `401+429`, sonra fixture ile yalnızca `401` gerektiren ayrı Nginx kapısı ekle; iki yerel probe geçti. Backend rate-limit testlerini/429 UI vakalarını kaldırma.
- [x] Yalnızca mevcut üç glibc paketini apt kurulumunda yenile; yerel gerçek paket/JRE kontrolü `libc-bin`, `libc6`, `locales` **2.35-0ubuntu3.19** ve çalışan Java 21 doğruladı. Image taramasını bastırma; yeni hosted image/Trivy ve tam tarayıcı sonuçlarını PR açıklamasında ayrıca doğrula.
- [x] `968ec13` için iki hosted koşuda da frontend/backend/preview ve dört E2E işi geçti: toplam **200 tarayıcı testi başarılı, 12 özel SMTP/outbox-harness testi atlandı**, hata/flaky/iptal yok. Backend image/JAR HIGH/CRITICAL taraması temiz; security işi yalnızca ardından açığa çıkan frontend Alpine taramasında başarısızdı (27 bulgu, 14 paket).
- [x] Frontend ve E2E runtime'ında yalnızca raporlanan 14 Alpine paketine üretici yamalarını uygula; gerçek yerel upgrade ve `nginx -t` geçti. Nginx/Alpine sürümü, USER 101, production kota/başlıkları ve scanner eşikleri korunuyor. Bu son paket düzeltmesinin yeni uzak sonuçları PR açıklamasında ayrıca kaydedilir; önceki yeşil sonuçlarla karıştırılmaz.
- [x] Nihai uygulama revizyonu **1b23ac2** için push **49002635591** ve PR **49002641264** CI sonuçlarını loglarıyla doğrula: iki koşuda da **8/8 iş geçti**; başarısız/iptal/atlanan iş yok. **267 backend**, **147 frontend**, **27+14 sözlük**, **24 production/cache** ve **200 tarayıcı** testi geçti; **12 özel SMTP/outbox-harness testi atlandı ve bu koşularda doğrulanmış sayılmıyor**. İki image/JAR taraması HIGH/CRITICAL açısından temiz, npm audit sıfır açık. Bu son kayıt yalnızca belge değişikliğidir; belge-head CI sonucu ayrıca PR açıklamasında takip edilir.
- [ ] **PR #3 hâlâ OPEN** (`feat/dictionary-pipeline@2f0e7db`); bağımlılık kaldırılmadı, rebase/merge yapılmadı. Birleştirildikten sonra güncel develop üzerine dikkatli rebase ve insan incelemesi gerekir; bu görev PR #3'ü birleştirmez.
- [ ] Editoryal sözlük incelemesini ve başarısız/doğrulanmamış hosted kapıları insan incelemesiyle kapatmadan PR #4'ü hazır/merge edilmiş kabul etme. Main/develop değişmedi, deploy yok.

## EN/TR kaynaklardan sözlük yenileme ve orijinal yedekler

Kapsam: PR #3 henüz açık olduğundan `2f0e7db` üzerinden ayrı `feat/en-tr-dictionary-refresh`; önce PR #3 birleşmeli, sonra içerik commit'i güncel develop üzerine alınmalı. PR #3 dalı değiştirilmedi.

- [x] Orijinal dört TXT'yi `words/*.txt.backup` adlarıyla koru; SHA-256 ve Windows-autocrlf testleriyle birebir doğrula. Eski duplicate baseline'ı da koru; yedekler uygulama/public çıktısına girmesin.
- [x] ESDB/SCOWL ve Kaikki/Vikisözlük kaynaklarını Python ile işle; kaynak sürüm/hash, isteğe bağlı wordfreq 3.1.1, atıflar ve açık filtre politikasını kaydet. Runtime'a yeni API/Python bağımlılığı ekleme.
- [x] Yeni EN 1.266 cevap / 9.088 tahmin; TR 1.823 cevap / 11.130 tahmin üret. NFC/Türkçe casing, metadata/yaygınlık filtresi, benzersizlik ve cevap⊆tahmin kurallarını doğrula. Yeni listelerin isimlerini koru ve pipeline ile eşitle.
- [x] EN varyant/çekim parser eksiklerini ve TR çekimli fiil kategorilerini düzelt; hatalı geniş “eskimiş” kategorileriyle İPTAL/TAKAS gibi güncel kelimeleri eleme. 13 incelenmiş nadir homografı gerekçeleriyle cevap listesinden ertele; tahmin havuzunda koru. İnceleme yöntemi ve sınırlar: `content/dictionaries/QUALITY_REVIEW.md`.
- [x] KÖPEK/EKMEK kaybını kaynak anlamlarına kadar izle; ek argo/hakaret/ağız/nadir anlamın normal anlamı elemesini her iki dilde anlam bazlı filtreyle düzelt. Tahmin listeleri ve açık cevap dışlamalarını koru; eski sürümde başarısız regresyonu ve iki kelime için gerçek offline tarayıcı testlerini ekle.
- [x] 14 Python, 27 pipeline, 147 frontend, 24 production/cache, 267 backend ve 24 desktop/mobile Chromium E2E testi geçti. Aynı kaynaklardan dosya/rapor tekrarı birebir; offline atıflar da doğrulandı. Komutlar VALIDATION.md'de.
- [ ] Otomatik filtrelenmiş cevap havuzlarının editoryal/dilsel incelemesini tamamla; bütün kelimelerin insan tarafından onaylandığı iddia edilmiyor.
- [ ] PR #3 bağımlılığı ve develop üzerine yeniden tabanlama/insan incelemesi tamamlanmadan merge etme. Deploy yapılmadı.

## PR #3 — Deterministik sözlük pipeline'ı ve cache sürümleme

Kapsam: PR #2'nin birleştiği doğrulanarak `develop@048c2e6` üzerinden `feat/dictionary-pipeline`; hedef develop.

- [x] Mevcut backend `src/main/resources/words/` dosyalarını tek kaynak belirle; kök ve frontend public kopyalarını byte düzeyinde, deterministik üret. Check-only modunda drift'i hata yap; içerik/sıra/encoding değişmesin.
- [x] EN/TR beş harf/alfabe, Türkçe casing, UTF-8/NFC/LF, eksik/boş dosya, cevap⊆tahmin ve duplicate kontrollerini ekle. Mevcut 14 Türkçe tekrarını açık baseline ile koru ve raporla.
- [x] Yerel npm build/test/dev ve CI kontrollerini bağla; frontend Docker context girdilerini tamamla. Maven mevcut canonical kaynakları doğrudan paketlemeye devam etsin.
- [x] Sözlük-only değişikliklerin worker/cache sürümünü değiştirmesini; deterministik hash, eski cache temizliği, offline güncel okuma ve API/private-data dışlamasını regresyon testleriyle doğrula.
- [x] 25 pipeline (Windows-autocrlf checkout dahil), 147 frontend, 24 production/cache, TypeScript/build, 267 backend ve 20 desktop/mobile Chromium E2E kontrolü geçti. Tüm sözlük dosyaları develop ile byte düzeyinde aynı; sonuçlar VALIDATION.md'de.
- [ ] Tam frontend Docker image build'ini yeterli disk bulunan ortamda doğrula: bu oturumda VFS disk sınırı nedeniyle tamamlanamadı. Yerel release build/E2E başarısı ayrı; hosted CI, staging ve production sonucu değildir.

## PR #1 sonrası — offline cevap havuzu, 2026-11-11

Kapsam: `develop@7d70f57` üzerinden `fix/offline-curated-answers`; yeni PR hedefi develop.

- [x] EN/TR offline practice cevaplarını mevcut `words_<lang>.txt` cevap havuzundan seç; tahminleri `words_<lang>_possible.txt` ile doğrulamaya devam et. Locale-aware normalizasyon, tekrar temizliği ve seçilen cevabın tahmin setine dahil edilmesini koru.
- [x] Cevap dosyalarını release/offline cache'e ekle; backend kaynaklarıyla birebir eşitliklerini test et. Eksik/boş/geçersiz/erişilemeyen cevap dosyasında mevcut hata/Retry akışını göster; geniş tahmin havuzuna veya başka dile geçme.
- [x] 147 frontend, TypeScript/build, 12 worker/artifact ve 20 desktop/mobile Chromium E2E kontrolü geçti. Gerçek ağ kesilmesiyle EN/TR curated cevapla kazanma dahil; ayrıntılar VALIDATION.md'nin yeni checkpoint'inde. Merge/deploy yapılmadı.

## Son odaklı PR inceleme düzeltmeleri — 2026-11-11

Bu tur yalnızca A–D inceleme bulguları ve yakın entegrasyonları kapsar. CI bütçesi/runner araştırması talep dışıdır; aşağıdaki eski altyapı kapıları bu tur uygulama hatası olarak değerlendirilmez.

- [x] **A:** Practice kelime/sözlük yanıtlarını aynı request generation ile sınırla; eski success/error/finally yanıtlarını, dil/round değişimini ve unmount'u koru. Seçili dilde offline fallback/retry ve aynı cevapla yeni tur test edildi.
- [x] **B:** useGame submit ve mode toggle yan etkilerini state updater dışına taşı; Strict Mode tekil callback/bildirim, timer reset/unmount temizliği ve fiziksel klavye dil değişimini test et.
- [x] **C:** Hard Mode'da yeşil/sarı kopyalardan öğrenilen minimum harf sayısını uygula; satırlar arasında maksimumu al, grileri sayma. Mevcut konum kurallarını koru; EN/TR regresyonları eklendi.
- [x] **D:** Rename/JWT yetki/UI hatası yeniden üretilemedi. Immutable ID, DB'den güncel principal/rol/authVersion ve getMe akışı korunuyor; iki gerçek DB/HTTP testi eski adın tekrar kullanımını, audit ve oturum iptalini doğruladı. Token yenileme/ek davranış eklenmedi.
- [x] Tam backend 267, frontend 134 ve build/worker 8 geçti. Güncel hedefli E2E sonucu ve tam komutlar VALIDATION.md'de; eski geniş koşular bu tur yeniden çalışmış sayılmaz.

## Son teknik kabul — 2026-11-11

Kapsam: kalan hesap/tema erişilebilirliği, yerel teknik doğrulama ve `fix/security-game-integrity` dalının tamamının son incelemesi. Yeni dil, tanım, tema, mobil uygulama veya mikroservis eklenmez. PR hedefi **develop**; main'e otomatik merge ve deploy yapılmaz. Production çalışmaları kullanıcı kararıyla **ertelendi**; aşağıdaki açık altyapı işleri tamamlanmış sayılmaz.

- [x] Hesap/profil/tema/yönetici kontrollerine erişilebilir adlar, gerçek etiketler, klavye odağı, modal Escape/Tab/geri dönüşü, yükleme/hata/retry ve açık/koyu kontrast düzeltmelerini uygula.
- [x] Gerçek PostgreSQL'de yönetici rol değiştirme ile outbox retry arasındaki ters kilit sırasını regresyon testiyle doğrula ve sabit kullanıcı-ID sırasıyla gider.
- [x] Güvenlik taramasında bulunan bağımlılık açıklarını desteklenen Spring Boot BOM'u ile gider; eski şifreli V9 outbox payload'ının okunmasını ve tüm migration/testleri doğrula.
- [x] Son tarayıcı/operatör kontrollerini sonuçlarıyla kaydet ve tüm diff incelemesini tamamla: `VALIDATION.md`, `docs/FINAL_BRANCH_REVIEW.md`. `develop`, main’in `b1fb004` commit’inden oluşturuldu; PR hedefi develop, otomatik merge/deploy yok.

Bilinen açık **kod seviyesi engel yok**. Sıradaki iş insan incelemesi ve gerekli uzak CI sonuçlarıdır; aşağıdaki altyapı/staging/production ve manuel erişilebilirlik işleri ayrı, ertelenmiş kabul kapılarıdır. Paylaşılan yerel `.env` fixture değerleri bu tur değiştirilmedi; secret taraması istisnaları `VALIDATION.md` içinde açıkça kayıtlıdır.

## P0.1 — Günlük oyun süresi ve adalet

Mevcut temel: oyun kaydı Start isteğinde sunucuda oluşturuluyor; skor süresi kalıcı `started_at` üzerinden hesaplanıyor. Ekran salt okunur durum sorgusuyla Start, Resume ve kayıtlı sonuç durumlarını ayırıyor. Aşağıdaki işler bu temeli koruyarak tamamlanacak.

- [x] Günlük oyun yalnızca açık Start eylemiyle başlasın; sayfayı açma, durum sorgulama veya dil değiştirme oyunu başlatmasın. Backend, frontend ve E2E testleriyle doğrula.
- [x] Oyun başladıktan sonra süre sekme/sayfa kapatılsa, cihaz değişse veya bağlantı kesilse bile işlemeye devam etsin; Resume `started_at` değerini yenilemesin. Mevcut sunucu tarafı süre hesabını koru ve regresyon testleri ekle.
- [x] Start ve Resume ekranlarını ayır; başlangıçtan sonra sürenin durmadığını Start öncesinde açıkla. Durum sorgusuyla mevcut oyunu bul; sorgu yeni oyun yaratmasın.
- [x] Eşzamanlı Start/Resume, farklı oturumlar/cihazlar, yinelenen istekler ve yanıt kaybında aynı oyun ve tek skor garantisini birlikte test et; mevcut satır kilidi ve idempotency kontrollerini koru.
- [x] Uygulama zaman diliminde gece yarısı geçişini test et: gece yarısından önce başlayan oyun, sonra gelen tahmin/retry, eski oyunun süresi ve sonraki günün oyunu. Tamamlama/kapanma politikasını açıkça belgele; puzzle günü, skor günü ve sıralama tutarlı olsun.

## Ertelenen altyapı / staging / production işleri (önceki P0.2)

Bu maddeler kod TODO’sundan ayrıdır ve kullanıcı kararıyla ertelenmiştir. Yerel test başarısı bunları kapatmaz; production çıkışı için ayrıca doğrulanırlar.

- [ ] Açığa çıkmış canlı veritabanı, yönetici ve JWT kimlik bilgilerini yetkili production ortamında döndür; eski bilgilerin artık çalışmadığını doğrula.
- [ ] GitHub runner/hesap yürütme engelini çöz ve zorunlu uzak kontrolleri geçir. 2026-11-11: test edilen `12d3b28` için push `42976079101` ve PR `42976248845` başarısız; backend/frontend/E2E/preview adım listeleri boş, security atlandı, backend log’u yok (404). Uygulama test hatası olarak yorumlanmadı; sağlayıcı/hesap kök nedeni araçta görünmüyor. PR #1 develop hedefli taslak; merge bu kapı çözülene kadar bekliyor.
  Kullanıcı Jenkins kurulumunu daha sonra kendisinin ele alacağını belirtti; bu tur CI/Jenkins yapılandırması değiştirilmedi. Çalışan ve başarılı CI koşusu yayın şartı olarak açık.
- [ ] `.github/rulesets/main.json` kurallarını GitHub ayarlarında etkinleştir; PR incelemesi ve başarılı zorunlu kontroller olmadan main'e birleşmeyi engelle. Yönetim erişimi gerekir.
- [ ] Gerçek production verisinin yetkili bir kopyasıyla migration/preflight ve rollback provasını tamamla; eski kayıtları silmeden uyumsuzlukları gider.
- [ ] Alan adı, DNS ve HTTPS yapılandırmasını belirle ve doğrula.
- [ ] Gerçek ingress zincirinde güvenilir proxy/real-IP ayarlarını ve iki limit katmanını doğrula: Caddy/Nginx ortak IP kotaları, farklı istemciler/NAT, IPv4/IPv6 ve sahte/bozuk başlıklar. Backend erişimini kısıtla ve kapasiteyi ölç. Yerel başlık testleri tamamlandı; gerçek hop aktivasyonu `docs/ABUSE_PREVENTION.md` matrisiyle açık.
- [ ] Release imajlarını staging'de doğrula; high/critical imaj taramaları, Compose/health/readiness, Nginx ve migration sonuçlarını kaydet.
- [x] Yerel SMTP TLS/AUTH kabul matrisi: sunucu adı doğrulamasını açıkça sabitle; güvenilir/güvenilmeyen ve yanlış SAN sertifikası, STARTTLS eksikliği/reddi/zaman aşımı ve AUTH reddini gerçek bağlantıyla doğrula. 17 yeni backend/DB testi ve TLS üzerinden masaüstü/mobil Chromium + Firefox kabulü geçti; yerel TLS'siz mod korundu. Ayrıntılar `docs/SMTP_SECURITY_VALIDATION.md`; gerçek sağlayıcı/staging şartı aşağıda açık.
- [ ] Production SMTP sağlayıcısı ve public URL'yi seç/yapılandır; gerçek sağlayıcıyla TLS/auth, teslimat, 4xx/5xx/timeout/ack belirsizliği, kuyruk/kapasite ve reset/doğrulama akışını doğrula. Mail hata/kuyruk yaşı/blocked/kapasite/worker tazeliği metriklerine gerçek alarm alıcısı bağla; ayrı outbox anahtar saklama/döndürme ve tüm node'larda durdurma/restore politikasını prova et. Sonra sıralı oyun için doğrulanmış e-posta şartını etkinleştir. Yerel SMTP testleri gerçek sağlayıcı kabulü sayılmaz.
- [ ] Production backup/restore ve monitoring'i devreye al; şifreli ortam dışı yedek, alarm alıcısı/log hedefi ve ölçülmüş kurtarma hedefleriyle geri yükleme provasını tamamla.
- [ ] Gerçek yedek/provider saklama sürelerini ve iletişim yolunu belirle/yayımla; geri yüklenen DB'den bağımsız silme kayıt defteri sürecini kur, eski talepleri eşleştirme ve mail token/session iptalini yetkili restore provasında doğrula. Hazırlanan runbook `docs/DATA_RETENTION.md`; otomatik dış journal ihracı henüz yok.

## P1.1 — Leaderboard kuralları

Tamamlandı: günlük sonuçlar `played_at` gününe göre; hafta/ay sonuçları oyuncu+dil bazında SQL toplamı. Eşit toplamda son galibiyet zamanı, ardından kalıcı kullanıcı ID’si kullanılır. Yerel test kanıtları `VALIDATION.md` içinde.

- [x] Daily leaderboard her dil için yalnızca ilgili günün en yüksek oyun skorlarını göstersin; puzzle günü/`played_at` ile bitiş zamanı ayrımını P0 gece yarısı kuralına bağla.
- [x] Weekly leaderboard her oyuncunun ilgili dilde hafta boyunca topladığı puanı veritabanında `SUM(score)` ile hesaplasın; her oyuncu yalnızca bir kez görünsün.
- [x] Monthly leaderboard her oyuncunun ilgili dilde ay boyunca topladığı puanı veritabanında `SUM(score)` ile hesaplasın; her oyuncu yalnızca bir kez görünsün.
- [x] Dönemleri uygulama zaman diliminde tanımla: hafta pazartesi başlasın, ay ilk gün başlasın; yarı açık `[başlangıç, bitiş)` aralıkları ve gelecek tarihli kayıtların dışlanmasını test et.
- [x] Toplam puan tie-breaker kuralını kesinleştir ve API/UI'de belgele. Öneri: toplam puan azalan, toplama dahil son galibiyet zamanı artan, kalıcı kullanıcı ID'si artan; kayıpsız toplam veri tipi, eşit zaman ve sayfalama kararlılığı test edilsin. Günlük eşitliklerde de son anahtar olarak kalıcı ID kullan.
- [x] Kayıp/0 puanlı oyunlar, az maçlı oyuncular, bir oyuncunun çok günlük sonuçları, farklı diller, hafta/ay/yıl değişimi ve zaman dilimi sınırlarını backend testlerine ekle.
- [x] Frontend/API yanıtında günlük oyun skoru ile haftalık/aylık toplam puanı açıkça ayır; etiketleri ve dönem bilgisini çevir. Tek oyuncunun tek satır göründüğünü frontend ve E2E testleriyle doğrula.

## P1.2 — Dil bazlı streak

Tamamlandı: `played_at` tabanlı SQL streak hesabı dil bazında bağımsızdır. Bugün oynanmamışsa dün biten seri aktiftir; bugünkü kayıp yalnızca aynı dilin serisini sıfırlar. Profil ve oyun sonunda seçili dilin current/best bilgisi; sıralamada seçili dilin current streak’i gösterilir.

- [x] Her dil için ayrı current streak ve best streak hesapla; sabit iki dil varsayımı kullanma. Veritabanındaki `played_at` tarihini esas al, istemci saatine güvenme.
- [x] Bir dilde kaybetmek veya oynamamak yalnızca o dilin serisini etkilesin. Bugün henüz oynanmayan dilde dünün serisinin ne zamana kadar aktif kaldığını açıkça tanımla.
- [x] Aynı gün birden fazla dil, bir dilde galibiyet/diğerinde kayıp, gün atlama, eski kayıplar, gece yarısı ve boş geçmiş senaryolarını test et.
- [x] Profil, oyun sonu ve leaderboard'da seçili dilin current/best streak bilgisini kullan; API sözleşmesini ve çevirileri birlikte güncelle.
- [x] Backend hesaplarını frontend gösterimi ve dil değiştirme E2E testleriyle doğrula; geçmiş sonuçların doğru dil serisine katıldığını kontrol et.

## P1.3 — Veritabanı doğruluğu, tasarım ve performans

Doğruluk constraint'leri P0/P1 özellikleriyle birlikte teslim edilir; aşağıdaki ölçüm ve optimizasyonlar sorguların yeni biçimi netleştikten sonra yapılır.

- [x] `daily_games.guesses TEXT` modelini ayrı tahmin tablosu ve JSONB ile karşılaştır; en fazla altı tahmin, sıra/tekillik, atomiklik, kilitleme, sorgu ihtiyacı ve migration maliyetini belgeleyen karar kaydı yaz. Ölçüm/gerekçe olmadan model değiştirme.
- [x] Yeni daily/weekly/monthly sorgularını temsilî büyüklükte test verisiyle `EXPLAIN (ANALYZE, BUFFERS)` kullanarak ölç; veri hacmi, plan, buffer ve süre sonuçlarını kaydet. Production üzerinde izinsiz yük çalıştırma.
- [x] Dil, `played_at`, oyuncu, kazanma filtresi ve aggregate sorguları için indeksleri değerlendir; önce/sonra planları, yazma maliyeti ve migration etkisini karşılaştır.
- [x] Profil/istatistik ve leaderboard streak sorgularında gereksiz tüm geçmişi uygulama belleğine yüklemeyi kaldır; SQL aggregate/projection veya gerekçelendirilmiş özet yaklaşımı kullan. Kaynak verinin doğruluğunu ve dil izolasyonunu koru.
- [x] `scores.username` tekrarını değerlendir: güncel profil adı mı tarihsel snapshot mı gösterileceğini belirle; kullanıcı adı değişimi, JOIN/denormalizasyon, silme ve eski veri tutarlılığı için karar/migration/test hazırla.
- [x] Kullanıcı+dil+gün tekilliği, tahmin sıra/limitleri, durum/skor ilişkisi ve referans bütünlüğü constraint'lerini denetle; yeni model gerekirse ileri migration ekle, uygulanmış migration'ları değiştirme.
- [x] Migration/preflight, eşzamanlı yazma, skor oluşturma rollback'i ve yinelenen istek testlerini yeni sorgu/model kuralları için tamamla; mevcut testleri koru.

V6 dönem indeksi ve sentetik önce/sonra okuma planları tamamlandı (`docs/performance/`); WAL-logged yazma/depolama karşılaştırması da tamamlandı (`docs/performance/writes/`): 20 ölçüm, 14 ops testi geçti. Karma 1.000 skor eklemede yaklaşık %19 süre / %17,6 WAL artışı ölçüldü; kayıp-only eklemede V6 indeksi büyümüyor. Bu sentetik batch ölçümü üretim yük/kapasite garantisi değildir; production büyüklüğünde migration/kilit ve staging kapasite provası P0.2’de açık. V7 ile tahmin biçimi/sayısı, durum ve tamamlanma zamanı constraint’leri eklendi; salt okunur preflight ve bozuk geçmişte atomik migration rollback’i test edildi. Skor çakışmasında oyun güncellemesi de geri alınıyor. Oyun/skor arasındaki anlamsal eşleşme uygulama transaction’ına dayanır; doğrudan SQL yazıcılarına karşı deferred ilişki henüz yok. Denetim ve sınırlar `docs/DAILY_GAME_CONSISTENCY.md` içinde. Production veri provası P0.2’de açık. TEXT/JSONB/tablo kararı `docs/GUESSES_STORAGE_DECISION.md`, kullanıcı adı kararı `docs/SCORE_IDENTITY_DECISION.md` içinde.

## P1.4 — Günlük oyun UX ve erişilebilirlik

- [x] Kullanıcı kararı: önceki günün yarım oyunu devam ettirilemesin; gün sınırında sunucu GET/tahmin için `410 game_expired` dönsün. Eski oyunlar için Resume seçicisi eklenmeyecek; bugünün oyunu açık Start gerektirir.
- [x] Oyun sonunda seçili dilin istatistiklerini, tahmin dağılımını ve sunucunun gün/zaman dilimiyle uyumlu sonraki oyuna geri sayımı göster; gün değişiminde eski oyunu yanlışlıkla başlatma.
- [x] Günlük ve serbest oyunun farkını açıkla: sıralama, günlük hak, süre ve çevrimdışı kullanım kuralları.
- [x] Ağ hatasında yazılmış/iletilmiş tahminleri koru; retry sırasında çift tahmin oluşturma. Mevcut kayıp yanıt testine yazılmakta olan tahmin, offline/online geçişi ve yeniden bağlantı senaryolarını ekle.
- [x] Dar/yatay ekran, 200% metin büyütme, mobil klavye/tahta ve hesap/tema reflow/odak davranışını otomatik gerçek tarayıcı motorlarında doğrula.
- [ ] **Manuel:** fiziksel mobil cihaz, gerçek tarayıcı zoom’u ve OS klavyesiyle kullanılabilirlik kontrolü yap.
- [x] Reduced-motion tercihi, kalıcı renk dışı semboller, EN/TR ekran okuyucu geri bildirimi ve kör mod gizliliği; yardım/ipucu/sonuç odağı ve native klavye davranışı iyileştirildi. Açık/koyu tahta ve tuş kontrastı gerçek tarayıcıda en az 4,5:1 kontrol edildi.
- [x] EN/TR açık/koyu hesap, kurtarma, profil, mevcut temalar ve yönetici ekranlarında tam sayfa Axe, metin gradyanı kontrastı ve klavye/modal kontrollerini tamamla; otomatik kapsam `docs/ACCESSIBILITY.md` içinde.
- [ ] **Manuel:** gerçek NVDA/VoiceOver konuşma/browse-mode ve renk görme simülasyonu/kullanıcı denetimini tamamla; otomatik test WCAG sertifikası değildir.
- [x] Hesap şifre onayı hatalarında alan odağı/erişilebilir hata ilişkisini; temalı oyunda sonuç odağını, açık/koyu paylaşım kontrastını, aynı cevapla tekrar oynamayı ve kelime listesi hata/retry akışını component ve tarayıcı testleriyle doğrula. Bu otomatik kapsam tam site/gerçek yardımcı teknoloji denetimi yerine geçmez.
- [x] Yeni Start/Resume, dönem toplamları, dil streak'i ve oyun sonu akışları için backend/frontend/E2E kabul testlerini tamamla; frontend kapsamını mevcut %22,20 satır / %24,22 dal kapsamını özellikle UI hata yollarında genişlet.
- [x] Firefox genel suite: 39 geçti / 5 ayrı-fixture atlaması; son hesap/tema/yönetici erişilebilirlik tekrarında 7 geçti. Gerçek TLS/AUTH (1), senkron SMTP arızası (2) ve production Nginx/offline (2) ayrıca geçti. Dört motorun genel suite toplamı 156 geçti; ayrıntı/tekrar sınırları `VALIDATION.md` içinde. Gerçek yardımcı teknoloji/fiziksel Safari kontrolleri manuel açık.

Oyun sonu istatistikleri, tahmin dağılımı ve sunucu takvimine bağlı geri sayım tamamlandı. Sayaç bitince yalnızca bugünün durumunu kontrol etme seçeneği açılır; otomatik Start yoktur. Günlük/serbest oyun karşılaştırması EN/TR olarak iki oyun ekranına eklendi; ağ kesintisi/taslak/reconnect akışı ve erişilebilirlik/mobil geliştirme adımı tamamlandı. Dil seçimi bayrak/kod tekrarı yerine kendi adlarıyla native seçim kullanıyor; mobil kapalı menü inert ve menü simgesi fonttan bağımsız SVG. Güncel frontend kapsamı %57,69 satır / %56,50 dal. Firefox yerel koşusu geçti; kapsamlı manuel erişilebilirlik, fiziksel cihaz ve production Nginx/SMTP kontrolü açık. 320×568 / 736×320 ve %200 metin emülasyonu kontrol edildi; bu gerçek cihaz veya tam tarayıcı zoom provası değildir. Taslaklar sekme içi best-effort saklanır; API sonucu/cevap/oturum bilgisi saklanmaz, otomatik hamle kuyruğu yoktur.

## P2.1 — Mevcut dillerin kelime rotasyonu; yeni diller ertelendi

Kullanıcı kararı: **yeni dil ekleme kapsam dışı**. Aşağıdaki dil/sözlük maddeleri bilinçli ertelendi, tamamlanmış sayılmaz. EN/TR sözlük içerikleri/lisansları değiştirilmedi.

- [ ] Almanca, Fransızca ve İspanyolca desteğini dil kayıtları/API/UI üzerinden ekle; önce P1 dil izolasyonunu tamamla.
- [ ] Her dil için cevap ve geçerli tahmin sözlüklerini ayrı hazırla; kaynak, lisans, yeniden dağıtım hakkı ve attribution gereksinimlerini doğrula ve depoda belgele. Lisansı doğrulanmamış sözlük yayımlama.
- [ ] Dil bazlı harf kuralları, büyük/küçük harf dönüşümü, Unicode normalizasyonu, beş harf kuralı ve klavye düzenini tanımla; arayüz çevirilerini ve backend/frontend/E2E testlerini tamamla.
- [x] EN/TR için kullanılmamış cevap önceliği, 30 takvim günü tercihli aralık ve küçük havuzda en uzak tekrar politikası; iki yöndeki komşu tarihler, eşzamanlı instance/tarihler ve rollback testleri. Politika, indeks ölçümü ve rollout sınırları `docs/WORD_ROTATION.md` içinde.
- [x] Geçmiş günlük cevaplar önce kalıcı kayıttan okunsun; V8 sıradan UPDATE/DELETE ile kimlik/cevap değişimini engellesin. Sözlük değişikliği/arıza, eski ID, migration geçmişi ve sözlükten çıkarılmış doğru cevabın oynanabilirliği test edildi. DDL sahibi/TRUNCATE ve eski haricî yazıcı sınırları belgeli.

## P2.2 — Hesap ve operasyonel dayanıklılık

Production'ı engelleyen uygulama/aktivasyon işleri P0.2'de; burası ek politika ve ölçek gereksinimleridir.

- [x] Hesap silme/saklama davranışını EN/TR onay ekranında açıkla; aktif veri, bağlantısı kaldırılmış audit, geçici güvenlik kayıtları ve yedek sınırlarını ayır. Silme cascade/rollback/diğer kullanıcı izolasyonu, Clock tabanlı temizlik sınırları ve gerçek yedek mtime davranışı test edildi. Restore sonrası talepleri tekrar uygulama ve token iptali runbook'u hazır; gerçek süre/journal aktivasyonu P0.2'de açık.
- [x] Bot/çoklu hesap politikası ve sinyal değerlendirmesi `docs/ABUSE_PREVENTION.md` içinde hazır. Kota dolduktan sonra değişen hesap adlarıyla DB satırı büyütme yolu kapatıldı; atomik sınırlar, pencere/Retry-After, sahte başlıklar, Nginx temizliği ve EN/TR 429/retry akışı test edildi. Mevcut doğrulama/oyun kuralları korunuyor; gerçek ingress doğrulaması P0.2'de açık. Tek kişi/hesap tespiti veya otomatik ban uygulanmış sayılmaz.
- [x] SMTP/outbox değerlendirmesi `docs/SMTP_DELIVERY_DECISION.md` içinde hazır: kilit/transaction, 450 ret, son ACK kaybı ve commit aşaması abort'u test edildi. SMTP arızasında public reset yanıt kodu ayrımı kapatıldı; eski link korunuyor, doğrulamada 503/retry, güvenli hata metrikleri ve PUBLIC_URL doğrulaması eklendi. Gerçek sağlayıcı/staging P0.2'de açık; tam zamanlama gizliliği garanti edilmiyor. Kalıcı teslimat uygulaması aşağıdaki adımda tamamlandı.
- [x] Aynı Spring Boot/PostgreSQL içinde varsayılan olarak kapalı outbox modu: atomik enqueue/token semantiği, ayrı sürümlü AES-256-GCM anahtarları, lease/SKIP LOCKED worker, sınırlı retry, süre dolumu/iptal, güvenli admin inceleme/retry ve metrikler. Eşzamanlılık/crash/anahtar değişimi, V8→V9 migration rollback, gerçek SMTP ve şifreli yedek/restore testleri tamamlandı. EN/TR arayüz yeni isteğin eski linki geçersiz kıldığını açıklıyor. Uygulama yeniden başlatma/SMTP iyileşmesi tarayıcıda doğrulandı. Aktivasyon, anahtar saklama/döndürme, gerçek sağlayıcı ve alarm/staging provaları P0.2'de açık; runbook `docs/MAIL_OUTBOX.md`.
- [ ] Production büyüklüğünde staging kapasite testleri, yedek geri dönüş tatbikatı, alarm teslimatı ve release/rollback provalarını düzenli işlet. Yerel smoke testini kapasite garantisi olarak sunma.

## Tamamlanan temel çalışmalar — korunacak

- [x] Veritabanı preflight ve sürümlü migration altyapısı; eski veriyi silmeden hata provası.
- [x] CI backend/frontend/tarayıcı işleri, high/critical imaj/bağımlılık tarama tanımları ve main ruleset dosyası. Uzak başarılı koşu/ayar aktivasyonu hâlâ P0.2'de açık.
- [x] Kayıt, günlük oyun bitirme/retry/resume ve oturum iptalinin yerel doğrulaması.
- [x] Özel dosya izinleri, retention, checksum ve günlük servis içeren PostgreSQL yedekleme; izole gerçek geri yükleme provası.
- [x] Yedek/restore hata enjeksiyonu ve veritabanı oluşturmadan önce checksum doğrulaması.
- [x] Yapılandırılmış JSON loglar, iç Prometheus metrikleri ve erişilebilirlik/hata/gecikme alarm kuralları.
- [x] Transactional yönetici/hesap güvenliği audit kayıtları, 90 günlük temizlik; release/rollback ve secret rotation runbook'ları.
- [x] Tek kullanımlık, süreli, hash olarak saklanan doğrulama/reset token'ları ve sağlayıcıdan bağımsız SMTP.
- [x] İngilizce/Türkçe şifre değişimi, reset, e-posta doğrulama ve hesap güvenliği arayüzü.
- [x] Şifre değişimi/reset/logout-all ile eski oturumların iptali; PostgreSQL'de paylaşılan hesap/IP kimlik doğrulama limitleri.
- [x] Şifre onaylı hesap silme; oyun/skor/token temizliği ve audit kullanıcı referanslarının kaldırılması.
- [x] Sıralı oyuna isteğe bağlı doğrulanmış e-posta şartı; yerel SMTP capture ve tarayıcıyla reset/doğrulama akışı testleri.
- [x] Masaüstü/mobil Chromium kayıp yanıt, reload, çok sekme ve session revocation testleri; Türkçe oyun ve production Nginx/WebKit/worker testleri.
- [x] Transaction rollback, farklı eşzamanlı tahmin, JWT/CORS, SMTP timeout, token süre sınırı ve mevcut leaderboard tarih sınırı testleri.
- [x] Java/frontend coverage raporları; ölçülen kapsam ve ortam sınırları `VALIDATION.md` içinde kayıtlı.
- [x] Otomatik erişilebilirlik kontrolleri; login kontrastı, grid semantiği ve browser zoom düzeltmeleri.
- [x] Sınırlı yerel/staging yük smoke testi; eski frontend ve açık içeren PWA build zincirinin kaldırılması, yalnızca statik dosyalara çevrimdışı destek.

## Tamamlanan TODO raporları

### P0.1 / yalnızca Start ile başlama

2026-11-09: mevcut Start davranışı korundu; sayfa açma, dil değiştirme, reload/remount ve salt okunur durum isteklerinin oyun başlatmadığı üç katmanda test edildi. Backend testi, açık Start isteğine kadar puzzle/oyun/skor tablosunda kayıt oluşmadığını ve başlangıç zamanının sunucunun Start anı olduğunu doğruluyor. Frontend testi tıklamadan önce API çağrısı yapılmadığını; gerçek tarayıcı testi dil değişimi/reload sonrası da başlangıç POST isteği gönderilmediğini doğruluyor.

Doğrulama sırasında bulunan tahta animasyonu zamanlayıcı sızıntısı giderildi; normal animasyon ve unmount temizliği için iki test eklendi. Tam backend suite: **63 geçti**; frontend suite: **11 geçti**; build edilmiş worker: **8 geçti**; production Nginx masaüstü/mobil Chromium hedefli E2E: **4 geçti**. TypeScript/production build ve `git diff --check` geçti. Bu tur uzak CI'nin geçtiğini veya bütün tarayıcıların tekrar çalıştırıldığını göstermez; ayrıntılar `VALIDATION.md` içinde.

### P0.1 / kapalı sayfa ve Resume süresi

2026-11-09: mevcut sunucu süre hesabı değiştirilmeden ikinci TODO doğrulandı. İngilizce ve Türkçe PostgreSQL testleri, oyun isteği olmadan ilerleyen sunucu saati sonrası yeni oturum token'ıyla üç Resume isteğinin aynı oyun/başlangıç zamanını koruduğunu doğruluyor. Tamamlama süresi ve veritabanındaki `duration_ms` bağlantısız dönemi içeriyor; bitmiş oyuna dönüş süreyi değiştirmiyor ve ikinci skor oluşturmuyor.

Frontend testleri, unmount sırasında yerel interval'in temizlendiğini, yeniden açıldığında güncel sunucu `elapsedMs` değerinden devam edildiğini ve bitmiş oyun süresinin sabit kaldığını doğruluyor. E2E testi sayfayı kapatıp ilk tarayıcı bağlamını offline yapıyor; gerçek bekleme aralığından sonra kimlik bilgileri taşınmış yeni bir bağlamda aynı oyuna devam edildiğini ve sunucu süresinin arttığını kontrol ediyor. Bu yeni bağlam fiziksel cihaz testi yerine sayılmaz.

Son koşu: **65 backend**, **13 frontend**, **8 build edilmiş worker** ve production Nginx üzerinde **4 masaüstü/mobil Chromium E2E** testi geçti; TypeScript/production build ve `git diff --check` geçti. Bu tur uygulama davranışı veya migration değiştirilmedi; testler ve dokümantasyon eklendi. Uzak CI başarısı, Firefox ve fiziksel cihaz kontrolleri açık kalıyor.

### P0.1 / ayrı Start ve Resume ekranları

2026-11-09: `GET /api/v1/daily/games?lang=...` salt okunur durum sorgusu eklendi. Yeni oyun Start ile POST edilir; mevcut oyun Resume ile GET üzerinden açılır; tamamlanmış oyunda kayıtlı sonuç görüntülenir. Eski skor kaydı olup oyunu olmayan kullanıcı yeniden başlatamaz. İngilizce/Türkçe ekranlar süre kuralını butondan önce açıklar; Resume süreyi sıfırlamaz. Yükleme sırasında başlangıç kapalıdır; sorgu hatası yalnızca kontrolü tekrar denemeyi sunar. Geç gelen eski dil yanıtları yok sayılır. Aktif oyun dışındaki klavye dinleyicisi kaldırılarak butonların doğal Enter davranışı korundu.

Son doğrulama: **68 backend**, **17 frontend**, **8 build edilmiş worker**, **22 farklı masaüstü/mobil Chromium E2E** ve **4 seçili WebKit E2E** senaryosu geçti. E2E sonuçları bölünmüş koşulardan tekil senaryo sayılarıdır; tekrar koşuları ayrıca sayılmadı. Türkçe uyarı ve Resume metni son build üzerinden tekrar doğrulandı. Ağ hatası enjekte eden testte WebKit interception sınırı nedeniyle yalnızca o senaryoda service worker engellenir; gerçek Start/Resume, sonuç ve offline testleri worker açıkken çalışır. İlk ortam açılışı disk dolması nedeniyle başarısız oldu; eski test JAR/önbellekleri temizlenip ortam yeniden kurulduktan sonraki sonuçlar esas alındı.

Backend önce, frontend sonra yayımlanmalı; API sözleşmesi ve dağıtım sırası `OPERATIONS.md` içinde. Migration gerekmedi; sunucunun süre/skor hesabı değişmedi. Uzak CI'nin başarıyla çalışması, Firefox ve fiziksel cihaz doğrulamaları hâlâ açık.

### P0.1 / eşzamanlı oturum ve tekrar istekleri

2026-11-09: mevcut PostgreSQL tekillik/satır kilidi davranışı üretim kodu değiştirilmeden genişletilmiş kabul testleriyle doğrulandı. İngilizce/Türkçe testleri farklı JWT oturumlarının önce aynı `not_started` durumunu görmesini, dört eşzamanlı Start'ın aynı kaydı döndürmesini ve ardından karışık Start/Resume/durum okumalarının başlangıç zamanını değiştirmemesini kontrol ediyor. Farklı eşzamanlı tahminlerde bir istek kabul ediliyor, diğeri 409 alıyor; retry kabul edilmiş tahmini değiştiremiyor.

Galibiyet ve kayıp son hamleleri için gerçek bir PostgreSQL transaction'ı oyun satırını kilitli tutuyor. `pg_stat_activity` üzerinden iki HTTP hamlesinin gerçekten kilitte beklediği görülmeden kilit bırakılmıyor. Beklerken Resume tamamlanmamış tutarlı durumu okuyor; kilit açıldıktan sonra aynı hamleye iki yanıt ve sonradan yapılan replay aynı bitmiş sonucu veriyor. Tek skor, sabit `duration_ms`/puan ve değişmeyen `started_at` kontrol ediliyor.

Frontend'e bekleyen Start/tahminde çift gönderimi engelleme ve yanıtı kaybolan Start'ı yeniden deneme testleri eklendi. E2E testleri ayrı tarayıcı bağlamı ve yeni girişle eşzamanlı Start, commit edilmiş Start yanıtının kaybı, iki oturumdan yinelenen hamleler ve commit edilmiş son yanıtın kaybından kurtulmayı doğruluyor; kullanıcı istatistiği tek oyun gösteriyor.

Son koşu: **76 backend**, **20 frontend**, **8 build edilmiş worker** ve **6 hedefli E2E** (masaüstü Chromium, mobil Chromium ve WebKit'te ikişer senaryo) geçti. Production build ve `git diff --check` geçti. Hata enjekte eden E2E bağlamlarında mevcut interception kuralı gereği worker kapalı; worker/offline davranışı ayrı testlerde korunuyor. Frontend satır kapsamı **%21,80**, dal kapsamı **%22,44**; geniş kapsam ihtiyacı açık. Bu tur migration/üretim mantığı değiştirilmedi; yük kapasitesi veya tüm tarayıcı senaryolarının tekrar doğrulandığı iddia edilmiyor.

### P0.1 / gece yarısı ve skor günü

Tarihsel not — aşağıdaki politika 2026-11-10 kullanıcı kararıyla kaldırıldı. 2026-11-09: eski oyunun gece yarısından sonra tamamlanabilmesi korundu; süre ilk Start'tan devam ediyor ve skor eski puzzle'ın `played_at` gününe yazılıyor. Yeni gün ayrı, açık Start istiyor. Start'ın günü ve başlangıç anı artık tek sunucu saat okumasından geliyor; veritabanında beklerken gece yarısını geçmek günü değiştirmiyor.

Bulunan tutarsızlık giderildi: daily/weekly/monthly dönem sorguları bitiş zamanı `won_at` yerine puzzle günü `played_at` üzerinden seçiyor. Haftalık/aylık SUM sıralaması henüz yapılmadı. Durum API'si gün/zaman dilimini veriyor; frontend tarihi gösteriyor ve Start'a beklenen günü ekliyor. Eski ekranın günü geçmişse sunucu kayıt oluşturmadan `409 day_changed` dönüyor; ekran tarihi yenileyip tekrar tıklama istiyor. Metadata vermeyen eski backend yanıtında başlangıç kapalı kalıyor. Süre göstergesi cihaz duvar saati yerine monoton saat kullanıyor.

**85 backend**, **23 frontend**, **8 build edilmiş worker**, **12 masaüstü/mobil Chromium + 4 seçili WebKit E2E** senaryosu geçti; yeni iki E2E senaryosu son build'de üç projede yeniden doğrulandı (tekrarlar sayılmadı). Backend testleri 1 ms sınırı, İngilizce/Türkçe, galibiyet/kayıp, hafta/ay/yıl geçişi, retry ve kilit bekleyerek gece yarısını geçen Start'ı kapsıyor. E2E, eski durum tarihini simüle edip gerçek backend'in reddini doğruluyor; sunucu saatini production test endpoint'iyle değiştirmiyor. Bu tur E2E sunumu disk sınırı nedeniyle production build üzerinde Vite Preview ile yapıldı; Nginx yeniden doğrulandı iddiası yok.

Politika, uyumlu eski istemci davranışı, deploy sırası ve sınırlar `OPERATIONS.md` içinde. Bilinen eski oyun ID'siyle bitirme mümkün; geçmiş yarım oyun seçicisi P1 UX takibine eklendi. Schema/veri migration'ı yapılmadı; yeni tarih sorgusu için temsilî EXPLAIN/indeks çalışması P1.3'te açık.

P0.1'in beş kabul maddesi tamamlandı. Sıradaki geliştirme TODO'su: P1.1 günlük leaderboard kabul kuralını mevcut davranış ve yeni tarih seçimiyle doğrulamak; ardından haftalık/aylık SUM sıralamasına geçmek. P0.2 CI/production engelleri, Firefox ve fiziksel cihaz doğrulamaları ayrıca açık.

## Ara görev — zaman kaynağı ve test fixture kalitesi

- [x] Kullanıcı önceliğiyle sabit tarih/saat kullanımlarını incele; gerçek sistem saatini doğrudan kullanan iş akışlarını ortak `Clock`'a geçir, test fixture'larını kapsülle ve doğrula.

2026-11-09: örnek gösterilen sabit tarihlerin testlere ait olduğu doğrulandı; üretimde sabit takvim tarihi bulunmadı. Testleri gerçek bugüne bağlamak yerine tekrar eden takvim değerleri isimli fixture'lara taşındı. Ortak `MutableClock`/`TestClockConfiguration`, başka test sınıfının iç tipine bağımlılığı ve açık `clock.now` erişimini kaldırıyor; canlı `withZone` görünümü, atomik advance ve DST davranışı test edildi. Fixture referansı çalışma gününden bağımsız, bilinen bir pazartesi/leap-year tarihi; gece yarısı, hafta/ay/yıl ve artık gün sınırları ondan türetiliyor.

Gerçek düzeltmeler: günlük kelime servisi ve admin dashboard artık enjekte edilen uygulama saatini kullanıyor; kayıt/bootstrap kullanıcı oluşturma zamanını açıkça bu saatten atıyor. Entity'lerde örtük sistem saati/tarih varsayımları, kullanılmayan eski Score kurucusu ve ScoreService'in gizli gerçek saat oluşturan test kolaylık kurucusu kaldırıldı. Frontend fixture günleri de tek referanstan türetildi; eski ekran testinin mock sonucu yeni istenen günle tutarlı hale getirildi.

**95 backend**, **23 frontend**, **8 build edilmiş worker** ve production build/Vite Preview üzerinde **12 masaüstü/mobil E2E** senaryosu geçti. Test saat/config/fixture sınıflarının production JAR'ında olmadığı ayrıca kontrol edildi. Schema/veri migration'ı yapılmadı. Nginx/WebKit/Firefox bu ara görevde yeniden doğrulanmadı; CI/production engelleri açık. Leaderboard TODO'ları bu ara görev nedeniyle tamamlandı işaretlenmedi.

## Ara görev — yerel test için env hazırlığı

- [x] Yerel Compose için eksik zorunlu env değerlerini oluştur ve farklı bilgisayarda aynı kurulumu güvenli biçimde yeniden üretilebilir yap.

2026-11-09: workspace `.env` dosyası rastgele, birbirinden bağımsız DB/JWT/admin değerleriyle oluşturuldu; Git dışında ve 0600 izinli. `node deploy/setup-local-env.mjs` kullanıcının kendi checkout'unda farklı değerlerle dosya oluşturuyor; mevcut dosyayı değiştirmiyor ve parolaları çıktıya yazmıyor. Admin `localadmin`; parola `.env` içindeki `ADMIN_PASSWORD`. Node 22+ ve Docker Compose ile açılış komutları `OPERATIONS.md` başında.

4 kurulum testi, üç Compose yapılandırma doğrulaması (ana/operations/production) ve diff/ignore/izin kontrolleri geçti. Gerçek SMTP olmadan mail kapalı, verified-email şartı kapalı. Bu dosya yalnızca yerel test içindir; mevcut DB volume'unun parolası env değiştirerek dönmez. Full Docker build/start disk sınırı nedeniyle yapılmadı; production secret rotation/SMTP/CI işleri tamamlandı sayılmadı. Leaderboard geliştirmesi sırada kalıyor.

## Mühendislik kuralları

- Her uygulama turunda sıradaki tek TODO maddesini ele al; tamamlanan işi, ilgili değişiklikleri, çalıştırılan testleri ve açık riskleri raporla. Bağımlı hata düzeltmelerini ayrıca belirt; sonraki TODO'yu bitmiş sayma.

- Zamana bağlı iş kuralları için constructor ile `Clock` enjekte et; gerçek saatin Java fabrikası production `ClockConfig` olsun. Entity'lere örtük `now()`/varsayılan makine zaman dilimi ekleme; zamanı uygulama katmanında açıkça ata.
- Testte `Clock.fixed` veya test destek `MutableClock` kullan; sabit sınır tarihleri geçerli fixture'lardır. Tekrarlanan tarihleri isimlendir/türet, testleri makinenin bugünkü tarihine bağlama ve test saatini production'a taşıma. İş süresi/süre aşımı birim testlerinde uyumak yerine saati ilerlet; gerçek ağ/veritabanı senkronizasyon beklemelerini sınırla.
- Mevcut işlevleri koru; uygulamadan önce ilgili kodu, API sözleşmelerini ve testleri incele.
- Doğruluğu veritabanı constraint/transaction'larıyla koru; süre, skor, dönem ve streak hesaplarını sunucu belirlesin.
- Her davranış değişikliğine uygun backend, frontend ve E2E testlerini ekle; mevcut yeşil testleri kaldırarak geçiş sağlama.
- Değişiklikleri, veri modeli kararlarını, migration etkilerini ve çözülmemiş riskleri belgele; planlanan işi tamamlanmış işaretleme.
- Main'e otomatik merge yapma. Mikroservis geçişi kapsam dışı.
- Production secret/data/deployment, koruma ayarları ve dış servis aktivasyonu bu TODO güncellemesinin parçası değildir; mevcut yetki kapsamına göre ayrıca yürütülür.
