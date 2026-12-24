# Jatuh Sumenep: protokol uji kelayakan
Dibekukan 24 Des 2026, sebelum riwayat orbit dibuka. Perubahan setelah ini harus dicatat.

## Pertanyaan
Dengan data yang tersedia saat itu, apakah waktu jatuh bisa diprediksi cukup baik untuk mendukung keputusan peringatan?

## Objek
Semua Falcon 9 tingkat 2, orbit transfer lonjong. Waktu jatuh (UTC) dari katalog GCAT, Jonathan McDowell.

| NORAD | Peluncuran | Waktu jatuh |
|---|---|---|
| 41730 (Sumenep) | 14 Agu 2016 | 26 Sep 2016 02:26 |
| 42802 | 23 Jun 2017 | 2 Nov 2017 18:13 |
| 43701 | 15 Nov 2018 | 15 Apr 2019 02:10 |
| 43588 | 7 Agu 2018 | 26 Des 2020 22:29 |
| 44050 | 22 Feb 2019 | 3 Jan 2021 13:29 |
| 57494 | 3 Agu 2023 | 21 Sep 2023 11:40 |

Dipilih karena waktu jatuhnya tercatat sampai menit tanpa tanda ragu. Itu bisa membuat sampel condong ke kasus yang terpantau baik.

## Aturan
1. Prediksi dibuat untuk 24, 6 dan 3 jam sebelum jatuh.
2. Hanya memakai orbit dengan CREATION_DATE sebelum jam prediksi. Cuaca antariksa: nilai yang sudah terbit saat itu, bukan nilai final.
3. Hambatan udara dikalibrasi dari orbit sebelumnya, bukan dari waktu jatuh.
4. Metode disetel pada lima roket lain. Sumenep dijalankan sekali, paling akhir.
5. Pembanding sederhana: laju susut orbit terakhir diteruskan lurus, dengan rentang 25% dari sisa waktu.

## Gugur kalau
- kurang dari 4 dari 6 waktu jatuh masuk rentang 90%, atau
- prediksi 3 jam tidak mengalahkan pembanding pada interval score (rentang lebar kena penalti, jadi tidak bisa lolos dengan menebak lebar), atau
- data orbit terlalu jarang pada 24 jam terakhir.

Enam kasus cuma cukup untuk saringan, bukan bukti ketelitian.

## Hasil awal (orbit perkiraan, bukan orbit asli)
Propagator: gravitasi + J2 + atmosfer NRLMSIS yang ikut berotasi, RK4 10 detik.
- Tanpa hambatan udara, energi bergeser 4e-10 dalam 24 jam. Langkah 10 vs 2,5 detik beda paling besar 2,6 menit.
- Orbit terbitan 92 x 788 km dimasukkan mentah: median sisa waktu 0,8 jam, padahal kenyataannya sekitar 2,5 jam. Penyebab yang diduga: angka itu elemen rata-rata, bukan ketinggian sesaat, dan arah perigee tidak diketahui. Belum terbukti sampai orbit aslinya dibuka.
- Lebar rentang 90% kalau orbit diketahui (enam arah perigee):

| Ketidakpastian perigee / hambatan | Sisa 2,5 jam | Sisa 6 jam |
|---|---|---|
| 1 km / 10% | 83-97 menit | 194-249 menit |
| 2 km / 20% | 123-207 menit | 398-475 menit |
| 3 km / 30% | 188-405 menit | 706-830 menit |

Satu putaran orbit terakhir sekitar 93 menit.

---
# Catatan 24 Des 2026, siang

## Yang berubah dari protokol
- **Sumenep tidak lagi buta.** Orbit terakhir dan hitungan jatuhnya sudah dibuka untuk menguji simulator, dan versi atmosfer diselidiki setelah hasilnya terlihat. Sumenep sekarang ilustrasi, bukan bukti. Penilaian lulus atau gugur hanya dari lima roket lain (minimal 4 dari 5 masuk rentang), dan setelan tidak boleh diubah lagi setelah datanya dibuka.
- Sumber orbit diganti ke formulir CelesTrak (tanpa akun). Kalau berkasnya tidak punya CREATION_DATE, orbit dianggap baru tersedia beberapa jam setelah epoch; jedanya ditetapkan sebelum prediksi dijalankan.

## Sumber terbuka yang dipakai
Ted Molczan, SeeSat-L, 26 Sep 2016: https://www.satobs.org/seesat/Sep-2016/0203.html (orbit terakhir, skrip GMAT, lintasan).

## Hasil putar ulang Sumenep
Orbit terakhir: epoch 25 Sep 2016 23:52 UTC, ketinggian sesaat 106 x 783 km (elemen rata-ratanya 92 x 788 km), Cd.A/m = 0,00607 m2/kg.

