# [Bu dosya Word'e aktarılacak ham içeriktir — biçimlendirme notları en sonda "Ek: Word Biçimlendirme" bölümündedir. Köşeli parantezli alanları (ad, danışman, bölüm vb.) doldurunuz.]

---

# DIŞ / İÇ KAPAK

**SAMSUN ÜNİVERSİTESİ**
**MÜHENDİSLİK FAKÜLTESİ**

**DERİN ÖĞRENME TABANLI İKİ AŞAMALI CEVİZ YAPRAĞI HASTALIĞI TESPİT SİSTEMİ**

[Öğrencinin Adı SOYADI]

**BİTİRME PROJESİ**

[…] Mühendisliği Bölümü

Danışman: [Unvanı Adı SOYADI]

[Ay] [Yıl]
SAMSUN

---

# ÖNSÖZ

Tarımsal üretimde verim kaybının en önemli nedenlerinden biri bitki hastalıklarının geç teşhis edilmesidir. Ceviz yetiştiriciliğinde de yaprak hastalıkları, erken tanı konulamadığında ürün kalitesini ve miktarını olumsuz etkilemektedir. Bu çalışmada, ceviz yaprağı görüntülerinden hastalık tespiti yapan, derin öğrenme tabanlı ve mobil cihazlardan erişilebilen iki aşamalı bir sistem geliştirilmiştir.

Çalışmanın her aşamasında değerli yönlendirmeleriyle katkı sağlayan danışmanım [Unvanı Adı SOYADI]'na teşekkürlerimi sunarım. Ayrıca eğitim hayatım boyunca desteklerini esirgemeyen aileme şükranlarımı bildiririm.

[Öğrencinin Adı SOYADI]
[Ay Yıl]

---

# ÖZET

**DERİN ÖĞRENME TABANLI İKİ AŞAMALI CEVİZ YAPRAĞI HASTALIĞI TESPİT SİSTEMİ**

Bu bitirme projesinde, ceviz (*Juglans regia* L.) yapraklarında görülen hastalıkların görüntü üzerinden otomatik olarak tespit edilmesini sağlayan, derin öğrenme tabanlı iki aşamalı bir sistem geliştirilmiştir. Çalışmada, dört hastalık (antraknoz, yaprak leke, parmakçık akarı, kurşun deliği) ve bir sağlıklı sınıf olmak üzere toplam beş sınıfa ait 5.030 görüntüden oluşan bir veri kümesi kullanılmıştır. Hastalık sınıflandırması için EfficientNet-B0 ve ResNet50 evrişimli sinir ağı modelleri transfer öğrenme yöntemiyle eğitilmiş ve karşılaştırılmıştır. EfficientNet-B0 modeli %99,31 test doğruluğu ile en başarılı model olarak belirlenmiştir. Tek aşamalı sınıflandırıcının, ceviz yaprağı içermeyen (özellikle koyu kahverengi ve siyah tonlu) görüntüleri dahi yüksek güvenle bir hastalık sınıfına atadığı tespit edilmiştir. Bu sorunun, kapalı küme (closed-set) sınıflandırmanın doğasından kaynaklandığı belirlenmiştir. Sorunun giderilmesi amacıyla, hastalık modelinin önüne, görüntünün ceviz yaprağı olup olmadığına karar veren ikili bir "gate" modeli eklenmiştir. Bu model, 4.022 ceviz yaprağı ve 4.100 ceviz dışı görüntü ile eğitilmiş ve %99,92 test doğruluğuna ulaşmıştır. Geliştirilen iki aşamalı sistem, FastAPI tabanlı bir uygulama programlama arayüzü (API) ve Flutter ile geliştirilen bir mobil uygulama üzerinden son kullanıcıya sunulmuştur. Sonuç olarak, önerilen yaklaşım sayesinde sistemin ceviz dışı görüntüleri güvenle reddettiği ve yanlış pozitif tahminlerin önemli ölçüde azaltıldığı gözlemlenmiştir.

**Anahtar Sözcükler:** Derin Öğrenme, Evrişimli Sinir Ağları, Bitki Hastalığı Tespiti, Transfer Öğrenme, EfficientNet.

---

# ABSTRACT

**A DEEP LEARNING BASED TWO-STAGE WALNUT LEAF DISEASE DETECTION SYSTEM**

In this graduation project, a deep learning based two-stage system has been developed to automatically detect diseases observed on walnut (*Juglans regia* L.) leaves from images. A dataset consisting of 5,030 images belonging to five classes, namely four diseases (anthracnose, leaf blotch, gall mite, shot hole) and one healthy class, was used in the study. For disease classification, EfficientNet-B0 and ResNet50 convolutional neural network models were trained and compared using transfer learning. The EfficientNet-B0 model was determined to be the most successful model with a test accuracy of 99.31%. It was observed that the single-stage classifier assigned even images that did not contain walnut leaves (especially those with dark brown and black tones) to a disease class with high confidence. This problem was found to originate from the nature of closed-set classification. In order to overcome this problem, a binary "gate" model that decides whether the image is a walnut leaf was added before the disease model. This model was trained with 4,022 walnut leaf images and 4,100 non-walnut images, reaching a test accuracy of 99.92%. The developed two-stage system was presented to the end user through a FastAPI based application programming interface (API) and a mobile application developed with Flutter. As a result, it was observed that, thanks to the proposed approach, the system reliably rejected non-walnut images and false positive predictions were significantly reduced.

