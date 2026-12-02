# Berkontribusi / Contributing

Terima kasih sudah tertarik membantu Easy Code! / Thanks for helping out!

## Cara cepat / Quick start

```bash
git clone https://github.com/<username>/easy-code.git
cd easy-code
python -m unittest discover -s tests -v   # jalankan test
python -m ec run examples/halo.ec          # coba langsung tanpa install
```

## Aturan emas

1. **Ramah pemula dulu.** Setiap fitur harus lebih mudah dipahami pemula daripada padanannya di bahasa lain.
2. **`.ec` dan `.ecid` harus identik secara logika.** Kata kunci baru wajib ditambahkan di *kedua* varian
   (`ec/keywords.py`) beserta test dan contohnya.
3. **Pesan error harus manusiawi** dan menunjuk baris yang benar.
4. Tambahkan test di `tests/` untuk setiap perubahan perilaku.

## Ide kontribusi

Lihat bagian *Roadmap* di `README.md`. Label `good first issue` cocok untuk pemula.
Terjemahan dokumentasi & varian bahasa daerah/bahasa lain juga sangat diterima.
