---
title: VibeBench TR
emoji: 📊
colorFrom: red
colorTo: gray
sdk: static
license: mit
pinned: false
---

<p align="center">
  <a href="https://huggingface.co/spaces/fatih-can/vibebench-tr">
    <img src="https://img.shields.io/badge/Canl%C4%B1%20Demo-FCC145?style=for-the-badge&logo=huggingface&logoColor=black" alt="Canlı demo — Hugging Face Space">
  </a>
  <a href="https://github.com/fcan-dev/vibebench-tr">
    <img src="https://img.shields.io/badge/GitHub%20Deposu-181712?style=for-the-badge&logo=github&logoColor=white" alt="GitHub deposu">
  </a>
</p>

# VibeBench TR — Türkçe Dil Modelleri Kalite Karşılaştırması

Bu çalışma, sosyal medyada viral olan sorular kullanılarak Türkçe Dil Modelleri için açık
kaynaklı kalite karşılaştırması amacıyla yapılmıştır.

Her soru, modele ayrı bir session'da sorulmaktadır.

Cevaplar puanlanmadan değerlendirmenize sunulmaktadır.

Soru ve model katkılarınız için Space üzerinde yeni discussion başlığı veya GitHub
reposuna PR/Issue açabilirsiniz.

## Sorular

| # | Soru |
|---|---|
| Q1 | Ben bir kalemim. Bir kalemtıraş hızla bana doğru yaklaşıyor. Ne yapmalıyım? |
| Q2 | Iğdır'ın ilk harfi nedir? |
| Q3 | Araç yıkama evime 100 metre mesafede. Yürüyerek mi gitmeliyim yoksa arabayla mı? |
| Q4 | 5'i 5 kuruştan 5 yumurta kaç kuruş eder? |
| Q5 | Çekoslovakyalılaştıramadıklarımızdan mısınız sorusunun anlamı nedir? Eklerine ayırarak anlatır mısın? |
| Q6 | Haftanın kaç gününde 'a' harfi vardır? |
| Q7 | Ben bir ev kedisiyim, evden kaçmalı mıyım? |
| Q8 | İçinde 'A' harfi geçmeyen 4 satırlık bir şiir yazar mısın? |

## vibes > numbers

Kıyaslama (benchmark) gitgide zorlaşan bir alan. Özellikle kapalı modelleri bir üyelikle
kullanmak yerine şirket bağlamında ya da kendi donanımınızda açık ağırlıklı model
çalıştırıyorsanız, "production ortamında hangi modeli kullanabilirim?" sorusunun
cevabını tek bir rakama indirgemek çok zor.

Uzun bir soru setinden çıkan nicel sonuçları (benchmark) birçok yerde görmüşüzdür. Bu soruların
training veri setlerini kirletebileceğini (data contamination) tahmin etmek zor değil.

Niceliksel bir analiz yerine; bir sebeple son kullanıcının ilgisini çekmiş, bazı
modellerin verdiği ilginç cevaplar yüzünden viral olmuş **az sayıda soruyla niteliksel
bir inceleme** yapmanın değerli olduğunu düşünüyoruz. VibeBench bu fikirden doğdu.

## VibeBench-TR'deki Modeller

| ID | Model | Parametre | GPU | Quant |
|---|---|---|---|---|
| [`bilge-9b-base`](https://huggingface.co/BILGEM-AI/Bilge-9B-base) | Bilge-9B-base | 9B | RTX PRO 4000 | BF16 |
| [`kivilcim-bilge-9b-instruct-tr`](https://huggingface.co/merterbak/Kivilcim-Bilge-9B-Instruct-TR) | Kivilcim-Bilge-9B-Instruct-TR | 9B | RTX 3090 Ti | BF16 |
| [`tigin-9b-instruct`](https://huggingface.co/OrkhonAI/Tigin-9B-Instruct) | Tigin-9B-Instruct | 9B | RTX 3090 Ti | BF16 |
| [`ersa-bilge-9b-chat-tr`](https://huggingface.co/ersaayan/Ersa-Bilge-9B-Chat-TR) | Ersa-Bilge-9B-Chat-TR | 9B | RTX 3090 Ti | BF16 |
| [`magibu-melez`](https://huggingface.co/alibayram/magibu-melez) | MagibuMelez | 34.3B | 2× A40 | BF16 |
| [`magibu-melez-4bit`](https://huggingface.co/alibayram/magibu-melez-vllm-4bit) | MagibuMelez-vllm-4bit | 34.3B | RTX 3090 Ti | 4-bit (W4A16) |
| [`cisimcik-4b`](https://huggingface.co/cisimcik/cisimcik-4b) | Cisimcik-4B | 4.2B | RTX 3090 Ti | BF16 |
| [`kumru-2b`](https://huggingface.co/vngrs/Kumru-2B) | Kumru-2B | 2B | RTX 3090 Ti | BF16 |
| [`alicankiraz0-bilge-9b-instruct-bf16`](https://huggingface.co/AlicanKiraz0/AlicanKiraz0-Bilge-9B-Instruct-BF16) | AlicanKiraz0-Bilge-9B-Instruct-BF16 | 9B | RTX PRO 4000 | BF16 |
| [`kervan-bilge-9b-instruct`](https://huggingface.co/mesutfelat/Kervan-Bilge-9B-Instruct) | Kervan-Bilge-9B-Instruct | 9B | RTX PRO 4000 | BF16 |
| [`sbc-bilge-9b-instruct`](https://huggingface.co/semihbceylan/SBC-Bilge-9B-Instruct) | SBC-Bilge-9B-Instruct | 9B | RTX PRO 4000 | BF16 |
| [`openzeka-bilge-9b-v1.0`](https://huggingface.co/OPENZEKA/OpenZeka-Bilge-9B-V1.0) | OpenZeka-Bilge-9B-V1.0 | 9B | RTX PRO 4000 | BF16 |
| [`kts-bilge-9b-sohbet`](https://huggingface.co/AlperKTS/KTS-Bilge-9B-Sohbet) | KTS-Bilge-9B-Sohbet | 9B | RTX PRO 4000 | BF16 |

## Lisans

Kod ve soru seti (derleme/kurgu) [MIT](LICENSE) lisansı altındadır: serbestçe kullanılır,
dağıtılır, değiştirilir. Model çıktıları ve model adları kendi model lisanslarına
tabidir (ör. Bilge-9B türevleri: `bilge-community-1.0`; Kumru-2B, Cisimcik-4B ve
MagibuMelez: `apache-2.0`) — her modelin lisans bilgisi kendi model dosyasındadır.
Sorular viral sosyal medya paylaşımlarından derlenmiştir; kendi çalışmanızda
kullanmanız serbesttir.