**Keywords:** Deep Learning, Convolutional Neural Networks, Plant Disease Detection, Transfer Learning, EfficientNet.

---

# TABLOLAR LİSTESİ

Tablo 1. Veri kümesinin sınıflara göre dağılımı
Tablo 2. Hastalık sınıflandırma modellerinin karşılaştırılması
Tablo 3. Gate modeli eğitim ve değerlendirme ayarları
Tablo 4. Gate modelinin başarım sonuçları
Tablo 5. İki aşamalı sistemin uçtan uca doğrulama sonuçları

---

# ŞEKİLLER LİSTESİ

Şekil 1. Genel sistem mimarisi
Şekil 2. İki aşamalı sınıflandırma akış şeması
Şekil 3. EfficientNet-B0 hastalık modeli eğitim grafikleri
Şekil 4. Gate modeli eğitim grafikleri
Şekil 5. Mobil uygulama ekran görüntüleri

---

# KISALTMALAR LİSTESİ

| Kısaltma | Açıklama |
|---|---|
| API | Application Programming Interface (Uygulama Programlama Arayüzü) |
| CNN | Convolutional Neural Network (Evrişimli Sinir Ağı) |
| CPU | Central Processing Unit (Merkezi İşlem Birimi) |
| GPU | Graphics Processing Unit (Grafik İşlem Birimi) |
| HTTP | Hypertext Transfer Protocol |
| JSON | JavaScript Object Notation |
| OOD | Out-of-Distribution (Dağılım Dışı) |
| ReLU | Rectified Linear Unit |
| RGB | Red-Green-Blue (Kırmızı-Yeşil-Mavi) |

---

# GİRİŞ

Tarım, dünya nüfusunun gıda ihtiyacının karşılanmasında temel sektörlerden biridir ve bitkisel üretimde yaşanan kayıpların önemli bir bölümü hastalıklardan kaynaklanmaktadır. Ceviz, ekonomik değeri yüksek bir sert kabuklu meyve türü olup, yetiştiriciliği sırasında antraknoz, yaprak leke hastalığı, kurşun deliği hastalığı ve parmakçık akarı gibi çeşitli yaprak hastalıklarına maruz kalmaktadır. Bu hastalıkların erken dönemde teşhis edilmesi, uygun mücadele yöntemlerinin zamanında uygulanabilmesi ve verim kaybının önlenmesi açısından kritik öneme sahiptir. Geleneksel teşhis yöntemleri uzman bilgisi gerektirmekte, zaman almakta ve her üreticinin kolayca erişebileceği bir imkân sunmamaktadır.

Son yıllarda derin öğrenme yöntemleri, görüntü sınıflandırma problemlerinde insan performansına yaklaşan sonuçlar üretmiştir (LeCun, Bengio ve Hinton, 2015). Özellikle evrişimli sinir ağları (CNN), bitki hastalıklarının yaprak görüntülerinden otomatik olarak tespit edilmesinde başarıyla kullanılmıştır (Mohanty, Hughes ve Salathé, 2016; Ferentinos, 2018). Bu yöntemlerin mobil cihazlarla birleştirilmesi, sahadaki üreticinin uzmana ihtiyaç duymadan hızlı bir ön tanı elde etmesini mümkün kılmaktadır.

Bu çalışmada, ceviz yaprağı görüntülerinden hastalık tespiti yapan bir derin öğrenme sistemi geliştirilmiştir. Çalışmanın başlangıcında tek bir evrişimli sinir ağı modeli ile beş sınıflı (dört hastalık ve bir sağlıklı) bir sınıflandırıcı eğitilmiştir. Ancak yapılan denemelerde, sisteme ceviz yaprağı içermeyen bir görüntü verildiğinde dahi modelin bu görüntüyü yüksek güvenle bir hastalık sınıfına atadığı gözlemlenmiştir. Bu durumun, ceviz hastalıklarının baskın renklerinin kahverengi ve siyah tonlarında olması nedeniyle, benzer renk dağılımına sahip ilgisiz görüntülerde belirginleştiği belirlenmiştir. Söz konusu sorun, bir sınıflandırıcının yalnızca eğitildiği sınıflar arasında karar verebildiği, eğitim sırasında görülmeyen bir girdiyi reddedemediği "kapalı küme sınıflandırma" probleminin tipik bir sonucudur (Hendrycks ve Gimpel, 2017).

Bu sorunun giderilmesi amacıyla, çalışmada iki aşamalı bir yaklaşım önerilmiştir. Birinci aşamada, görüntünün ceviz yaprağı olup olmadığına karar veren ikili bir "gate" (kapı) modeli kullanılmaktadır. Yalnızca ceviz yaprağı olarak sınıflandırılan görüntüler, ikinci aşamada hastalık sınıflandırıcısına iletilmektedir. Aksi durumda görüntü reddedilmekte ve kullanıcı uyarılmaktadır. Geliştirilen sistem, bir API ve mobil uygulama aracılığıyla son kullanıcıya sunulmuştur.

Çalışmanın amacı; (i) ceviz yaprağı hastalıklarını yüksek doğrulukla sınıflandırabilen bir derin öğrenme modeli geliştirmek, (ii) ilgisiz/ceviz dışı görüntülerin yol açtığı yanlış pozitif tahminleri ikili bir doğrulama modeliyle ortadan kaldırmak ve (iii) bu yetenekleri kullanıcı dostu bir mobil uygulama üzerinden erişilebilir kılmaktır.

