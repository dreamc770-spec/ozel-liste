# developer (ozel-liste)
Bu depo test CloudStream deposudur; yalnızca Türkçe film/dizi eklentilerini ve test seçtiği kaynakları barındırır. Canlı yayın, NSFW ve yabancı dil içerikli eklentiler kullanıcı tercihi gereği listeye alınmamıştır. Bilinçli iki istisna vardır: **Streamed** (`en`, `Live`) ve **Sinewix** (`tvTypes` içinde `Anime` taşır); ikisi de `audit.py` / `registry.py` içindeki `EXCEPTIONS` kümesiyle filtre dışında tutulur.

## Kurulum
CloudStream → Ayarlar → Uzantılar → Depo Ekle:
```
https://raw.githubusercontent.com/dreamc770-spec/ozel-liste/main/repo.json
```
**Shortcode (kısayol):** Daha önce `!ozel45` → `py.md/ozel45` olarak tanımlıydı; `py.md` şu anda askıya alınmış olduğundan kısa kod çalışmıyor. Depoyu yukarıdaki tam URL ile ekleyin.

## Depo Yapısı
```
ozel-liste/
├── .github/
│   └── workflows/mirror.yml → günlük kaynak senkronu + tablo tazeleme
├── repo.json            → CloudStream'in açtığı depo tanımı
├── plugins.json         → eklenti listesi
├── registry.json        → makine-okur kayıt modeli (aday ve durum sayıları aşağıdaki rapor notuna göre değişkendir)
├── registry.py          → model araçları (--sync / --check / --render [--write])
├── audit.py             → kaynak depoları tarih bazında denetler (--check = rapor/varsayılan, --apply = yazar)
├── update.py            → kaynak verilerini ve tablo alanlarını senkronize eder (--check / --purge / --no-table)
└── DEPO-BILGILERI.md    → bu doküman (tablo bloğu registry.json'dan üretilir)
```
> **Rapor sayıları hakkında:** Bu dokümandaki aday, aktif, duplicate, istenmeyen ve kaynak depo sayıları sabit kural değildir; yalnızca üretildiği andaki rapor özetidir. Güncel sayılar için `registry.json`, `plugins.json` ve betik çıktıları esas alınır. Bu sayılar kaynaklar değiştikçe değişebilir.

`repo.json` içeriği:
```json
{
  "name": "developer",
  "description": "Kisisel CloudStream deposu - Turkce film ve dizi eklentileri",
  "manifestVersion": 1,
  "pluginLists": [
    "https://raw.githubusercontent.com/dreamc770-spec/ozel-liste/main/plugins.json"
  ]
}
```
## Kaynak Seçim Kriteri ve Tablo Bakımı

**1. Kaynak seçimi — yalnızca tarih esastır; versiyon ölçüt değildir:**
- Eklenti tarihi yalnızca `builds` dalındaki `.cs3` dosyasına ait son commit'ten alınır; deponun genel `pushed_at` değeri veya başka dallardaki commit tarihleri seçim ölçütü değildir. Aynı eklentinin birden fazla kaynaktaki kopyaları arasından tarihi en yeni olan otomatik seçilir; versiyon numarası kararı etkilemez.
- Kaynak kararı verilmeden önce `audit.py`, her kaynak deposunun tüm dallarını ve dal ağaçlarındaki `.cs3` dosyalarını tarar. `builds` dışındaki bir dalda `.cs3` bulunursa `ALTERNATİF-DAL .cs3` olarak raporlanır; doğrulanmadan otomatik olarak Aktif yapılmaz. Esas manifest ve artefakt çifti `builds` dalındadır.
- Kaynak manifestinde `status: 0` olan kayıtlar devre dışıdır: `plugins.json` dosyasından silinir, denetim havuzuna alınmaz ve sonraki çalıştırmalarda yeniden eklenmez. Registry tablosunda yalnızca tarih geçmişi amacıyla Duplicate adayı olarak görünebilir.

**1a. Eşit tarihli kaynaklar — otomatik seçim:**
İki veya daha fazla kaynağın güncelleme tarihi aynıysa kaynak depoları alfabetik olarak sıralanır ve ilk sıradaki kaynak otomatik seçilir. `audit.py` bu kararı kendisi verir; kullanıcıya soru sormaz. Versiyon numarası eşitlik çözümünde kullanılmaz.

**1b. Tüm dal taraması:**
`audit.py`, registry ve denetim havuzunda bulunan her kaynak deposunu ve mevcut tüm dallarını (`builds` dahil) tarar. Dal sayısı ve kaynak depo sayısı sabit değildir.

**2. Tablo bakımı — `Tüm Repolar` karşılaştırılan tüm adayları içerir:**
- Yeni adaylar için varsayılan filtre `language == tr` ve `tvTypes ⊆ {Movie, TvSeries, Documentary}` kuralıdır. `EXCEPTIONS` kümesindeki adlar (`streamed`, `sinewix`) bu filtreyi bilinçli olarak aşar.
- Gruplama **normalize ada** göre yapılır: aynı adı taşıyan kopyalar (ör. `DiziPal`) tek yarışta birleşir; farklı adlar ayrı kayıt kalır. Ad normalizasyonunda büyük `I` ve noktasız `ı` `i` sayılır (`HDFilmIzle` = `HdFilmIzle`).
- `Site (domain)` her zaman `[domain](https://domain)` linkli olmalı (tıklanabilir); link metni host adıyla aynı olmalıdır. `update.py` bu alanı kaynak manifestindeki site adresinden tazeler (CDN adresleri hariç).
- `dreamc770-spec/ozel-liste` bir kaynak deposu değil, derleme deposu olduğu için `Tüm Repolar`da yer almaz.
- `İstenmeyenler` için ayrı bir metin listesi tutulmaz; tek doğruluk kaynağı tablodur.
- İstenmeyenler tablosundaki benzersiz ad sayısı, `audit.py` çıktısındaki `yasakli sayisi` ve `registry.json` içindeki istenmeyen grup sayısıyla eşleşmelidir. Bu sayılar değişebilir; denetim sırasında güncel değerler karşılaştırılır. Başlık (`## İstenmeyenler ...`) **kendi satırında** olmalıdır. Tablo satırına eklenirse GitHub başlığı işleyemez ve `audit.py` yasaklı listesini bulamaz; boş liste tespit edildiğinde **`exit 2` ile durur** (sessiz geçiş yapılmaz).

