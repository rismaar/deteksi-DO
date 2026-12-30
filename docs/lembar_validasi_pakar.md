# Lembar Validasi Pakar
**Sistem Pakar Deteksi Dini Risiko Dropout Mahasiswa (Rule-Based & Certainty Factor)**

---

## Identitas Pakar
- **Nama Lengkap & Gelar** : ........................................................
- **Jabatan / Peran**      : Dosen Wali / Kaprodi / Konselor / Lainnya: ...............
- **Program Studi / Inst.** : ........................................................
- **Tanggal Validasi**     : ........................................................

## Petunjuk Pengisian (±15 Menit)
1. Mohon tinjau **Bagian A** (9 aturan `IF–THEN` dan rekomendasi) serta berikan penilaian apakah aturan tersebut relevan untuk deteksi dini risiko *dropout* di semester 1.
2. Pada kolom **CF Pakar**, berikan nilai tingkat keyakinan Anda terhadap kesimpulan aturan (rentang `0.00 – 1.00`):
   - `0.20` = Sangat tidak yakin / sangat lemah
   - `0.40` = Sedikit yakin
   - `0.60` = Cukup yakin
   - `0.80` = Yakin
   - `1.00` = Sangat yakin
3. Pada **Bagian B**, mohon tentukan tingkat risiko **menurut penilaian Anda sendiri** untuk 6 contoh kasus mahasiswa.

---

## Bagian A — Validasi Basis Aturan (`R01`–`R09`)

| ID | Kondisi (`IF`) | Kesimpulan (`THEN`) | CF Data (`SB_Res`) | Rekomendasi Intervensi | Status (`✓ Setuju` / `Revisi` / `Hapus`) | CF Pakar (`0–1`) | Catatan / Saran |
|---|---|---|---:|---|---|---|---|
| **R01** | `sks_enrolled_sem1 > 0` **AND** `evaluations_sem1 == 0` | `risiko_dropout_tinggi` | 0.99 | Hubungi mahasiswa segera untuk memastikan status keaktifan studi dan jadwalkan konseling darurat bersama dosen wali | | | |
| **R02** | `tuition_up_to_date == false` **AND** `sks_pass_ratio_sem1 < 0.7` | `risiko_dropout_tinggi` | 0.98 | Arahkan mahasiswa ke bagian keuangan untuk opsi cicilan atau bantuan UKT dan pantau rencana studi semester depan | | | |
| **R03** | `age_at_enrollment >= 25` **AND** `tuition_up_to_date == false` | `risiko_dropout_tinggi` | 0.97 | Tawarkan fleksibilitas jadwal konsultasi akademik serta koordinasikan keringanan biaya kuliah bagi mahasiswa yang bekerja | | | |
| **R04** | `sks_enrolled_sem1 > 0` **AND** `sks_pass_ratio_sem1 < 0.5` | `risiko_dropout_tinggi` | 0.98 | Jadwalkan konseling intensif bersama dosen wali dan susun rencana perbaikan studi (RPS) minggu ini | | | |
| **R05** | `tuition_up_to_date == false` **AND** `sks_pass_ratio_sem1 >= 0.7` | `risiko_dropout_sedang` | 0.65 | Arahkan ke bagian keuangan untuk skema pembayaran fleksibel agar kendala biaya tidak menghentikan registrasi semester berikutnya | | | |
| **R06** | `debtor == true` **AND** `scholarship_holder == false` | `risiko_dropout_sedang` | 0.73 | Berikan informasi program bantuan biaya pendidikan atau beasiswa internal kampus | | | |
| **R07** | `sks_enrolled_sem1 > 0` **AND** `0.5 <= sks_pass_ratio_sem1 < 0.8` | `risiko_dropout_sedang` | 0.55 | Rekomendasikan tutor sebaya atau kelas tambahan untuk mata kuliah yang belum lulus | | | |
| **R08** | `sks_enrolled_sem1 > 0` **AND** `sks_pass_ratio_sem1 >= 0.8` **AND** `gpa_sem1 >= 2.75` **AND** `tuition_up_to_date == true` | `risiko_dropout_rendah` | 0.83 | Pertahankan performa akademik; arahkan ke kegiatan pengembangan diri atau asisten praktikum | | | |
| **R09** | `sks_enrolled_sem1 == 0` **AND** `tuition_up_to_date == true` | `perlu_review_data` | 0.50 | Periksa status akademik mahasiswa secara manual (transfer, konversi SKS, cuti, atau data belum lengkap) | | | |

> *Pertanyaan tambahan singkat:*
> 1. Apakah ada faktor lokal penting lain di kampus yang perlu ditambahkan pada versi berikutnya?
>    ..................................................................................................................................
> 2. Apakah ambang batas (`IPK`, `rasio lulus SKS`, `usia`) di atas sudah sesuai dengan kebijakan akademik kampus?
>    ..................................................................................................................................

---

## Bagian B — Uji Kesesuaian Pakar (*Expert Agreement Test*)

Pilih salah satu kategori risiko menurut penilaian Anda: **`Tinggi`** / **`Sedang`** / **`Rendah`** / **`Perlu Review`**.

| Kasus | SKS Diambil | SKS Lulus | Evaluasi / Ujian | IPK Sem 1 | UKT Lancar? | Debitur? | Beasiswa? | Usia Masuk | Penilaian Pakar | Catatan |
|---|---:|---:|---:|---:|---|---|---|---:|---|---|
| **K1** | 18 | 0 | 0 | 0.00 | Ya | Tidak | Tidak | 19 | | |
| **K2** | 18 | 6 | 12 | 1.80 | Tidak | Ya | Tidak | 20 | | |
| **K3** | 18 | 15 | 18 | 3.10 | Tidak | Tidak | Tidak | 27 | | |
| **K4** | 18 | 12 | 18 | 2.60 | Ya | Tidak | Tidak | 19 | | |
| **K5** | 18 | 18 | 18 | 3.60 | Ya | Tidak | Ya | 18 | | |
| **K6** | 0 | 0 | 0 | 0.00 | Ya | Tidak | Tidak | 21 | | |

> *Cara menghitung tingkat kesesuaian (untuk BAB IV laporan):*
> $$\text{Agreement Rate} = \frac{\text{Jumlah kasus yang sesuai dengan output sistem}}{6} \times 100\%$$

---

## Bagian C — Pengesahan

Dengan ini saya menyatakan telah meninjau dan memberikan masukan terhadap basis aturan serta contoh kasus di atas untuk keperluan penelitian/proyek akademik.

Tanda tangan Pakar,



( ........................................................ )