Çalışma boyunca izlenen yöntem ve elde edilen bulgular üç ana bölümde sunulmuştur. Birinci bölümde ceviz hastalıkları ve derin öğrenmeye ilişkin kuramsal çerçeve ile ilgili çalışmalar; ikinci bölümde kullanılan veri kümesi, model mimarileri ve sistem tasarımı; üçüncü bölümde ise deneysel bulgular ve değerlendirmeler ele alınmıştır. Sonuç ve öneriler bölümünde ise elde edilen çıktılar özetlenmiş ve gelecekte yapılabilecek çalışmalara yönelik öneriler sunulmuştur.

---

# BİRİNCİ BÖLÜM
# GENEL BİLGİLER VE İLGİLİ ÇALIŞMALAR

## 1. Ceviz Yaprağı Hastalıkları

Cevizde verim ve kaliteyi düşüren başlıca yaprak hastalıkları fungal ve akar kaynaklı etmenlerden oluşmaktadır. Bu çalışmada ele alınan dört hastalık ve sağlıklı yaprak durumu aşağıda kısaca tanıtılmıştır.

**Antraknoz:** Genellikle fungal bir etmenin neden olduğu, yapraklarda kahverengi-siyah düzensiz lekeler ve erken yaprak dökülmesi ile karakterize edilen bir hastalıktır. Nemli ve yağışlı dönemlerde hızla yayılmaktadır.

**Yaprak Leke Hastalığı (Blotch):** Yapraklarda büyük, düzensiz kahverengi lekeler ve leke kenarlarında sararma ile kendini gösterir. Şiddetli enfeksiyonlarda yaprak dökülmesine yol açar.

**Parmakçık Akarı (Gall Mite):** Akar kaynaklı bir zararlı olup, yaprak yüzeyinde kabarık galler (ur) ve şekil bozuklukları oluşturur.

**Kurşun Deliği Hastalığı (Shot Hole):** Yapraklarda küçük kahverengi lekelerin ortasının dökülmesiyle oluşan delikli bir görünümle karakterizedir.

**Sağlıklı Yaprak (Normal):** Herhangi bir hastalık belirtisi taşımayan, doğal yeşil renk ve dokuya sahip yaprakları ifade eder.

Bu hastalıkların belirtilerinin büyük bölümünün kahverengi ve siyah renk tonlarında yoğunlaştığı dikkat çekmektedir. Bu durum, sınıflandırma modelinin renk dağılımına aşırı duyarlı hâle gelmesine ve benzer renkteki ilgisiz görüntüleri yanlışlıkla hastalıklı olarak değerlendirmesine zemin hazırlamaktadır. Bu gözlem, çalışmanın temel motivasyonlarından biridir.

## 1.1. Derin Öğrenme ve Evrişimli Sinir Ağları

Derin öğrenme, çok katmanlı yapay sinir ağları aracılığıyla verinin ham hâlinden hiyerarşik öznitelikler öğrenen bir makine öğrenmesi yaklaşımıdır (LeCun vd., 2015). Görüntü işleme alanında en yaygın kullanılan derin öğrenme mimarisi evrişimli sinir ağlarıdır. Evrişimli sinir ağları; evrişim (convolution) katmanları aracılığıyla kenar, doku ve şekil gibi düşük seviyeli özniteliklerden başlayarak, derin katmanlarda nesneye özgü yüksek seviyeli özniteliklere kadar uzanan bir temsil hiyerarşisi öğrenir (Krizhevsky, Sutskever ve Hinton, 2012).

ImageNet gibi milyonlarca görüntü içeren büyük ölçekli veri kümelerinin ortaya çıkması (Deng vd., 2009; Russakovsky vd., 2015), derin mimarilerin eğitilebilmesini mümkün kılmış ve VGG (Simonyan ve Zisserman, 2015), ResNet (He, Zhang, Ren ve Sun, 2016) ve EfficientNet (Tan ve Le, 2019) gibi başarılı mimarilerin geliştirilmesine öncülük etmiştir.

**ResNet:** He vd. (2016) tarafından önerilen artık (residual) bağlantılar, çok derin ağların eğitiminde karşılaşılan gradyan kaybolması sorununu azaltmış ve derinliğin artırılmasını mümkün kılmıştır. Bu çalışmada karşılaştırma amacıyla ResNet50 mimarisi kullanılmıştır.

**EfficientNet:** Tan ve Le (2019), ağ derinliği, genişliği ve giriş çözünürlüğünü dengeli biçimde ölçeklendiren bir bileşik ölçekleme (compound scaling) yöntemi önermiştir. Bu sayede EfficientNet modelleri, daha az parametreyle daha yüksek doğruluk elde etmektedir. Çalışmada, hesaplama maliyeti düşük olan EfficientNet-B0 mimarisi tercih edilmiştir.

## 1.2. Transfer Öğrenme

Transfer öğrenme, büyük bir veri kümesi üzerinde önceden eğitilmiş bir modelin öğrendiği bilginin, daha küçük ve farklı bir probleme aktarılması esasına dayanır (Pan ve Yang, 2010). Bu yaklaşımda, ImageNet üzerinde eğitilmiş bir ağın evrişim katmanları (öznitelik çıkarıcı) korunmakta, yalnızca sona eklenen sınıflandırıcı katman hedef probleme göre yeniden eğitilmektedir. Transfer öğrenme, sınırlı veriyle dahi yüksek doğruluk elde edilmesini sağladığından, bitki hastalığı tespiti gibi etiketli verinin görece az olduğu alanlarda sıklıkla kullanılmaktadır (Mohanty vd., 2016).