| Hitungan | Jatuh ke permukaan (UTC) |
|---|---|
| Molczan 2016, GMAT + MSISE-90 | 02:27, 6,4 LS 116,0 BT |
| Simulator ini, NRLMSISE-00 | 02:26, 8,6 LS 110,8 BT |
| Simulator ini, NRLMSIS 2.1, hambatan sama | 03:18, 4,2 LS 48,3 BB (Atlantik) |

Nilai hambatan di atas dikalibrasi untuk atmosfer lama. Kalau dinaikkan 20%, NRLMSIS 2.1 memberi waktu yang sama. Jadi hambatan wajib dikalibrasi ulang untuk tiap model atmosfer.

Rentang 90% dari orbit itu, titik 80 km, NRLMSISE-00, 1.000 simulasi:

| Perigee / hambatan | Rentang (UTC) | Lebar | Titik 80 km di kotak sekitar Indonesia |
|---|---|---|---|
| 1 km / 10% | 02:08-03:40 | 93 menit | 21% |
| 2 km / 20% | 00:59-05:01 | 243 menit | 13% |
| 3 km / 30% | 00:45-06:36 | 351 menit | 11% |

Kotak: 11 LS-6 LU, 95-141 BT, termasuk laut dan negara tetangga. Peluang untuk Madura saja jauh lebih kecil dan belum dihitung.

## Arsip lain yang dicek
- planet4589.org/space/elements: terbuka, tapi tidak memuat jam-jam terakhir roket pembanding.
- Hugging Face juliensimon/space-track-tle-history: perlu login, tidak dipakai.

---
# Catatan 24 Des 2026: uji pakai data GitHub
Sumber: riwayat commit github.com/Tilakkumar13/fallen (data turunan CC BY 4.0, asal CelesTrak). Cap waktu commit dipakai supaya prediksi tidak memakai orbit dari masa depan.

- **Objek:** semua roket bekas dan serpihan yang jatuh 4 Nov-23 Des 2026 dan punya cukup orbit. Satelit tidak ikut karena bisa bermanuver.
- **Aturan:** prediksi dibuat 24 dan 72 jam sebelum awal hari jatuh. Hambatan dari sekitar 2 hari orbit terakhir. Ketidakpastian 20% dari sisa waktu. Pembanding: laju susut diteruskan lurus, +/-25%.
- **Kesalahan yang diperbaiki:** jalan pertama salah memasangkan baris TLE antarobjek dan hasilnya dibuang. Aturan uji tidak diubah.

| Prediksi dibuat | Kena | Pembanding kena | Median galat (dari sisa waktu) |
|---|---|---|---|
| 24 jam sebelumnya | 9 dari 9 | 0 dari 9 | 10% |
| 72 jam sebelumnya | 7 dari 7 | 0 dari 7 | 9% |

"Kena" = rentang 90% beririsan dengan hari jatuh yang tercatat.

## Batasnya
- Waktu jatuh sebenarnya cuma tercatat sampai tanggal. Skala 3-6 jam BELUM teruji, jadi kriteria gugur 3 jam yang asli belum dijawab.
- 16 prediksi berasal dari 9 objek, jadi tidak semuanya independen. Pembandingnya lemah.
- Semua orbit hampir melingkar, tidak seperti roket Sumenep yang lonjong.

---
# Catatan 24 Des 2026: percobaan machine learning pertama
Metode: koreksi neural untuk kepadatan NRLMSISE-00, dilatih lewat penurunan orbit; hambatan tiap objek dihitung dari separuh pertama segmen. 4 jaringan kecil, dirata-rata.
Data latih: 599 objek, 4.784 segmen, orbit terbit sebelum 28 Nov 2026. Uji: 41 objek yang jatuh Desember, tidak ikut dilatih; 39 satelit dan 2 roket.
Waktu acuan: orbit terakhir (median 4,3 jam sebelum jatuh) + fisika. Jadi acuannya bukan pengamatan langsung.

| Ukuran | Fisika | Fisika + neural |
|---|---|---|
| Galat hambatan hari berikutnya, objek baru (median log) | 0,094 | 0,074 |
| Sama, di bawah 250 km (hanya 40 segmen) | 0,056 | 0,035 |
| Galat waktu jatuh / sisa waktu, 24 jam (median; rata-rata) | 0,103; 0,234 | 0,103; 0,243 |
| 48 jam | 0,142; 0,206 | 0,117; 0,206 |
| 72 jam | 0,148; 0,184 | 0,137; 0,182 |

Kesimpulan: hambatan lebih baik, waktu jatuh BELUM terbukti lebih baik. Data latih di bawah 250 km cuma 4%.