**3. Kayıt durumu — tek eksen (Seçim):**
Model yalnızca `Seçim` ekseninden oluşur: `Aktif` (yarışı kazandı, `plugins.json` dosyasında) / `Duplicate` (kaybetti, dosyada yok) / `İstenmeyen` (hiç değerlendirmeye alınmadı) (bkz. **Kayıt Durumu Modeli**). `status` bilgisi kaynağa bırakılmıştır; kaynak ne yayımlıyorsa (`1`, `0`, …) `update.py` ile olduğu gibi yansıtılır. Bu depo site canlılığını izlemez.
- İkon domaininin ölü görünmesi tek başına karar nedeni değildir; asıl erişim eklentinin kendi sağlayıcı koduna bağlıdır.
- **Simge/görsel kaynağı:** Her kayıt için `iconUrl`, seçilen kaynak deponun `builds/plugins.json` manifestinden alınır. `%size%` yer tutucusu sabit `sz=128` değerine çevrilir; simge dosyası bu depoya kopyalanmaz ve görsel yeniden barındırılmaz. Kaynak manifestindeki simge değişirse `update.py` ile güncellenir.
- Kaynak ilerlediyse `update.py` ile senkronize et ve `Bizim Tarih`i eşitle; `status` alanına dokunma, kaynakta ne yayımlanıyorsa onu al.

## Tarih Takip Kuralı

Seçim yalnızca `builds` dalındaki `.cs3` dosyasının son commit tarihine göre yapılır; diğer dallar yalnızca alternatif dal raporu içindir.