## 1.3. Kapalı Küme Sınıflandırma ve Dağılım Dışı Tespit

Standart sınıflandırma modelleri, çıkış katmanında Softmax fonksiyonu kullanır ve toplamı bire eşit olasılıklar üretir. Bu yapı gereği model, kendisine verilen her girdiyi, eğitildiği sınıflar arasından birine atamak zorundadır; "bu sınıfların hiçbiri değil" şeklinde bir karar üretemez. Bu durum "kapalı küme" varsayımı olarak adlandırılır. Hendrycks ve Gimpel (2017), Softmax tabanlı güven değerlerinin, dağılım dışı (out-of-distribution) örnekler için dahi yüksek olabildiğini ve bu nedenle tek başına güven eşiğinin güvenilir bir reddetme mekanizması sağlamadığını göstermiştir. Bu çalışmada karşılaşılan, ceviz dışı görüntülerin yüksek güvenle hastalıklı olarak sınıflandırılması sorunu, doğrudan bu olgunun bir sonucudur. Önerilen iki aşamalı yaklaşım, ayrı bir ikili doğrulama modeli aracılığıyla bu soruna pratik bir çözüm sunmaktadır.

## 1.4. İlgili Çalışmalar

Mohanty vd. (2016), 14 mahsul türü ve 26 hastalığı içeren PlantVillage veri kümesi üzerinde derin öğrenme ile %99'un üzerinde doğruluk elde etmiştir. Ferentinos (2018), 58 bitki-hastalık sınıfını kapsayan geniş bir veri kümesinde çeşitli evrişimli mimarileri değerlendirmiş ve yüksek başarım rapor etmiştir. Bu çalışmalar, kontrollü koşullarda elde edilen yüksek doğruluğu ortaya koymakla birlikte, sıklıkla yalnızca yaprak görüntüleri içeren kapalı küme senaryolarına odaklanmıştır. Gerçek dünya kullanımında karşılaşılan ilgisiz/ceviz dışı görüntülerin reddedilmesi konusu, görece daha az ele alınmıştır. Bu bitirme projesi, bu boşluğa yönelik olarak, alan özelinde (ceviz) bir doğrulama aşaması önermesiyle ilgili çalışmalardan ayrışmaktadır.

---

# İKİNCİ BÖLÜM
# MATERYAL VE YÖNTEM

## 2. Veri Kümesi

Çalışmada kullanılan veri kümesi, dört hastalık ve bir sağlıklı sınıf olmak üzere beş sınıfa ait ceviz yaprağı görüntülerinden oluşmaktadır. Veri kümesi, modelin eğitimi ve değerlendirilmesi amacıyla eğitim ve test olmak üzere iki alt kümeye ayrılmıştır. Sınıflara göre görüntü dağılımı Tablo 1'de verilmiştir.

**Tablo 1.** Veri kümesinin sınıflara göre dağılımı

| Sınıf | Eğitim | Test | Toplam |
|---|---|---|---|
| Antraknoz (Anthracnose) | 648 | 162 | 810 |
| Yaprak Leke (Blotch) | 1.354 | 339 | 1.693 |
| Parmakçık Akarı (Gall Mite) | 392 | 98 | 490 |
| Sağlıklı (Normal) | 712 | 178 | 890 |
| Kurşun Deliği (Shot Hole) | 916 | 231 | 1.147 |
| **Toplam** | **4.022** | **1.008** | **5.030** |

Tablo 1'de görüldüğü üzere veri kümesi sınıflar arasında dengesizlik göstermektedir; en kalabalık sınıf (Blotch) ile en az örneğe sahip sınıf (Gall Mite) arasında yaklaşık 3,5 kat fark bulunmaktadır. Bu dengesizliğin etkisini azaltmak amacıyla eğitim aşamasında veri çoğaltma (data augmentation) teknikleri uygulanmıştır.

## 2.1. Görüntü Ön İşleme ve Veri Çoğaltma

Tüm görüntüler, kullanılan evrişimli mimarilerin giriş gereksinimine uygun olarak 224 × 224 piksel boyutuna ölçeklenmiştir. Ardından görüntüler tensöre dönüştürülmüş ve ImageNet veri kümesinin kanal bazlı ortalama ([0,485, 0,456, 0,406]) ve standart sapma ([0,229, 0,224, 0,225]) değerleriyle normalize edilmiştir. Bu normalizasyon, transfer öğrenmede önceden eğitilmiş ağırlıkların tutarlı çalışabilmesi için gereklidir.

Eğitim kümesine, modelin ezberlemesini (overfitting) önlemek ve genelleme yeteneğini artırmak amacıyla aşağıdaki veri çoğaltma işlemleri uygulanmıştır: rastgele yatay çevirme, rastgele dikey çevirme, ±20 derece rastgele döndürme ve parlaklık/kontrast/doygunluk değerlerinde rastgele değişim (color jitter). Doğrulama ve test kümelerine ise yalnızca yeniden boyutlandırma ve normalizasyon uygulanmıştır.

## 2.2. Hastalık Sınıflandırma Modeli

