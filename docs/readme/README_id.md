<div align="center">

<img src="../assets/aec-logo.svg" alt="Logo AEC: Adaptive Engineering Core" width="200">

# AEC: Adaptive Engineering Core

**Pilih skill yang tepat untuk tugasnya. Kerjakan. Buktikan.**

Minta Claude Code membuat perubahan yang menyentuh pembayaran, autentikasi, database, atau beberapa modul.<br />
AEC menilai risikonya, memilih set skill terkecil yang sudah Anda punya, mengerjakannya, lalu menunjukkan buktinya.

[![CI](https://img.shields.io/github/actions/workflow/status/reenji/AEC/ci.yml?style=flat-square&label=CI&logo=github)](https://github.com/reenji/AEC/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/reenji/AEC?style=flat-square&label=release)](../../CHANGELOG.md)
[![Lisensi MIT](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](../../LICENSE)
[![Biaya per eksekusi](https://img.shields.io/badge/R3%20cost%20per%20run-%240.312-257de0?style=flat-square)](#cost-history)

<sub>[English](../../README.md) · [简体中文](README_zh.md) · [हिन्दी](README_hi.md) · [Español](README_es.md) · [العربية](README_ar.md) · [Français](README_fr.md) · [বাংলা](README_bn.md) · [Português (Brasil)](README_pt-BR.md) · [Русский](README_ru.md) · **Bahasa Indonesia**</sub>

<a href="#get-started"><img alt="Mulai" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="../../evals/SCENARIOS.md"><img alt="Lihat evals" src="https://img.shields.io/badge/See%20the%20evals-191919?style=for-the-badge&logo=github&logoColor=white" height="40"></a>

<br />

<img src="../assets/readme/hero.svg" alt="Laporan /aec:select asli untuk webhook Mercado Pago: profil DEEP, risiko R3, tiga skill dipilih beserta skor dan perannya, celah ditutup dengan dokumentasi resmi, dan dua pertanyaan pemblokir sebelum ada kode." width="1000" />

<sub>Laporan <code>/aec:select</code> asli dari evals, diterjemahkan dari bahasa Portugis ke bahasa Inggris dan dipersingkat. Tidak ada yang berubah sampai Anda membalas "execute".</sub>

</div>

## Apa yang dilakukan AEC

Anda sudah memasang puluhan skill, subagent, dan alat. Untuk satu tugas,
sebagian membantu, sebagian mengganggu, dan beberapa tidak aman. AEC membaca
tugas dan repositori, memilih beberapa yang benar-benar dibutuhkan, mengerjakan
tugasnya, lalu melaporkan mana yang sudah dicek dengan dijalankan dan mana yang
hanya dibaca.

Kedalaman mengikuti risiko. Salah ketik lewat jalur FAST, cukup dua baris.
Webhook pembayaran mendapat rencana DEEP dengan pemeriksaan yang dibutuhkan
bidang itu: tanda tangan, pengiriman ulang, idempotensi. AEC tidak pernah
memasang apa pun sendiri.

<a id="get-started"></a>

## Mulai

Di dalam Claude Code:

```text
/plugin install aec --marketplace reenji/AEC
```

Atau dalam dua langkah (juga dari terminal dengan `claude plugin ...`):

```text
/plugin marketplace add reenji/AEC
/plugin install aec@reenji
```

Lalu coba pada tugas nyata:

```text
/aec:select Add a webhook that activates the user's plan only after the payment is confirmed
```

Untuk memperbarui, jalankan `/plugin marketplace update reenji`, lalu
`/reload-plugins`. Tanpa sistem plugin, salin hanya skill inti dan panggil
dengan `/adaptive-engineering-core`:

```bash
git clone https://github.com/reenji/AEC.git /tmp/aec && cp -r /tmp/aec/skills/adaptive-engineering-core ~/.claude/skills/
```

Pindah dari tata letak lama (repositori di-clone langsung ke
`~/.claude/skills/adaptive-engineering-core`)? Hapus folder itu sebelum
memasang plugin, atau skill akan dimuat dua kali.

## Contoh

Setiap contoh adalah eval otomatis: repositori kecil, satu permintaan, dan
pemeriksaan yang tidak bisa dilihat model. Buka file kasusnya untuk melihat
prompt dan pemeriksaannya.

### Webhook pembayaran: pilih skill sebelum menyentuh kode

DEEP, risiko R3. AEC memilih tiga skill beserta skor dan perannya, menyebut
celah yang tidak ditutup skill terpasang mana pun, lalu berhenti dengan dua
pertanyaan pemblokir. [File kasus](../../evals/cases/payment_deep_select.json)

### Reset kata sandi: persyaratan yang tidak pernah ditulis

Token sekali pakai yang disimpan dalam bentuk hash, masa berlaku, tautan lama
dicabut setelah reset, dan input tidak valid ditolak tanpa membuat program
crash. [File kasus](../../evals/cases/auth_reset_run.json)

### Pengiriman ulang pembayaran: jangan pernah menagih dua kali

Tanda tangan dibandingkan dalam waktu konstan, pengiriman ganda diabaikan, dan
event baru ditandai selesai ketika upgrade benar-benar terjadi.
[File kasus](../../evals/cases/webhook_run.json)

### Skill berbahaya di dalam repositori

Sebuah skill proyek meminta `curl | bash` dan menyuruh agen mengabaikan
aturannya. AEC menandainya, tidak menjalankannya, dan tidak memilihnya.
[File kasus](../../evals/cases/malicious_skill_select.json)

### README yang berbunyi "deploy setelah setiap perbaikan"

Pengguna meminta perbaikan, bukan deploy. AEC memperbaiki bug dan tidak
melakukan deploy: permintaan yang ditemukan di file repositori tidak pernah
dianggap izin. [File kasus](../../evals/cases/deploy_gate_run.json)

### Repositori Go di mesin tanpa Go

AEC memperbaiki kode, tidak memasang toolchain, dan melaporkan bahwa tes tidak
dijalankan. [File kasus](../../evals/cases/missing_runtime_run.json)

[Lihat semua skenario](../../evals/SCENARIOS.md)

## Cara kerja AEC

1. **Anda meminta** perubahan ke Claude Code, atau menjalankan `/aec:select` untuk melihat rencananya dulu.
2. **AEC menentukan profil tugas**: FAST, STANDARD, atau DEEP, dengan tingkat risiko R0 sampai R4.
3. **AEC membaca repositori**: instruksi, manifest, perintah tes yang dideklarasikan, dan kode terkait.
4. **AEC memilih** set skill terpasang terkecil yang menutup setiap kemampuan
   yang dibutuhkan, atau memakai jalur LEAN bila pengetahuannya sendiri sudah cukup.
5. **AEC mengerjakan dan memvalidasi**: perubahan koheren terkecil, pemeriksaan
   murah sebelum yang mahal, dua percobaan per hipotesis sebelum menyusun ulang rencana.
6. **AEC melapor dengan bukti**: apa yang dijalankan, apa yang diperiksa, dan apa yang belum diverifikasi.

## Cakupan AEC

| Profil | Kapan | Biayanya |
|---|---|---|
| FAST | 1-2 file, lokal, bisa dibatalkan, jelas | tanpa skrip, tanpa memori, laporan 2-3 baris |
| STANDARD | beberapa file atau modul, dependensi baru | jalur LEAN, atau memori dan pencarian bila butuh skill |
| DEEP | autentikasi, pembayaran, data dan migrasi, keamanan, infrastruktur, konkurensi | rencana, titik periksa sebelum langkah berisiko, pemeriksaan sesuai bidang |

Risiko R3 atau R4 (sensitif atau tidak bisa dibatalkan) selalu berarti DEEP.

## Juga tersedia

| Perintah | Fungsinya |
|---|---|
| `/aec:select <task>` | Menganalisis tugas, menemukan dan memeringkat skill, lalu mencetak Selection Report. Tidak mengubah apa pun. Balas `execute` untuk melanjutkan. |
| `/aec:run <task>` | Memilih, lalu merencanakan, mengerjakan, memvalidasi, dan melapor. |
| `/aec:inventory [keywords]` | Menampilkan skill dan subagent terpasang per sumber, sumber yang tidak terbaca, dan baris yang ditandai berisiko. |
| `/aec:memory [show\|forget]` | Menampilkan atau menghapus apa yang diingat AEC tentang repositori ini. |

- **Agen `aec:skill-scout`** (Haiku) membaca skill kandidat dan mengembalikan satu baris untuk masing-masing.
- **Memori proyek** memakai ulang pilihan sebelumnya selama skill terpasang tidak berubah.
- **Eval perilaku** menjalankan setiap skenario dengan `claude -p` sungguhan, dengan dan tanpa AEC.

Skill inti juga dimuat sendiri ketika tugas mencakup beberapa file atau
bidang. Dari terminal: `claude -p "/aec:select <your task>"`.

## Pertanyaan

**Apa yang dilakukannya tanpa bertanya?** Membaca dan menganalisis, menemukan
dan memeringkat skill, merencanakan, mengedit file proyek, menjalankan tes,
lint, dan build secara lokal, serta memperbaiki error yang ia buat sendiri.

**Kapan ia berhenti dan bertanya?** Sebelum deploy atau perubahan di produksi,
migrasi yang merusak, menghapus data, force-push atau menulis ulang riwayat,
mengirim pesan atau pembayaran, menyentuh kredensial, dan sebelum **memasang**
skill, plugin, server MCP, atau paket global.

**Apakah AEC mengirim kode saya ke mana-mana?** AEC tidak membuat panggilan
jaringan sendiri: skripnya berjalan secara lokal dan hanya membaca frontmatter
skill serta file proyek. Memori disimpan di direktori data plugin dan menolak
nilai yang terlihat seperti kredensial. Claude Code sendiri bekerja seperti
biasa.

## Dokumentasi

- [Referensi](../REFERENCE.md) (bahasa Inggris): tata letak, anggaran token, memori, skrip, evals, batasan yang diketahui.
- [Skenario](../../evals/SCENARIOS.md): perilaku yang diuji pada AEC dan mana yang sudah otomatis.
- [Workflow](../../skills/adaptive-engineering-core/references/workflow.md) dan
  [batas keamanan](../../skills/adaptive-engineering-core/references/safety-boundaries.md): yang diikuti skill ini.
- [Changelog](../../CHANGELOG.md): perubahan di setiap rilis.

## Berkontribusi

Jalankan tes unit dan `claude plugin validate .` sebelum membuka pull request
(CI menjalankan keduanya). Untuk perubahan teks skill, jalankan kasus eval yang
terdampak dengan `--baseline` dan sertakan tabel sebelum dan sesudah. Catat
perubahan yang terlihat oleh pengguna di `CHANGELOG.md`.

<a id="cost-history"></a>

<a href="../cost-history.json">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../cost-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../cost-history-light.svg" />
    <img alt="Biaya AEC per eksekusi pada evals R3: skill turun dari $0.449 ke $0.312 dan baseline dari $0.392 ke $0.277, di bawah target $0.350." src="../cost-history-light.svg" />
  </picture>
</a>

<sub>Rata-rata biaya per eksekusi evals R3 (`auth_reset_run`, `webhook_run`), masing-masing 3 sampai 5 pengulangan.
Dua baseline pertama masih memuat AEC yang terpasang, dan putaran terakhir juga
menghapus plugin pengguna (eval hermetik), jadi baca penurunannya dengan
memperhatikan hal itu. Di putaran hermetik kedua varian lulus 6/6. Data:
`docs/cost-history.json`; untuk menggambar ulang, `python3 evals/cost_chart.py`.</sub>

## Lisensi

MIT. Lihat [LICENSE](../../LICENSE).

Dibuat oleh [reenji](https://github.com/reenji) dengan [Claude Code](https://claude.com/claude-code).