---
# Catatan 24 Des 2026: ML versi 2
**Model:** GRU membaca riwayat hambatan 4 hari, lalu mengoreksi sisa waktu dari fisika. Keluarannya batas bawah 5%, tengah, dan batas atas 95%. Rata-rata 5 jaringan.
**Latih:** 21.817 contoh simulasi berantakan (udara berfluktuasi, hambatan melonjak, orbit bergalat), lalu 5.732 contoh nyata dari 142 objek. Label nyata = waktu turun ke ketinggian yang lebih rendah. Data nyata sebelum 28 Nov 2026, objek uji dikeluarkan.
**Pemilihan:** varian "sim+real" dipilih dari objek validasi, bukan dari Desember.

Galat waktu jatuh / jarak prediksi, 41 objek Desember (rata-rata; median):

| Model | 24 jam | 48 jam | 72 jam |
|---|---|---|---|
| Fisika | 0,234; 0,105 | 0,209; 0,146 | 0,185; 0,149 |
| GRU, data nyata saja | 0,191; 0,086 | 0,179; 0,087 | 0,165; 0,128 |
| GRU, simulasi saja | 0,216; 0,106 | 0,188; 0,109 | 0,149; 0,102 |
| **GRU, simulasi + nyata** | **0,190; 0,078** | **0,171; 0,144** | **0,133; 0,104** |
| LSTM peramal hambatan (versi sederhana) | 0,280; 0,127 | 0,279; 0,206 | 0,254; 0,204 |

Gabungan per objek: 0,209 -> 0,165. Selang bootstrap 95% perbaikan: 0,005-0,092. Lebih baik di 25 dari 41 objek.

## Batasnya
- Rentang "90%" cuma memuat 85%, 78% dan 80% waktu acuan (24, 48, 72 jam). Terlalu sempit, harus dilebarkan.
- 39 dari 41 objek uji adalah satelit. Dua roketnya: hasil campuran.
- Objek Desember sudah dipakai menilai ML versi 1, jadi tidak lagi sepenuhnya baru.
- Waktu acuan berasal dari orbit terakhir + fisika, bukan pengamatan langsung.
- LSTM di sini tiruan sederhana dengan data 7 minggu, bukan hasil paper Andaristiyan dkk.

## Ujian buta
`ramalan_buta.csv`: ramalan 61 objek yang masih mengorbit pada data terakhir (24 Des 2026 01:30 UTC), dibekukan 24 Des 2026 03:59 UTC.
SHA-256: 8ced88f40ee5bd436a535519d50b031cfddeeca213e0213d7372d0578c3d5679
Tidak ada roket di daftar ini. Rentangnya belum dilebarkan.


## Misi 2: Sampit, ZhuQue-2E Y4 tahap dua (NORAD 101070), 18 Oktober 2026

**Tujuan.** Menghitung sebaran waktu dan tempat jatuh hanya dari orbit publik terakhir, lalu membandingkannya dengan kejadian.

**Data masuk.** TLE epoch 18 Okt 2026 06:56:31 UTC (dimuat Astronomical Society of Brunei Darussalam, sumber NY2O). Cuaca antariksa: `data/sw.csv`.

**Model.** SGP4 pada epoch, lalu integrasi RK4 dengan gravitasi J2-J4 dan atmosfer NRLMSISE-00 (`zq.py`, `zq_ens.py`). Pecah di 78 km, lalu satu lempeng ringan (Cd*A/m = 0,05 m2/kg, asumsi) turun sampai tanah.

**Hambatan udara (Cd*A/m).** Tiga taksiran yang tidak memakai lokasi jatuh: 0,0033 (laju peluruhan di TLE), 0,0045 (tahap Falcon 2016 diskalakan), 0,0125 (nilai yang mereproduksi ramalan Aerospace Corporation 08:37 UTC). Rata-rata log 0,0057 dan simpangan 0,70 dipakai apa adanya. Kecepatan awal diberi galat 0,25 m/s.

**Hasil 1.000 simulasi.**
| Ukuran | Nilai |
|---|---|
| Waktu mencapai 78 km, persentil 5/50/95 (UTC) | 08:26 / 10:26 / 17:36 |
| Kejadian (dilaporkan pelacak dan POLSA) | sekitar 10:33 |
| Sampai tanah di dalam jendela ramalan 07:37-09:37 | 279 |
| Masih di atas 78 km saat jendela tutup | 708 |
| Jatuh di kotak Indonesia | 32 |
| Jatuh dalam 50 km dari Sampit | 1 (27 km) |

**Batas yang harus diakui.** Ini satu kasus, dihitung setelah kejadiannya diketahui, jadi bukan ramalan buta. Median yang dekat dengan kejadian bisa sebagian kebetulan karena sebarannya lebar. Taksiran ketiga berasal dari ramalan resmi, jadi tidak sepenuhnya independen. Model ML tidak dipakai di sini karena butuh riwayat orbit empat hari dan hanya satu orbit yang tersedia.