Hastalık sınıflandırması için EfficientNet-B0 ve ResNet50 mimarileri transfer öğrenme yöntemiyle eğitilmiştir. Her iki modelde de ImageNet üzerinde önceden eğitilmiş ağırlıklar kullanılmış ve öznitelik çıkarıcı katmanların ağırlıkları dondurulmuştur (requires_grad = False). Modellerin yalnızca sona eklenen sınıflandırıcı katmanları eğitilmiştir. EfficientNet-B0 için sınıflandırıcı katman; bir bırakma (dropout, 0,3) katmanı, 256 nöronlu tam bağlı katman, ReLU etkinleştirme fonksiyonu, ikinci bir bırakma (0,2) katmanı ve beş çıkışlı (sınıf sayısı kadar) son katmandan oluşturulmuştur.

Modeller, çapraz entropi (cross-entropy) yitim fonksiyonu ve Adam optimizasyon algoritması (Kingma ve Ba, 2015) ile 0,001 öğrenme oranı kullanılarak 25 dönem (epoch) boyunca eğitilmiştir. Doğrulama doğruluğu iyileşmediğinde öğrenme oranını yarıya indiren bir öğrenme oranı zamanlayıcısı (ReduceLROnPlateau) kullanılmıştır. Her dönemde en yüksek doğrulama doğruluğunu veren model ağırlıkları kaydedilmiştir.

## 2.3. İki Aşamalı Sistem ve Gate Modeli

Tek aşamalı sınıflandırıcının ceviz dışı görüntüleri reddedememesi sorununu gidermek amacıyla, sınıflandırma sürecinin önüne bir doğrulama aşaması eklenmiştir. Önerilen iki aşamalı sistemin akışı Şekil 2'de gösterilmiştir.

**Birinci aşama (Gate / Kapı modeli):** Görüntünün ceviz yaprağı olup olmadığına karar veren ikili (binary) bir sınıflandırıcıdır. Model iki sınıf içerir: `walnut_leaf` (ceviz yaprağı) ve `not_walnut_leaf` (ceviz değil). Bu modelin ürettiği "ceviz yaprağı" olasılığı, önceden belirlenen bir eşik değerinin (%60) altında ise görüntü reddedilmekte ve ikinci aşamaya geçilmemektedir.

**İkinci aşama (Hastalık modeli):** Yalnızca birinci aşamayı geçen görüntüler, eğitilen EfficientNet-B0 hastalık modeline iletilmekte ve beş sınıf üzerinden sınıflandırılmaktadır.

Gate modelinin eğitimi için iki sınıflı bir veri kümesi oluşturulmuştur. Pozitif sınıf (`walnut_leaf`), mevcut eğitim kümesindeki beş sınıfa ait tüm ceviz yaprağı görüntülerinden (4.022 adet) oluşturulmuştur. Negatif sınıf (`not_walnut_leaf`) ise, modelin "ceviz dışı" kavramını genelleyebilmesi için çeşitlilik gözetilerek dört farklı kaynaktan derlenmiştir:

- **Imagenette** (Howard, 2019): Günlük nesne ve sahnelerden oluşan ImageNet alt kümesi (1.400 görüntü).
- **Oxford Flowers-102** (Nilsback ve Zisserman, 2008): Çiçek ve bitki görüntüleri (1.400 görüntü). Modelin her yeşil bitkiyi ceviz yaprağı sanmasını önlemek amacıyla eklenmiştir.
- **Imagewoof** (Howard, 2019): Hayvan ve kürk dokularından oluşan ImageNet alt kümesi (800 görüntü).
- **Sentetik koyu dokular:** Çalışmanın motivasyonunu oluşturan, kahverengi ve siyah tonlarda programatik olarak üretilmiş 500 doku görüntüsü. Bu görüntüler düz koyu renk, koyu gradyan ve kahverengi gürültü desenlerini içermektedir.

Toplamda 4.100 negatif görüntü elde edilmiş ve veri kümesi pozitif sınıfla yaklaşık dengeli tutulmuştur. Gate modelinin eğitim ayarları Tablo 3'te özetlenmiştir.

**Tablo 3.** Gate modeli eğitim ve değerlendirme ayarları

| Parametre | Değer |
|---|---|
| Mimari | EfficientNet-B0 (önceden eğitilmiş) |
| Giriş boyutu | 224 × 224 |
| Yığın boyutu (batch size) | 32 |
| Dönem sayısı (epoch) | 15 |
| Öğrenme oranı | 0,001 (Adam) |
| Yitim fonksiyonu | Çapraz entropi |
| Veri bölünmesi | %70 eğitim / %15 doğrulama / %15 test |
| Pozitif / Negatif örnek | 4.022 / 4.100 |

## 2.4. Sistem Mimarisi

Geliştirilen sistem üç bileşenden oluşmaktadır (Şekil 1): (i) model eğitimi ve çıkarım katmanı, (ii) sunucu tarafı API ve (iii) mobil istemci.

Sunucu tarafı, Python programlama dili ve FastAPI çatısı kullanılarak geliştirilmiştir. API, görüntü yüklemeyi kabul eden bir `/predict` uç noktası sunmaktadır. Bu uç noktaya bir görüntü gönderildiğinde, görüntü önce gate modelinden geçirilmekte; ceviz yaprağı olarak doğrulanması durumunda hastalık modeline iletilmektedir. Görüntü reddedildiğinde sunucu, HTTP 422 durum koduyla birlikte kullanıcıyı bilgilendiren bir mesaj döndürmektedir. Başarılı tahminlerde ise hastalık adı, güven değeri, hastalık açıklaması, belirtiler, tedavi önerileri ve tüm sınıflara ait olasılıklar JSON biçiminde döndürülmektedir.

