# Repo hedefleri ve kabul ölçütleri

Uygulamadan bağımsız uygunluk vektörleri, beklenen hatalar, birlikte çalışabilirlik ve sürüm kanıtlarının sahibidir.

## 1. Vektör formatı

Her vaka kaynak kuralı, profil sürümü, hex girdi ve beklenen değer veya hata içerir. Beklenen değer referans yazıcıdan bağımsız incelenir.

Durum: planlandı.

## 2. Profil kapsamı

Üç zorunlu profilin her fiziksel düzeni için geçerli ve bozuk örnek vardır. Truncated payload, taşan offset ve bilinmeyen zorunlu özellik ayrı vakalardır.

Durum: planlandı.

## 3. Sürüm kanıtı

Platform, uygulama commit’i, spec ve vektör sürümü kaydedilir. Fuzz tekrar girdileri ve crash recovery sonuçları ilgili bileşene bağlanır.

Durum: planlandı.

## Teslim kaydı

Her aşamanın sonuna kullanılan spec sürümünü, test vaka kimliklerini, sonuç bağlantısını ve açık kalan uyumsuzlukları ekle. Bir sonraki aşama önceki sözleşmeye bağımlıysa bu bağımlılığı PR içinde göster.
