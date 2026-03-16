# CLAUDE.md

Bu dosya, bu depo üzerinde çalışan yapay zeka asistanlarına (Claude ve diğerleri) rehberlik etmek amacıyla hazırlanmıştır.

## Depoya Genel Bakış

**Depo:** yakupcemil021-svg/Deneme
**Durum:** Yeni oluşturulmuş depo — henüz kaynak kod eklenmemiş.

Bu depo tek bir dal ile başlatılmış olup ilk anlamlı commit'leri beklemektedir. Proje büyüdükçe bu dosyayı gerçek kod yapısını, araçları ve kuralları yansıtacak şekilde güncelleyin.

---

## Mevcut Durum

- Henüz kaynak dosya, yapılandırma dosyası veya dokümantasyon bulunmuyor
- Paket yöneticisi, derleme sistemi veya test çerçevesi yapılandırılmamış
- CI/CD hattı kurulmamış
- Uzak origin yapılandırılmış ve `claude/add-claude-documentation-dMIMr` dalı takip ediliyor

---

## Git İş Akışı

### Dal İsimlendirme
- Özellik dalları: `feature/<kısa-açıklama>`
- Hata düzeltme dalları: `fix/<kısa-açıklama>`
- Claude tarafından açılan dallar: `claude/<kısa-açıklama>-<oturum-id>`

### Commit Mesajları
Kısa ve emir kipinde commit mesajları kullanın:
```
Kullanıcı kimlik doğrulama modülü eklendi
Veri ayrıştırıcısındaki null hata düzeltildi
README kurulum talimatlarıyla güncellendi
```

### Değişiklikleri Push Etme
Her zaman takip bilgisiyle push edin:
```bash
git push -u origin <dal-adı>
```

---

## Geliştirme Ortamı Kurulumu

> **Not:** Henüz bir dil, çerçeve veya araç seti seçilmemiştir. Teknoloji yığını belirlendikten sonra bu bölümü güncelleyin.

Tipik kurulum adımları buraya gelecek, örneğin:
```bash
# Bağımlılıkları kur
# npm install  /  pip install -r requirements.txt  /  vb.

# Testleri çalıştır
# npm test  /  pytest  /  vb.

# Geliştirme sunucusunu başlat
# npm run dev  /  python main.py  /  vb.
```

---

## Proje Yapısı

> **Not:** Kaynak dosyalar eklendikçe bu bölümü güncelleyin.

```
Deneme/
├── CLAUDE.md          # Bu dosya
└── (kaynak dosyalar henüz eklenmedi)
```

---

## Yapay Zeka Asistanları İçin Kurallar

### Değişiklik Yapmadan Önce
1. Düzenlemeden önce ilgili mevcut dosyaları okuyun
2. Yeni dosya eklemeden önce mevcut yapıyı anlayın
3. Mümkün olduğunda yeni dosya oluşturmak yerine var olanı düzenleyin

### Kod Kalitesi
- Değişiklikleri minimal ve göreve odaklı tutun
- Gereksiz soyutlama, yorum veya şablon kod eklemeyin
- Güvenlik açıkları oluşturmayın (SQL enjeksiyonu, XSS, komut enjeksiyonu vb.)
- Projede zaten kullanılan dil/çerçeve kurallarına uyun

### Dosya Yönetimi
- Spekülatif dosya oluşturmayın — yalnızca gerekeni oluşturun
- Tek seferlik kullanım için yardımcı modüller veya kopya dosyalar oluşturmayın
- Depoyu düzenli tutun: geçici veya test dosyalarını kullandıktan sonra silin

### Git İşlemleri
- Mantıksal iş birimlerini ayrı ayrı commit edin
- Her zaman görev bağlamında belirtilen dala push edin
- Açık kullanıcı onayı olmadan zorla push (force-push) yapmayın veya paylaşılan geçmişi yeniden yazmayın
- Doğrudan `main`/`master` dalına push etmeyin

### Bu Dosyada Güncellenmesi Gerekenler
Proje büyüdükçe aşağıdaki bölümleri güncelleyin:
- **Depoya Genel Bakış** — projenin amacını açıklayın
- **Geliştirme Ortamı Kurulumu** — gerçek kurulum/çalıştırma/test komutları
- **Proje Yapısı** — gerçek dizin ağacı ve her bölümün ne işe yaradığı
- **Kurallar** — dile özgü stil kılavuzları, lint kuralları, isimlendirme kuralları
- **Test** — testlerin nasıl çalıştırıldığı, test dosyalarının nerede olduğu, kapsam gereksinimleri
- **CI/CD** — hangi hatların var olduğu ve neleri kontrol ettiği

---

## İletişim ve Kaynaklar

- **Depo sahibi:** yakupcemil021-svg
- **Uzak sunucu:** `http://local_proxy@127.0.0.1:43271/git/yakupcemil021-svg/Deneme`

---

*Son güncelleme: 16 Mart 2026. Bu dosyayı proje geliştikçe güncel tutun.*