Mobil uygulama, çapraz platform geliştirme imkânı sunan Flutter çatısı ile geliştirilmiştir. Kullanıcı, kameradan veya galeriden bir görüntü seçmekte; uygulama bu görüntüyü API'ye göndermekte ve dönen sonucu kullanıcı dostu bir arayüzde görüntülemektedir. Görüntünün reddedilmesi durumunda kullanıcıya "Ceviz yaprağı tespit edilemedi" uyarısı gösterilmektedir.

Tüm modeller PyTorch derin öğrenme kütüphanesi (Paszke vd., 2019) kullanılarak geliştirilmiş ve eğitim, CUDA destekli bir grafik işlem birimi (GPU) üzerinde gerçekleştirilmiştir.

---

# ÜÇÜNCÜ BÖLÜM
# BULGULAR VE TARTIŞMA

## 3. Hastalık Sınıflandırma Modellerinin Karşılaştırılması

EfficientNet-B0 ve ResNet50 modelleri aynı veri kümesi ve aynı eğitim koşulları altında eğitilmiş ve test kümesi üzerinde değerlendirilmiştir. Elde edilen sonuçlar Tablo 2'de sunulmuştur.

**Tablo 2.** Hastalık sınıflandırma modellerinin karşılaştırılması

| Model | En İyi Doğrulama Doğruluğu (%) | Test Doğruluğu (%) | Eğitim Süresi (dk) |
|---|---|---|---|
| EfficientNet-B0 | 99,00 | **99,31** | 17,06 |
| ResNet50 | 96,85 | 97,22 | 17,55 |

Tablo 2 incelendiğinde, EfficientNet-B0 modelinin hem doğrulama hem de test doğruluğu açısından ResNet50 modelinden daha başarılı olduğu görülmektedir. EfficientNet-B0, ResNet50'ye kıyasla daha az parametreye sahip olmasına rağmen %99,31 test doğruluğu ile daha yüksek başarım sağlamıştır. Bu sonuç, EfficientNet mimarisinin bileşik ölçekleme yaklaşımının verimliliğini doğrular niteliktedir (Tan ve Le, 2019). Eğitim süreleri birbirine yakın olmakla birlikte, daha düşük hesaplama maliyeti ve daha yüksek doğruluğu nedeniyle EfficientNet-B0, sistemin hastalık sınıflandırma modeli olarak seçilmiştir.

## 3.1. Tek Aşamalı Sistemin Sınırlılığı

