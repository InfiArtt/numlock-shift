# Num Lock Shift Fix untuk NVDA

[Read in English](../README.md)

Num Lock Shift Fix adalah add-on untuk [pembaca layar NVDA](https://www.nvaccess.org/). Waktu Num Lock nyala,
add-on ini ngasih seluruh numpad ke program yang lagi kamu pakai, termasuk Shift ditambah tombol numpad. Tanpa
add-on ini, NVDA ngambil Shift ditambah tombol numpad sebagai perintahnya sendiri, padahal Num Lock nyala.

## Masalahnya

Waktu Num Lock nyala, numpad ngetik angka dan NVDA nggak ikut campur. Tapi Windows punya aturan lama: selama
Shift ditahan, numpad bertingkah seolah Num Lock mati, dan Windows ngelepas Shift dulu sebelum ngirim tombolnya.
Jadi Shift+numpad 1 sampai sebagai End, Shift+numpad 4 sebagai panah kiri, dan Shift+numpad 0 sebagai Insert.

NVDA dengar persis apa yang dia dengar kalau Num Lock mati. Shift+numpad 1 ngejalanin "pindahin review cursor ke
huruf sebelumnya", Shift+numpad 8 ngebaca baris, dan Shift+numpad 0 jadi tombol NVDA. Programnya nggak pernah
dapat tombol itu. Ctrl+numpad nggak kena, karena aturan ini cuma buat Shift.

Kamu bisa dengar sendiri pakai input help (NVDA+1): Num Lock nyala, tekan Shift+numpad 1. NVDA bilang "left
shift", lalu "numpad 1" dan perintah review cursor, bukan Shift+angka.

Ini penting di game dan program yang pakai Shift bareng numpad, misalnya buat ngarahin ke atas sementara numpad
ngasih arah.

## Yang dilakukan

Selama Num Lock nyala:

- Shift+numpad 1 sampai 9 dan titik dikirim ke program, sama kayak tanpa NVDA.
- Shift+numpad 0 bukan tombol NVDA. Tombol ini juga dikirim ke program.
- Tombol yang ditekan bareng tombol NVDA tetap punya NVDA.

Selama Num Lock mati, nggak ada yang berubah: numpad punya perintah review NVDA, dan numpad 0 (Insert) jadi
tombol NVDA kalau kamu milih itu.

Kebanyakan program ngelakuin apa yang Windows lakuin dengan tombol itu. Di kotak teks, Shift+numpad 4 milih satu
huruf ke kiri, sama kayak Shift+panah kiri. Program yang ngebaca numpad sendiri, misalnya game, bisa bedain
tombol numpad dari tombol panah dan ngebacanya sebagai Shift+angka.

## Kebutuhan

NVDA 2025.1 atau yang lebih baru.

## Cara pasang

Unduh file `.nvda-addon` dari [rilis terbaru](https://github.com/InfiArtt/numlock-shift/releases/latest), buka
filenya, terima pemasangannya, lalu restart NVDA.

## Lisensi

GPL-2.0, sama kayak NVDA. Lihat [COPYING.txt](../COPYING.txt).