Tablodaki her satırda eklentiye ait iki tarih vardır: **Kaynak Tarih** (kaynak deponun `builds` dalında o `.cs3` dosyasına dokunan son commit'in tarihi) ve **Bizim Tarih** (kaynak kaydını en son benimsediğimiz tarih). **Bizim Tarih**, bu deponun genel son commit tarihi değildir. İşlem, bu iki tarihin karşılaştırılmasına dayanır:

- **Kaynak Tarih > Bizim Tarih** → kaynak ilerlemiş demektir. `python update.py` senkronu yapar ve satırdaki `v`, `Kaynak Tarih`, `Bizim Tarih` alanlarını canlı veriyle tazeler (Bizim Tarih, Kaynak Tarih'e eşitlenir). `status` dahil kaynak ne yayınlıyorsa aynen alınır. Versiyon numarasına bakılmaz.
- **Kaynak Tarih == Bizim Tarih** → yapacak iş yok.

`update.py` her çalıştırmada tabloyu tazeler: `v` ← kaynak manifesti, `Kaynak Tarih` ← `builds` dalındaki `.cs3` dosyasının son commit tarihi (GitHub API), `Bizim Tarih` ← senkron tarihi, `Site (domain)` ← kaynak simgesindeki site adresi. Kaynakta artık yayınlanmayan satırlar tablodan düşürülür ve sıra numaraları yeniden verilir. `registry.py --check` bu alanları `plugins.json` ile karşılaştırır; tablo `v` değeri veya tarih kuralı tutmuyorsa **exit 1** verir.

## Kayıt Durumu Modeli

Her kayıt tek eksene sahiptir:

- **Seçim:** `Aktif` (yarışı kazandı, `plugins.json`'da) / `Duplicate` (kaybetti, dosyada yok) / `İstenmeyen` (hiç yarışa girmedi).

| Seçim | Anlamı | plugins.json |
| Aktif | Kazanan kayıt | var (`status` kaynağın yayınladığı değer) |
| Duplicate | Yarışı kaybetti, dosyada yok | yok |
| İstenmeyen | Hiç değerlendirmeye alınmadı | yok |


**Araçlar:** `python registry.py --sync` (tablolar + `plugins.json` → `registry.json`), `--check` (şema + küme + tarih + tablo/`plugins.json` tazeliği; ihlalde exit 1), `--render [--write]` (tabloyu üretir). `Seçim`, `plugins.json` dosyasından türetilir (dosyada olan = Aktif); grup başına en fazla 1 Aktif olabilir ve Aktif kümesi `plugins.json` ile birebir aynı olmalıdır. Eklenti alanları (`status`, `version`, `fileSize`, `fileHash`, `description`, `authors`, `language`, `tvTypes`) kaynak `builds/plugins.json` dosyasından olduğu gibi alınır (`update.py`).

## Kaynak Senkronizasyonu (update.py)
```bash
python update.py --check    # yazmadan sadece farkları raporlar (fark varsa exit 1)
python update.py            # farkları uygular, plugins.json + tablo alanlarını günceller
python update.py --purge    # push sonrası jsDelivr önbelleğini temizler
python update.py --no-table # yalnızca plugins.json senkronu (tabloya dokunmaz)
```
Kaynak `builds/plugins.json` adresi, listedeki `.cs3` adresinden türetilir (`https://raw.githubusercontent.com/<owner>/<repo>/builds/<Isim>.cs3` → aynı klasördeki `plugins.json`). Senkronize edilen alanlar: `status, version, fileSize, fileHash, description, authors, language, tvTypes` (Pure Mirror — kaynak ne yayınlıyorsa aynen alınır). Tek bilinçli istisna `description` alanındadır: kaynak (özellikle `lepotane/MRC-builds`) açıklamaları çok katmanlı yanlış kodlanmış (mojibake) yayınlıyorsa metin okunabilir Türkçeye onarılır (`update.py` içinde `ftfy`; ftfy yoksa cp1252/latin-1 geri kodlama zinciri). CI bu bağımlılığı `pip install ftfy` adımıyla kurar. Ayrıca `DEPO-BILGILERI.md` tablosundaki `v`, `Kaynak Tarih`, `Bizim Tarih` ve `Site (domain)` alanları tazelenir; kaynakta artık bulunmayan satırlar tablodan düşürülür. Tarih tazeleme için GitHub token gerekir (`GITHUB_TOKEN` ya da `gh auth login`); token yoksa yalnızca tarih alanları atlanır, senkron durmaz.

> **Not:** Kaynak senkronu GitHub Actions ile otomatik çalışır (`.github/workflows/mirror.yml`: her gün 05:00 UTC ve `workflow_dispatch` ile manuel tetikleme). Akış: `update.py` → `registry.py --sync` → `registry.py --render --write` → `registry.py --check` (sert kapı) → commit+push → `update.py --purge` → `audit.py --check` (rapor; hata olsa da commit'i engellemez). Yerelde elle çalıştırmak da mümkündür. Kaynakta bulunamayan veya `status: 0` olan kayıt `[SILINDI]` olarak listeden düşer; kaynak manifesti 404 ise audit kaynağı atlar ve aktif katalogda kayıt bırakılmaz.

## Güncelleme
Yeni bir değişiklik yapıldığında:
```bash
python update.py --check          # kaynak farkı var mı bak (exit 1 = var)
python update.py                  # plugins.json + tablo alanlarını tazele
python registry.py --sync         # tablo + plugins.json -> registry.json
python registry.py --render --write  # tablo bloğunu yeniden üret
python registry.py --check        # model + tazelik denetimi (exit 1 = ihlal)
python audit.py --check           # kaynak karar denetimi (rapor)
git add plugins.json DEPO-BILGILERI.md registry.json registry.py audit.py update.py test_audit.py .github/workflows/mirror.yml
git -c user.name="dreamc770-spec" -c user.email="262998308+dreamc770-spec@users.noreply.github.com" \
    commit -m "plugins.json: aciklama"
git push
python update.py --purge          # push sonrası jsDelivr temizliği
```
Push sonrası jsDelivr önbelleği için:
```
https://purge.jsdelivr.net/gh/dreamc770-spec/ozel-liste@main/plugins.json
```
CloudStream tarafında depo yenilendiğinde yeni liste otomatik çekilir. Kaynak senkronu her gün otomatik koşar (`.github/workflows/mirror.yml`); acil durumda yerelde **elle** de çalıştırılabilir (`python update.py`, ardından `python registry.py --sync`, `python registry.py --render --write`, `python registry.py --check` ve `python audit.py --check`). Güncelleme öncesi `update.py --check` ile kontrol etmek iyi alışkanlıktır.

## Tüm Repolar - Alfabetik Liste

Bu bölüm 2026-10-31 tarihinde `registry.json` ve `plugins.json` üzerinden yeniden oluşturuldu. Liste, **44** kayıt satırını (**37 aktif**, **7 duplicate**) ve kaynak karşılaştırmalarını birlikte gösterir; 404 ve `status: 0` kaynak kayıtları katalogdan çıkarılmıştır.

Aynı normalize ada sahip kayıtlar tek grup olarak değerlendirilir. En güncel kaynak `Aktif`, diğer kaynaklar `Duplicate` olarak gösterilir. `status` alanı kaynak manifestinden Pure Mirror kuralıyla alınır.

Toplam satır: 44 · Aktif: 37 · Duplicate: 7.

<!-- KAYIT-DURUMU:OTOMATIK-BASLANGIC -->
| # | Eklenti | Kaynak | Site (domain) | v | Kaynak Tarih | Bizim Tarih | Seçim | Not |
|---|---|---|---|---|---|---|---|---|
| 1 | AnthologyPlus | [altigenay/cloudstream-eklentiler](https://github.com/altigenay/cloudstream-eklentiler) | — | 1 | 2026-11-29 | 2026-11-29 | Aktif |  |
| 2 | Asyadizi | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [asyadizi.com](https://asyadizi.com) | 2 | 2026-11-29 | 2026-11-29 | Aktif |  |
| 3 | AtvDizi | [altigenay/cloudstream-eklentiler](https://github.com/altigenay/cloudstream-eklentiler) | [iatv.tmgrup.com.tr](https://iatv.tmgrup.com.tr) | 4 | 2026-11-29 | 2026-11-29 | Aktif |  |
| 4 | CanliTV | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [iptv-org.github.io](https://iptv-org.github.io) | 6 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 5 | CanliTV | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [tr.canlitv.team](https://tr.canlitv.team) | 10 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 6 | CloudStreamHub | [Emre-Kahveci/CloudStreamHub](https://github.com/Emre-Kahveci/CloudStreamHub) | — | 47 | 2026-12-30 | 2026-12-30 | Aktif |  |
| 7 | DDizi | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [ddizi.tel](https://ddizi.tel) | 3 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 8 | Ddizi | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [ddizi.im](https://ddizi.im) | 24 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 9 | DDizi | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [ddizi.im](https://ddizi.im) | 6 | 2026-11-15 | 2026-11-15 | Duplicate |  |
| 10 | DiziBal | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [dizibal.org](https://dizibal.org) | 8 | 2026-11-15 | 2026-11-15 | Aktif |  |
| 11 | DiziBol | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [dizibol.org](https://dizibol.org) | 7 | 2026-11-15 | 2026-11-15 | Aktif |  |
| 12 | Dizibox | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [dizibox.live](https://dizibox.live) | 4 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 13 | DiziBox | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [dizibox.live](https://dizibox.live) | 4 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 14 | DiziBox | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [dizibox.live](https://dizibox.live) | 26 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 15 | DiziBox | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [dizibox.de](https://dizibox.de) | 22 | 2026-12-31 | 2026-11-15 | Duplicate |  |
| 16 | Dizican | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [dizican.cc](https://dizican.cc) | 2 | 2026-11-29 | 2026-11-29 | Aktif |  |
| 17 | Dizigom | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [dizigom.news](https://dizigom.news) | 2 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 18 | DiziGom | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [dizigom.news](https://dizigom.news) | 3 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 19 | DiziGom | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [dizigom1.co](https://dizigom1.co) | 21 | 2026-12-31 | 2026-11-15 | Duplicate |  |
| 20 | DiziIzle | [Emre-Kahveci/CloudStreamHub](https://github.com/Emre-Kahveci/CloudStreamHub) | [diziizle.you](https://diziizle.you) | 10 | 2026-12-30 | 2026-12-30 | Aktif |  |
| 21 | DiziLife | [blackhope01/cloudstream-plugins](https://github.com/blackhope01/cloudstream-plugins) | [dizi73.life](https://dizi73.life) | 2 | 2026-09-07 | 2026-09-07 | Aktif |  |
| 22 | Dizilla | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [dizilla.la](https://dizilla.la) | 5 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 23 | Dizilla | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [dizilla.la](https://dizilla.la) | 20 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 24 | Dizilla | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [dizilla.now](https://dizilla.now) | 100 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 25 | Dizilla | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [dizilla.club](https://dizilla.club) | 13 | 2026-12-31 | 2026-11-19 | Duplicate |  |
| 26 | Dizimag | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [ddizimag2.icu](https://ddizimag2.icu) | 4 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 27 | DiziMag | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [dizimag.onl](https://dizimag.onl) | 4 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 28 | Dizimom | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [ddizimom.icu](https://ddizimom.icu) | 2 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 29 | DiziMom | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [dizimom.plus](https://dizimom.plus) | 64 | 2027-01-02 | 2027-01-02 | Aktif |  |
| 30 | DiziMom | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [dizimom.wiki](https://dizimom.wiki) | 16 | 2026-12-31 | 2026-11-15 | Duplicate |  |
| 31 | Dizipal | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [ddizipal.live](https://ddizipal.live) | 3 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 32 | DiziPal | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [dizipal1563.com](https://dizipal1563.com) | 141 | 2027-01-02 | 2027-01-02 | Aktif |  |
| 33 | DiziPal | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [dizipal2142.com](https://dizipal2142.com) | 16 | 2026-12-31 | 2026-11-19 | Duplicate |  |
| 34 | DiziPal2 | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [dizipal2142.com](https://dizipal2142.com) | 10 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 35 | DiziPalOriginal | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [chessplyimages.cfd](https://chessplyimages.cfd) | 118 | 2027-01-02 | 2027-01-02 | Aktif |  |
| 36 | DiziPalOrijinal | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [dizipal1581.com](https://dizipal1581.com) | 19 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 37 | Dizipod | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [dizipod.com](https://dizipod.com) | 4 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 38 | DiziPod | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [dizipod.com](https://dizipod.com) | 4 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 39 | DiziPod | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [dizipod.com](https://dizipod.com) | 2 | 2026-11-15 | 2026-11-15 | Duplicate |  |
| 40 | DiziRoll | [bilhan50/BilhanTR](https://github.com/bilhan50/BilhanTR) | [diziroll.club](https://diziroll.club) | 1 | 2026-10-09 | 2026-10-09 | Aktif |  |
| 41 | Diziwatch | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [diziwatch.org](https://diziwatch.org) | 5 | 2026-11-29 | 2026-11-29 | Aktif |  |
| 42 | DiziYo | [blackhope01/cloudstream-plugins](https://github.com/blackhope01/cloudstream-plugins) | [diziyo.so](https://diziyo.so) | 1 | 2026-09-07 | 2026-10-06 | Aktif |  |
| 43 | Diziyou | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [diziyou.love](https://diziyou.love) | 8 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 44 | DiziYou | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [diziyou.co](https://diziyou.co) | 10 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 45 | DiziYou | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [diziyou.one](https://diziyou.one) | 26 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 46 | DiziYou | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [diziyou.one](https://diziyou.one) | 12 | 2026-12-31 | 2026-11-19 | Duplicate |  |
| 47 | DMax | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [dmax.com.tr](https://dmax.com.tr) | 2 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 48 | Dramadunyam | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [dramadunyam.com](https://dramadunyam.com) | 2 | 2026-11-29 | 2026-11-29 | Aktif |  |
| 49 | FilmEkseni | [blackhope01/cloudstream-plugins](https://github.com/blackhope01/cloudstream-plugins) | [filmekseni.vip](https://filmekseni.vip) | 1 | 2026-09-07 | 2026-09-16 | Aktif |  |
| 50 | FilmEkseni | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [filmekseni.vip](https://filmekseni.vip) | 8 | 2026-12-31 | 2026-11-15 | Duplicate |  |
| 51 | FilmHane | [blackhope01/cloudstream-plugins](https://github.com/blackhope01/cloudstream-plugins) | [filmhane.shop](https://filmhane.shop) | 1 | 2026-09-07 | 2026-09-07 | Aktif |  |
| 52 | FilmIzyon | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [filmizyon.com](https://filmizyon.com) | 10 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 53 | Filmmakinesi | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [filmmakinesi.to](https://filmmakinesi.to) | 7 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 54 | FilmMakinesi | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [filmmakinesi.to](https://filmmakinesi.to) | 3 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 55 | FilmMakinesi | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [filmmakinesi.film](https://filmmakinesi.film) | 59 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 56 | FilmMakinesi | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [filmmakinesi.to](https://filmmakinesi.to) | 9 | 2026-12-30 | 2026-11-19 | Duplicate |  |
| 57 | FilmModu | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [filmmodu17.com](https://filmmodu17.com) | 10 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 58 | FilmModu | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [filmmodu.one](https://filmmodu.one) | 19 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 59 | FullHDFilm | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [hdfilm.us](https://hdfilm.us) | 36 | 2027-01-02 | 2027-01-02 | Aktif |  |
| 60 | FullHDFilmizlesene | [Emre-Kahveci/CloudStreamHub](https://github.com/Emre-Kahveci/CloudStreamHub) | [fullhdfilmizlesene.now](https://fullhdfilmizlesene.now) | 24 | 2026-12-30 | 2026-12-30 | Aktif |  |
| 61 | Fullhdfilmizlesene | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [fullhdfilmizlesene.now](https://fullhdfilmizlesene.now) | 2 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 62 | FullHDFilmizlesene | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [fullhdfilmizlesene.de](https://fullhdfilmizlesene.de) | 35 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 63 | FullHDFilmizlesene | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [fullhdfilmizlesene.now](https://fullhdfilmizlesene.now) | 8 | 2026-12-31 | 2026-11-15 | Duplicate |  |
| 64 | Hdfilmcehennemi | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [hdfilmcehennemi.nl](https://hdfilmcehennemi.nl) | 10 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 65 | HDFilmCehennemi | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [hdfilmcehennemi.land](https://hdfilmcehennemi.land) | 3 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 66 | HDFilmCehennemi | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [hdfilmcehennemi.com](https://hdfilmcehennemi.com) | 63 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 67 | HDFilmCehennemi | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [hdfilmcehennemi.nl](https://hdfilmcehennemi.nl) | 12 | 2026-12-30 | 2026-11-19 | Duplicate |  |
| 68 | HDFilmCehennemi2 | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [hdfilmcehennemi2.biz](https://hdfilmcehennemi2.biz) | 6 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 69 | HdFilmCehennemi2 | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [hdfilmcehennemi2.biz](https://hdfilmcehennemi2.biz) | 7 | 2026-12-31 | 2026-11-15 | Duplicate |  |
| 70 | HDFilmDelisi | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [hdfilmdelisi.com](https://hdfilmdelisi.com) | 1 | 2027-01-02 | 2027-01-02 | Aktif |  |
| 71 | HDFilmDelisi | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [hdfilmdelisi.one](https://hdfilmdelisi.one) | 18 | 2026-11-19 | 2026-11-19 | Duplicate |  |
| 72 | Hdfilmizle | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [hdfilmizle.live](https://hdfilmizle.live) | 2 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 73 | HDFilmIzle | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [hdfilmizle.live](https://hdfilmizle.live) | 4 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 74 | Hdkore | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [hdkore1.com](https://hdkore1.com) | 5 | 2026-11-29 | 2026-11-29 | Aktif |  |
| 75 | InatBox | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | — | 30 | 2027-01-02 | 2027-01-02 | Aktif |  |
| 76 | InatBoxBC | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | — | 6 | 2026-11-19 | 2026-11-19 | Aktif |  |
| 77 | IzleAI | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [selcukflix.app](https://selcukflix.app) | 11 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 78 | Jetfilmizle | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [jetfilmizle.app](https://jetfilmizle.app) | 5 | 2026-11-29 | 2026-11-29 | Duplicate |  |
| 79 | JetFilmizle | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [jetfilmizle.app](https://jetfilmizle.app) | 23 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 80 | JetFilmizle | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [jetfilmizle.de](https://jetfilmizle.de) | 50 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 81 | JetFilmizle | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [jetfilmizle.now](https://jetfilmizle.now) | 5 | 2026-12-31 | 2026-11-15 | Duplicate |  |
| 82 | LoveFilm | [blackhope01/cloudstream-plugins](https://github.com/blackhope01/cloudstream-plugins) | [lovefilmizle.net](https://lovefilmizle.net) | 1 | 2026-09-07 | 2026-09-16 | Duplicate |  |
| 83 | LoveFilm | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [lovefilmizle.net](https://lovefilmizle.net) | 8 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 84 | Minidiziizle | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [minidiziizle.com](https://minidiziizle.com) | 2 | 2026-11-29 | 2026-11-29 | Aktif |  |
| 85 | Myasiantv | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [myasiantv.here](https://myasiantv.here) | 3 | 2026-12-06 | 2026-12-06 | Aktif |  |
| 86 | powerDizi | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [power](https://power) | 2 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 87 | powerSinema | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [power](https://power) | 2 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 88 | SelcukFlix | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [selcukflix.co](https://selcukflix.co) | 6 | 2027-01-02 | 2027-01-02 | Aktif |  |
| 89 | SelcukFlix | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [selcukflix.com](https://selcukflix.com) | 10 | 2026-12-31 | 2026-11-15 | Duplicate |  |
| 90 | SetFilmIzle | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [setfilmizle.uk](https://setfilmizle.uk) | 32 | 2027-01-02 | 2027-01-02 | Aktif |  |
| 91 | SetFilmIzle | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [setfilmizle.uk](https://setfilmizle.uk) | 8 | 2026-12-31 | 2026-11-15 | Duplicate |  |
| 92 | SezonlukDizi | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [sezonlukdizi.cc](https://sezonlukdizi.cc) | 3 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 93 | SezonlukDizi | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [sezonlukdizi6.com](https://sezonlukdizi6.com) | 9 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 94 | SezonlukDizi | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [sezonlukdizi.cc](https://sezonlukdizi.cc) | 8 | 2026-11-15 | 2026-11-15 | Duplicate |  |
| 95 | SezonlukFilm | [bilhan50/BilhanTR](https://github.com/bilhan50/BilhanTR) | [sezonlukdizi.one](https://sezonlukdizi.one) | 1 | 2026-10-09 | 2026-10-09 | Aktif |  |
| 96 | Shortizle | [Jung1330/StreamTest](https://github.com/Jung1330/StreamTest) | [shortizle.com](https://shortizle.com) | 2 | 2026-11-29 | 2026-11-29 | Aktif |  |
| 97 | Sinefy | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [sinefy3.com](https://sinefy3.com) | 7 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 98 | SinemaCX | [Emre-Kahveci/CloudStreamHub](https://github.com/Emre-Kahveci/CloudStreamHub) | [sinema.gg](https://sinema.gg) | 24 | 2026-12-30 | 2026-12-30 | Aktif |  |
| 99 | SinemaCX | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [sinema.cx](https://sinema.cx) | 26 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 100 | Sinewix | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [sinewix.site](https://sinewix.site) | 5 | 2027-01-02 | 2027-01-02 | Aktif |  |
| 101 | Sinezy | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [sinezy.to](https://sinezy.to) | 9 | 2026-11-15 | 2026-11-15 | Aktif |  |
| 102 | Streamed | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [streamed.pk](https://streamed.pk) | 33 | 2026-12-29 | 2026-12-29 | Aktif |  |
| 103 | Tabii | [altigenay/cloudstream-eklentiler](https://github.com/altigenay/cloudstream-eklentiler) | [cms-tabii-public-image.tabii.com](https://cms-tabii-public-image.tabii.com) | 1 | 2026-11-29 | 2026-11-29 | Aktif |  |
| 104 | TvDiziler | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [tvdiziler.tv](https://tvdiziler.tv) | 7 | 2026-11-15 | 2026-11-15 | Aktif |  |
| 105 | UltraFilmizle | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [ufilmizle.com](https://ufilmizle.com) | 15 | 2026-11-15 | 2026-11-15 | Aktif |  |
| 106 | WebteIzle | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [webteizle2.com](https://webteizle2.com) | 18 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 107 | Webteizle | [blackhope01/cloudstream-plugins](https://github.com/blackhope01/cloudstream-plugins) | [webteizle3.xyz](https://webteizle3.xyz) | 1 | 2026-09-07 | 2026-09-16 | Duplicate |  |
| 108 | WebteIzle | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [webteizle3.xyz](https://webteizle3.xyz) | 21 | 2027-01-02 | 2026-12-27 | Duplicate |  |
| 109 | XPrime | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | — | 2 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 110 | YabanciDizi | [baristomruk-max/BTVault](https://github.com/baristomruk-max/BTVault) | [yabancidizi.news](https://yabancidizi.news) | 3 | 2026-12-31 | 2026-12-31 | Aktif |  |
| 111 | YabanciDizi | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [yabancidizi.news](https://yabancidizi.news) | 19 | 2026-12-31 | 2026-11-15 | Duplicate |  |
<!-- KAYIT-DURUMU:OTOMATIK-SON -->

## Kaynak Depoları ve Güncelleme Tarihleri

Bu bölümde kaynak olarak taranan fiili **5 depo** listelenir. Depo kümesi ve sayısı sabit değildir; yeni veya artık kullanılmayan kaynaklarla değişebilir. Aşağıdaki tarihler **bu deponun güncellenme veya commit tarihleri değildir**; yalnızca ilgili kaynak depoların GitHub API `updated_at` değerleridir.

| Kaynak depo | Kaynak deponun son güncelleme zamanı (GitHub API `updated_at`) |
|---|---|
| [blackhope01/cloudstream-plugins](https://github.com/blackhope01/cloudstream-plugins) | 2026-10-31 06:41:12 UTC | 
| [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | 2026-10-30 00:16:41 UTC |
| [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | 2026-10-27 22:27:50 UTC | 
| [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | 2026-10-24 18:46:17 UTC |

## İstenmeyenler (Delete-Zone) - 70 unique

| Eklenti | Kaynak Ornek | Site | Dil | Tur |
|---------|--------------|------|-----|-----|
| 🟥 AnimeAV | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [animeav1.com](https://animeav1.com) | mx | Anime |
| 🟥 AnimeciX | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [animecix.tv](https://animecix.tv) | tr | Anime |
| 🟥 Animejara | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | — | mx | Anime |
| 🟥 AnimeWorld | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [www.animeworld.ac](https://www.animeworld.ac) | it | Anime |
| 🟥 AnimeYTX | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [animeyt.cc](https://animeyt.cc) | mx | Anime |
| 🟥 Anizium | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [anizium.co](https://anizium.co) | tr | Anime,Movie |
| 🟥 Anizm | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | — | tr | Anime |
| 🟥 AsyaAnimeleri | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [asyaanimeleri.top](https://asyaanimeleri.top) | tr | Anime |
| 🟥 AsyaWatch | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [asyawatch.com](https://asyawatch.com) | tr | AsianDrama |
| 🟥 Atv | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [atv.com.tr](https://atv.com.tr) | tr | Live,TvSeries |
| 🟥 AyzenTv | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | — | tr |  |
| 🟥 BasketballReplays | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | — | en | Live |
| 🟥 BelgeselX | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [belgeselx.com](https://belgeselx.com) | tr | Documentary |
| 🟥 BirAsyaDizi | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | — | tr | AsianDrama |
| 🟥 CizgiMax | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [cizgimax.online](https://cizgimax.online) | tr | Cartoon,Anime,Movie |
| 🟥 CizgiVeDizi | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [cizgivedizi.net](https://cizgivedizi.net) | tr |  |
| 🟥 DiziKorea | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [dizikorea.vip](https://dizikorea.vip) | tr | AsianDrama |
| 🟥 DMax | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [dmax.com.tr](https://dmax.com.tr) | tr | Documentary,Live |
| 🟥 DoramasLatinoX | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [doramaslatinox.com](https://doramaslatinox.com) | mx | AsianDrama |
| 🟥 DramaDizilerim | [blackhope01/cloudstream-plugins](https://github.com/blackhope01/cloudstream-plugins) | [dramadizilerim.com](https://dramadizilerim.com) | tr | TvSeries |
| 🟥 Dubbindo | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [www.dubbindo.site](https://www.dubbindo.site) | id | AsianDrama |
| 🟥 EnglishW | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [themoviedb.org](https://themoviedb.org) | en | Movie,TvSeries |
| 🟥 Esheaq | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [esk.onl](https://esk.onl) | ar | Movie,TvSeries |
| 🟥 Filmmirasım | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [filmmirasim.ktb.gov.tr](https://filmmirasim.ktb.gov.tr) | tr | Documentary |
| 🟥 Flixlatam | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [flixlatam.com](https://flixlatam.com) | mx | Movie |
| 🟥 Footballia | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | — | en | Live |
| 🟥 FootReplays | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [www.footreplays.com](https://www.footreplays.com) | en | Others |
| 🟥 FsTv | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | — | tr |  |
| 🟥 FullRaces | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [fullraces.com](https://fullraces.com) | en | Movie |
| 🟥 FullReplays | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [fullreplays.com](https://fullreplays.com) | en |  |
| 🟥 Gnulahd | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [ww3.gnulahd.nu](https://ww3.gnulahd.nu) | mx | Movie,Anime,TvSeries |
| 🟥 Iwatchtheoffice | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [iwatchtheoffice.cc](https://iwatchtheoffice.cc) | en | Movie |
| 🟥 JPFilms | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [jp-films.com](https://jp-films.com) | en | AsianDrama |
| 🟥 KanalD | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [kanald.com.tr](https://kanald.com.tr) | tr | TvSeries,Live |
| 🟥 KissKH | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [kisskh.id](https://kisskh.id) | en | AsianDrama |
| 🟥 Krmzy | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [krmzy.org](https://krmzy.org) | ar | TvSeries |
| 🟥 KultFilmler | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [kultfilmler.net](https://kultfilmler.net) | tr | Movie,TvSeries |
| 🟥 Latanime | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [latanime.org](https://latanime.org) | mx | Movie |
| 🟥 LayarKaca | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [tv12.lk21official.cc](https://tv12.lk21official.cc) | id | Movie,TvSeries |
| 🟥 Movix | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [movix.fun](https://movix.fun) | fr | Movie,TvSeries,Anime |
| 🟥 MRC-Live | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | — | tr | Live |
| 🟥 MRC-Naughty | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | — | tr |  |
| 🟥 MRC-Plus | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | — | tr |  |
| 🟥 Nekokun | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | — | id | Anime |
| 🟥 OK | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [ok.ru](https://ok.ru) | ru | Movie,TvSeries |
| 🟥 OnShort | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [onshort.net](https://onshort.net) | en | AsianDrama |
| 🟥 OpenAnime | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [openani.me](https://openani.me) | tr | Anime |
| 🟥 RareFilmm | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [rarefilmm.com](https://rarefilmm.com) | en | Movie |
| 🟥 RecTV | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | — | tr | Movie,Live,TvSeries |
| 🟥 RecTVBC | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | — | tr | Movie,Live,TvSeries |
| 🟥 Showtv | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [showtv.com.tr](https://showtv.com.tr) | tr | Live,TvSeries |
| 🟥 Sokuja | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [x6.sokuja.uk](https://x6.sokuja.uk) | id | Anime,AnimeMovie |
| 🟥 Startv | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [startv.com.tr](https://startv.com.tr) | tr | Movie |
| 🟥 Subsplease | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [subsplease.org](https://subsplease.org) | en | Anime |
| 🟥 Supercartoons | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [i.imgur.com](https://i.imgur.com) | en | Cartoon |
| 🟥 TLC | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [tlctv.com.tr](https://tlctv.com.tr) | tr |  |
| 🟥 TLCtr | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [tlctv.com.tr](https://tlctv.com.tr) | tr | Movie |
| 🟥 TRanimaci | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [tranimaci.com](https://tranimaci.com) | tr | Anime |
| 🟥 TRasyalog | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [asyalog.co](https://asyalog.co) | tr | TvSeries |
| 🟥 TurkAnime | [feroxx/Kekik-cloudstream](https://github.com/feroxx/Kekik-cloudstream) | [www.turkanime.co](https://www.turkanime.co) | tr | Anime |
| 🟥 TurkishW | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [themoviedb.org](https://themoviedb.org) | tr | Movie,TvSeries |
| 🟥 Tv8 | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [tv8.com.tr](https://tv8.com.tr) | tr | Live,TvSeries |
| 🟥 TVGarden | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | — | en | Live |
| 🟥 Watch2Movies | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [movies2watch.watch](https://movies2watch.watch) | en | Movie,TvSeries |
| 🟥 WatchWrestling | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | — | en | Live |
| 🟥 Wcoflix | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [www.wcoflix.tv](https://www.wcoflix.tv) | en | Anime,Cartoon |
| 🟥 Yablom | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [yablom.com](https://yablom.com) | fr | Movie |
| 🟥 YesilCamTv | [lepotane/MRC-builds](https://github.com/lepotane/MRC-builds) | [yesilcamtv.com.tr](https://yesilcamtv.com.tr) | tr | Movie |
| 🟥 YoTurkish | [Kraptor123/Cs-Karma](https://github.com/Kraptor123/Cs-Karma) | [yoturkish.to](https://yoturkish.to) | en | TvSeries |

## Yasal Uyarı ve Sorumluluk Reddi (Disclaimer)
Bu depo kişisel arşivleme amacıyla oluşturulmuştur; hiçbir ticari amacı yoktur. Bu depo (ve GitHub sunucuları) hiçbir video, ses dosyası, medya veya telif hakkıyla korunan materyal barındırmaz, kopyalamaz veya dağıtmaz. Bu depo yalnızca internette herkese açık olarak paylaşılan üçüncü taraf eklentilerin (`.cs3`) doğrudan GitHub RAW adreslerini derleyen metin tabanlı bir JSON dizinidir ("Yalnızca Endeks"). Listelenen eklentilerin kodları, işleyişleri veya hangi web sitelerinden veri çektikleri üzerinde bu deponun hiçbir kontrolü, sahipliği veya sorumluluğu yoktur; tüm sorumluluk eklentilerin orijinal geliştiricilerine ve veriyi barındıran kaynak web sitelerine aittir. Bu depo yalnızca bağlantıları listeleyen bir köprü görevi gördüğü için telif hakkı ihlali iddialarının muhatabı değildir; içerik kaldırma talepleri (DMCA) doğrudan içerikleri sunan kaynak web sitelerine veya eklentilerin orijinal GitHub depolarına yapılmalıdır. Bu depo, 5846 sayılı Fikir ve Sanat Eserleri Kanunu ve 5651 sayılı Kanun kapsamında da eser barındırmaz, çoğaltmaz veya iletmez; yalnızca kamuya açık kaynaklardaki `.cs3` dosyalarına bağlantı sağlar. 5651 sayılı Kanunun 4. maddesinin ikinci fıkrası gereği içerik sağlayıcı, bağlantı sağladığı başkasına ait içerikten sorumlu değildir; ancak aynı maddenin istisnası saklıdır: sunuş biçiminden bağlantı verilen içeriğin benimsendiği ve kullanıcının o içeriğe ulaşmasının amaçlandığı açıkça belli ise sorumluluk doğabilir. Bu depo, listedeki hiçbir eklentiyi veya eklentilerin veri çektiği kaynakları benimsemez ve tavsiye etmez; liste salt teknik bir indekstir. Hak sahipleri 5651 sayılı Kanunun 9. maddesi uyarınca uyarı yöntemiyle bildirimde bulunursa ilgili bağlantı derhal kaldırılır.

This repository is created for personal archiving purposes and has no commercial intent. This repository does not host, store, copy, or distribute any video, audio, media files, or copyrighted material; it serves merely as a text-based JSON index containing direct links to third-party `.cs3` plugins already publicly available on the internet ("Index Only"). The owner of this repository does not develop, host, or control any of the listed plugins, their source code, operation, or the websites these plugins scrape; all liability lies strictly with the original plugin developers and the respective websites hosting the media. As this repository only provides a compilation of text-based URLs, it is not liable for copyright infringement; any DMCA takedown requests must be directed to the actual websites hosting the copyrighted content or to the original developers' repositories. Under Turkish law (FSEK No. 5846 and Law No. 5651), this repository does not host, reproduce, or communicate any work; it merely provides links to `.cs3` files publicly available on the internet. Under Article 4/2 of Law No. 5651, a content provider is not liable for third-party content to which it merely provides a link; however, the exception in that provision is reserved: liability may arise where the presentation clearly shows that the linked content is adopted and that users are intended to reach it. This repository does not adopt or recommend any of the listed plugins or the sources they use; the list is a purely technical index. If rights holders send a notice under Article 9 of Law No. 5651, the relevant link will be removed promptly