Seçilen EfficientNet-B0 modeli, test kümesindeki ceviz yaprağı görüntülerinde yüksek doğruluk sağlamasına karşın, sisteme ceviz yaprağı içermeyen görüntüler verildiğinde tutarsız davranış sergilemiştir. Özellikle kahverengi ve siyah tonların baskın olduğu ilgisiz görüntüler, model tarafından yüksek güven değerleriyle (çoğunlukla %90'ın üzerinde) bir hastalık sınıfına atanmıştır. Bu davranışın, Softmax tabanlı kapalı küme sınıflandırmanın dağılım dışı girdilere karşı güvenilir olmamasından kaynaklandığı değerlendirilmiştir (Hendrycks ve Gimpel, 2017). Yalnızca güven eşiği uygulamanın bu sorunu çözmediği; çünkü modelin yanlış kararlarında dahi yüksek güven ürettiği gözlemlenmiştir.

## 3.2. Gate Modelinin Başarımı

Önerilen gate modeli, 15 dönem boyunca eğitilmiş ve daha ilk dönemden itibaren yüksek doğruluğa ulaşmıştır. Modelin başarım sonuçları Tablo 4'te verilmiştir.

**Tablo 4.** Gate modelinin başarım sonuçları

| Metrik | Değer |
|---|---|
| En iyi doğrulama doğruluğu | %99,92 |
| Test doğruluğu | %99,92 |
| Eğitim süresi | 14,78 dk |
| Pozitif örnek sayısı | 4.022 |
| Negatif örnek sayısı | 4.100 |

Gate modelinin %99,92 gibi çok yüksek bir test doğruluğuna ulaşması, "ceviz yaprağı / ceviz değil" ayrımının görsel olarak belirgin bir görev olmasıyla açıklanabilir. Ceviz yaprağının doku, damar yapısı ve genel görünümü, negatif sınıftaki nesne, çiçek, hayvan ve soyut doku görüntülerinden kolaylıkla ayrışmaktadır. Bu durum, hastalık ayrımı gibi daha ince bir görevin ayrı bir modelde tutulmasının da gerekçesini oluşturmaktadır.

## 3.3. İki Aşamalı Sistemin Uçtan Uca Değerlendirilmesi

Geliştirilen iki aşamalı sistem, hem gerçek ceviz yaprağı görüntülerini hem de çeşitli ceviz dışı görüntüleri içeren karma bir test kümesiyle uçtan uca değerlendirilmiştir. Her gruptan rastgele seçilen beşer görüntü ile yapılan değerlendirmenin sonuçları Tablo 5'te sunulmuştur.

**Tablo 5.** İki aşamalı sistemin uçtan uca doğrulama sonuçları

| Görüntü Grubu | Beklenen Karar | Doğru Sonuç |
|---|---|---|
| Gerçek ceviz yaprakları (5 sınıf, 25 görüntü) | Kabul (hastalık tahmini) | 25/25 |
| Sentetik koyu/kahverengi dokular (5 görüntü) | Ret | 5/5 |
| Çiçek görüntüleri (5 görüntü) | Ret | 5/5 |
| Günlük nesneler (5 görüntü) | Ret | 5/5 |
| Hayvan görüntüleri (5 görüntü) | Ret | 5/5 |
| **Toplam** | — | **45/45 (%100)** |

Tablo 5'te görüldüğü üzere, sistem 45 görüntünün tamamında doğru karar üretmiştir. Gerçek ceviz yaprakları yüksek güvenle kabul edilerek hastalık tahmini gerçekleştirilmiş; başta sentetik koyu/kahverengi dokular olmak üzere tüm ceviz dışı görüntüler ise "ceviz yaprağı" olasılığı %0'a yakın değerlerle reddedilmiştir. Bu sonuç, çalışmanın motivasyonunu oluşturan yanlış pozitif sorununun önerilen yaklaşımla giderildiğini göstermektedir.

Sistemin canlı API üzerinden yapılan denemelerinde de tutarlı sonuçlar elde edilmiştir. Gerçek bir ceviz yaprağı görüntüsü gönderildiğinde sistem HTTP 200 durum koduyla hastalık tahminini döndürmüş; koyu/siyah bir doku veya bir çiçek görüntüsü gönderildiğinde ise HTTP 422 durum koduyla görüntüyü reddederek kullanıcıyı uyarmıştır. İki modelin ardışık çalışmasının getirdiği ek gecikme, her iki modelin de hafif (EfficientNet-B0) olması nedeniyle pratikte göz ardı edilebilir düzeyde kalmıştır.

---

# SONUÇ VE ÖNERİLER

Bu bitirme projesinde, ceviz yaprağı görüntülerinden hastalık tespiti yapan, derin öğrenme tabanlı iki aşamalı bir sistem geliştirilmiştir. Çalışmada öncelikle EfficientNet-B0 ve ResNet50 mimarileri transfer öğrenme ile eğitilmiş ve karşılaştırılmıştır. EfficientNet-B0 modeli %99,31 test doğruluğu ile en başarılı hastalık sınıflandırıcısı olarak belirlenmiştir.

Çalışmanın en önemli bulgusu, tek aşamalı bir sınıflandırıcının, ceviz yaprağı içermeyen görüntüleri (özellikle kahverengi ve siyah tonların baskın olduğu görüntüleri) yüksek güvenle bir hastalık sınıfına atadığının tespit edilmesidir. Bu sorunun, kapalı küme sınıflandırmanın doğasından kaynaklandığı ve yalnızca güven eşiğiyle çözülemeyeceği gösterilmiştir. Sorunun giderilmesi için önerilen, görüntünün ceviz yaprağı olup olmadığına karar veren ikili gate modeli, %99,92 test doğruluğuna ulaşmış ve uçtan uca değerlendirmede tüm ceviz dışı görüntüleri başarıyla reddetmiştir. Böylece sistemin gerçek dünya kullanımında daha güvenilir hâle getirildiği değerlendirilmektedir.

Elde edilen sonuçlar, alan özelinde bir doğrulama aşamasının, bitki hastalığı tespit sistemlerinde yanlış pozitifleri azaltmada etkili ve pratik bir yöntem olduğunu ortaya koymaktadır. Geliştirilen sistemin bir API ve mobil uygulama üzerinden sunulması, çözümün son kullanıcı tarafından erişilebilir olmasını sağlamıştır.

Gelecekte yapılabilecek çalışmalar için aşağıdaki öneriler sunulmaktadır:

- **Veri kümesinin genişletilmesi:** Özellikle örnek sayısı düşük olan sınıflar (Parmakçık Akarı) için saha koşullarında çekilmiş daha fazla görüntü toplanarak sınıf dengesizliği azaltılabilir.
- **Hastalık şiddeti tahmini:** Mevcut sistem hastalık türünü belirlemektedir; ileride hastalığın şiddet derecesini (erken/ileri evre) de tahmin eden bir regresyon/sınıflandırma katmanı eklenebilir.
- **Cihaz üzerinde çıkarım:** Modeller TensorFlow Lite veya ONNX gibi biçimlere dönüştürülerek mobil cihaz üzerinde, internet bağlantısı gerektirmeden çalıştırılabilir.
- **Açıklanabilirlik:** Grad-CAM gibi yöntemlerle modelin karar verirken yaprağın hangi bölgelerine odaklandığı görselleştirilerek sistemin güvenilirliği ve yorumlanabilirliği artırılabilir.
- **Dağılım dışı tespit yöntemleri:** Gate modeline ek olarak, olasılık tabanlı dağılım dışı tespit yöntemleri (Hendrycks ve Gimpel, 2017) entegre edilerek reddetme mekanizması daha da güçlendirilebilir.

---

# KAYNAKÇA

Cimpoi, M., Maji, S., Kokkinos, I., Mohamed, S. ve Vedaldi, A. (2014). Describing textures in the wild. *IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 3606-3613.

Deng, J., Dong, W., Socher, R., Li, L.-J., Li, K. ve Fei-Fei, L. (2009). ImageNet: A large-scale hierarchical image database. *IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 248-255.

Ferentinos, K. P. (2018). Deep learning models for plant disease detection and diagnosis. *Computers and Electronics in Agriculture*, 145, 311-318.

He, K., Zhang, X., Ren, S. ve Sun, J. (2016). Deep residual learning for image recognition. *IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 770-778.

Hendrycks, D. ve Gimpel, K. (2017). A baseline for detecting misclassified and out-of-distribution examples in neural networks. *International Conference on Learning Representations (ICLR)*.

Howard, J. (2019). *Imagenette ve Imagewoof veri kümeleri*. fast.ai. https://github.com/fastai/imagenette (Erişim tarihi: 29.05.2026).

Kingma, D. P. ve Ba, J. (2015). Adam: A method for stochastic optimization. *International Conference on Learning Representations (ICLR)*.

Krizhevsky, A., Sutskever, I. ve Hinton, G. E. (2012). ImageNet classification with deep convolutional neural networks. *Advances in Neural Information Processing Systems (NeurIPS)*, 25, 1097-1105.

LeCun, Y., Bengio, Y. ve Hinton, G. (2015). Deep learning. *Nature*, 521(7553), 436-444.

Mohanty, S. P., Hughes, D. P. ve Salathé, M. (2016). Using deep learning for image-based plant disease detection. *Frontiers in Plant Science*, 7, 1419.

Nilsback, M.-E. ve Zisserman, A. (2008). Automated flower classification over a large number of classes. *Indian Conference on Computer Vision, Graphics & Image Processing*, 722-729.

Pan, S. J. ve Yang, Q. (2010). A survey on transfer learning. *IEEE Transactions on Knowledge and Data Engineering*, 22(10), 1345-1359.

Paszke, A., Gross, S., Massa, F., Lerer, A., Bradbury, J., Chanan, G., … Chintala, S. (2019). PyTorch: An imperative style, high-performance deep learning library. *Advances in Neural Information Processing Systems (NeurIPS)*, 32, 8024-8035.

Russakovsky, O., Deng, J., Su, H., Krause, J., Satheesh, S., Ma, S., … Fei-Fei, L. (2015). ImageNet large scale visual recognition challenge. *International Journal of Computer Vision*, 115(3), 211-252.

Sandler, M., Howard, A., Zhu, M., Zhmoginov, A. ve Chen, L.-C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. *IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 4510-4520.

Simonyan, K. ve Zisserman, A. (2015). Very deep convolutional networks for large-scale image recognition. *International Conference on Learning Representations (ICLR)*.

Tan, M. ve Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. *International Conference on Machine Learning (ICML)*, 6105-6114.

---

# EKLER

**Ek-1.** `/predict` API uç noktasının örnek JSON yanıtı (başarılı tahmin).
**Ek-2.** Gate modeli eğitim grafiği (`models/graph_gate.png`).
**Ek-3.** EfficientNet-B0 hastalık modeli eğitim grafiği (`models/graph_efficientnet.png`).
**Ek-4.** Mobil uygulama ekran görüntüleri.
**Ek-5.** Proje kaynak kodu dizini ve dosya açıklamaları.

---

# ÖZGEÇMİŞ

[Öğrencinin Adı SOYADI], [doğum yeri]'nde [doğum yılı] yılında doğdu. Lise öğreniminin ardından Samsun Üniversitesi Mühendislik Fakültesi [...] Mühendisliği Bölümü'nde lisans öğrenimine başladı. İlgi alanları arasında yapay zekâ, derin öğrenme ve mobil uygulama geliştirme yer almaktadır.

---

# EK: WORD BİÇİMLENDİRME NOTLARI (rapora dâhil edilmeyecek — yalnızca size yöneliktir)

Aşağıdaki ayarları Word'de uygulayınız (kılavuz gereği):

- **Kâğıt:** A4. Kenar boşlukları: üst 2,5 / alt 2,5 / sağ 2,5 / sol 3 cm.
- **Yazı tipi:** Times New Roman, 12 punto (ana metin). Tablo/şekil yazıları 10 punto.
- **Satır aralığı:** 1,5. Paragraf önce/sonra 6 nk. Paragraf ilk satır girintisi 1 cm. Metin iki yana yaslı.
- **Başlıklar:** Kalın. Ana başlık sola yaslı girinti 0; 1. derece alt başlık soldan 0,5 cm; 2. derece soldan 1 cm.
- **Sayfa no:** İç kapaktan Giriş'e kadar Romen rakamı (I, II, …; ilk üç sayfada gizli), Giriş'ten itibaren Arap rakamı (1, 2, …; ilk sayfada gizli). Alt-orta.
- **Tablo no** tablonun ÜSTÜNDE, **Şekil no** şeklin ALTINDA. Hepsi ortalı, metin içinde atıf yapılmış.
- **Özet:** 100-250 sözcük (mevcut özet ~190 sözcük, uygundur).
- Dış kapak, iç kapak, onay ve bildirim sayfaları için kılavuzdaki EK-1…EK-4 şablonlarını kullanınız.
- Şekil 1, Şekil 2 ve Şekil 5 (sistem mimarisi, akış şeması, mobil ekranlar) için görseller eklenmelidir; Şekil 3-4 için `models/` klasöründeki hazır grafikler kullanılabilir.
