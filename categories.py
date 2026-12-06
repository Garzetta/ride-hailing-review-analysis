"""Keyword taxonomy for Indonesian ride-hailing complaints (multi-label)."""
import re

CATEGORIES = {
    "Driver availability & waiting": [
        r"lama", r"nunggu", r"menunggu", r"tunggu", r"susah (?:dapat|dapet|dpt|cari|nyari|mencari)",
        r"(?:ga|gak|nggak|tidak|tdk|g|ngga|belum) (?:dapat|dapet|dpt|ada) driver", r"cari(?:in)? driver",
        r"nyari driver", r"mencari driver", r"driver (?:ga|gak|tidak|nggak) ada", r"\d+ ?(?:jam|menit)",
        r"sejam", r"berjam", r"kelamaan", r"lambat", r"driver (?:yang |yg )?(?:jauh|jaih)", r"jarak jemput",
        r"(?:ga|gak|tidak|belum) (?:datang|dateng)", r"dapet dapet", r"dapat dapat",
    ],
    "Cancellations": [r"cancel", r"cencel", r"batal", r"cansel", r"cancle", r"nolak", r"menolak", r"ditolak"],
    "Driver behaviour": [
        r"sopan", r"kasar", r"ugal", r"marah", r"bentak", r"judes", r"nyolot", r"bohong", r"tipu",
        r"minta (?:tambah|uang|lebih|ongkos)", r"nyuruh", r"menyuruh", r"disuruh", r"suruh",
        r"tidak ramah", r"ga ramah", r"gak ramah", r"merokok", r"bau", r"ngebut", r"nyasar",
        r"tidak (?:sesuai|mau) (?:titik|jemput)", r"(?:ga|gak) mau (?:jemput|nganter|ngantar|anter)",
        r"diturunin", r"diturunkan", r"pelecehan", r"mabuk", r"tidak profesional",
    ],
    "Price & fees": [
        r"mahal", r"harga", r"tarif", r"ongkos", r"ongkir", r"biaya", r"argo", r"naik(?:in)? harga",
        r"kemahalan", r"fee", r"surge", r"rb\b", r"ribu",
    ],
    "Budget mode (Hemat/Murah)": [r"hemat", r"murah", r"ekonomis", r"saver", r"\bpelan\b"],
    "Promo & vouchers": [r"promo", r"voucher", r"vocer", r"voucer", r"voc\b", r"diskon", r"discount", r"gratis ongkir",
                          r"cashback", r"kupon", r"langganan", r"membership", r"gojek plus", r"grab unlimited"],
    "App bugs & performance": [
        r"error", r"eror", r"bug", r"lemot", r"lag\b", r"nge-?lag", r"loading", r"force close", r"crash",
        r"keluar sendiri", r"ngehang", r"hang\b", r"gangguan", r"(?:ga|gak|g|tidak|nggak)\s?bisa (?:dibuka|buka|masuk|login|order|pesan)",
        r"gabisa", r"update", r"versi", r"tampilan", r"fitur", r"sistem", r"berat",
    ],
    "Account & login": [r"akun", r"login", r"log in", r"otp", r"verifikasi", r"ditangguhkan", r"tangguh",
                         r"blokir", r"diblokir", r"suspend", r"daftar", r"registrasi", r"nomor hp", r"no hp"],
    "Maps & location": [r"titik", r"lokasi", r"alamat", r"maps?\b", r"gps", r"peta", r"pin\b", r"rute", r"muter"],
    "Payment, wallet & refund": [
        r"bayar", r"pembayaran", r"saldo", r"gopay", r"ovo", r"kaspro", r"top ?up", r"isi ulang", r"refund",
        r"dana\b", r"uang", r"qris", r"tunai", r"cash\b", r"pay ?later", r"payleter", r"slik", r"kepotong", r"terpotong", r"debit",
    ],
    "Customer service": [r"\bcs\b", r"customer service", r"layanan pelanggan", r"komplain", r"complain",
                          r"lapor", r"pusat bantuan", r"bantuan", r"respon", r"chat bot", r"chatbot", r"\bbot\b", r"admin"],
    "Food & delivery order issues": [
        r"makanan", r"gofood", r"grabfood", r"grab food", r"go food", r"resto", r"restoran", r"merchant",
        r"menu", r"tumpah", r"dingin", r"pesanan (?:salah|kurang|tidak sesuai|ga sesuai)", r"gosend", r"gomart",
        r"grabmart", r"paket", r"kurir",
    ],
    "Driver welfare & commission": [
        r"kasi?h?an (?:driver|pengemudi|mitra)", r"potongan (?:\d|aplikasi|driver|untuk)", r"komisi", r"aplikator",
        r"pendapatan", r"penghasilan", r"kerja rodi", r"d?zalim", r"d?zolim",
    ],
    "Ads & notifications": [r"iklan", r"notif", r"spam", r"pop ?up"],
}

_COMPILED = {k: re.compile("|".join(v)) for k, v in CATEGORIES.items()}

def categorize(text: str):
    t = (text or "").lower()
    return [k for k, rx in _COMPILED.items() if rx.search(t)]
