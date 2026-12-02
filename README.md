# Easy Code (`ec`)

> Bahasa pemrograman ramah pemula & all-in-one runtime — dengan varian **Bahasa Indonesia** penuh (`.ecid`).

[English version → README.en.md](README.en.md)

```ec
note Program pertamamu
name = ask "What is your name?"
show "Hello,", name
```

```ecid
catatan Program pertamamu
nama = tanya "Siapa namamu?"
tampilkan "Halo,", nama
```

## Kenapa Easy Code?

- **Ramah pemula** — tanpa boilerplate, tanpa titik koma, tanpa kurung kurawal. Blok ditulis dengan indentasi.
- **Bahasa lokal** — `.ecid` memakai kata kunci Bahasa Indonesia (`tampilkan`, `jika`, `ulangi`, ...) dengan logika yang identik dengan `.ec`.
- **Satu perintah untuk semuanya** — `ec` menjalankan file Easy Code *dan* `.js`, `.jsx`, `.tsx`, `.py`, `.php`.
- **Command-Function** — `fc` bisa menyimpan perintah instan, lalu dimunculkan dari terminal dengan `ec appear`.

> **Status: v0.1 (prototipe / implementasi referensi).** Implementasi saat ini ditulis dalam Python
> (transpile ke Python). Lihat [Roadmap](#roadmap).

## Instalasi

Butuh Python 3.9+.

```bash
git clone https://github.com/nztools-rehan/easy-code.git
cd easy-code
pip install -e .
ec version
```

Tanpa install: `python -m ec run examples/halo.ec`

## Mulai cepat

```bash
ec run examples/halo.ec          # atau: ec jalankan examples/halo.ecid
ec list examples/fungsi.ec       # atau: ec daftar examples/fungsi.ecid
ec appear world                  # atau: ec munculkan dunia
ec run examples/multi/hello.py   # menjalankan bahasa lain
```

## Sintaks

Blok ditentukan oleh **indentasi** (titik dua di akhir baris bersifat opsional).
Komentar: `//` atau `note` (`.ec`) / `catatan` (`.ecid`).

| Konsep               | `.ec`                  | `.ecid`                  |
|----------------------|------------------------|--------------------------|
| Cetak                | `show "Halo"`          | `tampilkan "Halo"`       |
| Input                | `nama = ask "Nama?"`   | `nama = tanya "Nama?"`   |
| Impor                | `use "alat.ec"`        | `pakai "alat.ecid"`      |
| Fungsi               | `fc nama(a, b)`        | `fc` / `fungsi nama(a, b)` |
| Command-Function     | `fc kode1("show hi")`  | `fc kode1("tampilkan hai")` |
| Panggil              | `call sapa()`          | `panggil sapa()`         |
| Kembalikan           | `give hasil`           | `beri hasil`             |
| Variabel             | `set umur = 15` / `umur = 15` | `atur umur = 15` / `umur = 15` |
| Variabel tetap       | `fix versi = 1.0`      | `tetap versi = 1.0`      |
| Boolean / Null       | `true` `false` `empty` | `benar` `salah` `kosong` |
| Jika / Atau jika / Lainnya | `if` `elif` `else` | `jika` `atau jika` `lainnya` |
| Logika               | `and` `or` `not`       | `dan` `atau` `bukan`     |
| Ulangi N kali        | `repeat 5`             | `ulangi 5`               |
| Selama               | `while hidup == true`  | `selama hidup == benar`  |
| Setiap item          | `each x in daftar`     | `setiap x di daftar`     |
| Berhenti / Lewati    | `stop` / `skip`        | `henti` / `lewati`       |

Contoh lengkap ada di folder [`examples/`](examples).

### Detail ramah pemula

- `ask` / `tanya` otomatis mengubah jawaban berupa angka menjadi angka.
- `show a, b` mencetak beberapa nilai dipisah spasi; boolean tampil sebagai `true/false` (`.ec`) atau `benar/salah` (`.ecid`).
- `show halo dunia` (tanpa tanda kutip) dicetak sebagai teks biasa bila bukan ekspresi yang valid.
- `fix`/`tetap` tidak bisa diubah lagi — mencoba mengubahnya menghasilkan error yang jelas.
- Pesan error berbahasa Inggris untuk `.ec` dan Indonesia untuk `.ecid`, menunjuk nomor baris dan isi barisnya.

### Command-Function & `ec appear`

`fc` dengan satu string membungkus perintah instan **atau** nilai keluaran:

```ec
fc world("hello_world")        note bukan perintah  -> dicetak apa adanya
fc code1("show hello world")   note perintah        -> dieksekusi
```

```bash
ec appear world      # hello_world
ec appear code1      # hello world
ec appear add 10 5   # 15   (fc biasa dengan argumen)
```

`ec appear` hanya mengeksekusi `fc` yang diminta (bukan seluruh program). Tanpa `-f <file>`,
`ec` mencari `main.ec` / `main.ecid`, lalu semua file `.ec` / `.ecid` di folder aktif.

## CLI

```
ec run <file>              (alias: ec jalankan)   .ec .ecid .js .jsx .tsx .py .php
ec appear <fc> [args...]   (alias: ec munculkan)  [-f file]
ec list <file>             (alias: ec daftar)
ec highlight <file>        (alias: ec warna)      tampilkan file dengan warna sintaks
ec version | ec help
```

### Pesan error & highlight

Jika ada kode yang salah, `ec` langsung menunjukkan **file**, **baris**, cuplikan kode berwarna,
penanda posisi, dan urutan pemanggilan fungsi:

```
Error: 'total' belum ada. Buat dulu dengan: atur total = ...
  --> contoh.ecid:3

   2 | fungsi hitung(a)
 > 3 |     beri a + total
     |              ^^^^^
   4 |

Dipanggil dari:
  contoh.ecid:6  (utama)
  contoh.ecid:9
```

- `file:baris` bisa diklik di terminal VS Code dan kebanyakan terminal modern.
- Warna otomatis aktif di terminal interaktif. Matikan dengan `NO_COLOR=1`, paksa dengan `FORCE_COLOR=1`.
- **Highlight di editor:** ekstensi VS Code ada di [`editors/vscode`](editors/vscode) (petunjuk pasang di sana).

### Multi-runtime

| Ekstensi | Runtime yang dipakai (urutan prioritas) |
|----------|------------------------------------------|
| `.js`    | `bun run` → `node`                       |
| `.jsx` `.tsx` | `bun run` → `npx tsx`               |
| `.py`    | Python                                   |
| `.php`   | `php`                                    |

Runtime-nya harus terpasang di komputer; jika tidak, `ec` memberi tahu cara memasangnya.

## Struktur proyek

```
ec/
  keywords.py     kamus kata kunci .ec vs .ecid + pesan error
  transpiler.py   .ec/.ecid -> Python (nomor baris 1:1)
  runtime.py      eksekusi, appear, list, pelaporan error
  runners.py      multi-runner (.js .jsx .tsx .py .php)
  highlight.py    pewarnaan sintaks di terminal
  cli.py          perintah `ec`
editors/vscode/   ekstensi syntax highlighting VS Code (.ec / .ecid)
tools/            gen_grammar.py: hasilkan grammar dari keywords.py
examples/         contoh program
tests/            unit test (unittest, tanpa dependensi)
docs/             spesifikasi asli proyek
```

## Roadmap

- [x] Spesifikasi sintaks & kamus `.ec` / `.ecid`
- [x] Transpiler + runtime referensi (Python)
- [x] CLI `ec run / appear / list`
- [x] Integrasi multi-runner
- [ ] Grammar formal (EBNF) + parser sungguhan (menggantikan transpile berbasis baris)
- [ ] Interpreter native (Rust / Zig / Go) untuk satu binary tanpa dependensi
- [ ] Interpolasi string (`"Halo {nama}"`), tipe daftar/kamus yang lebih ramah
- [ ] REPL (`ec` tanpa argumen), `ec init`, `ec test`
- [x] Syntax highlighting VS Code + pesan error berwarna
- [ ] Publikasi ekstensi ke VS Code Marketplace, dukungan editor lain (Vim, Sublime)
- [ ] Varian bahasa lain (`.ecjv` Jawa, `.ecsu` Sunda, ...?)

## Berkontribusi

Lihat [CONTRIBUTING.md](CONTRIBUTING.md). Jalankan test: `python -m unittest discover -s tests -v`.

## Lisensi

[MIT](LICENSE)
