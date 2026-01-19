import sys, json, os
from datetime import datetime
from PyQt6.QtWidgets import *
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QHeaderView, QSizePolicy


DB_FILE = "inventory_karate.json"

# ================= JSON DATABASE =================
def init_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump({"barang": [], "transaksi": []}, f, indent=4)

def load_db():
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ================= STYLE =================
def apply_style(app):
    app.setStyleSheet("""
        QWidget {
            font-family: Segoe UI;
            font-size: 13px;
            background-color: #f4f6f8;
        }
        QWidget#sidebar {
            background-color: #1e293b;
        }
        QPushButton {
            background-color: #2563eb;
            color: white;
            padding: 10px;
            border-radius: 6px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #1d4ed8;
        }
        QLineEdit, QComboBox {
            padding: 8px;
            border-radius: 6px;
            border: 1px solid #ccc;
            background: white;
        }
        QGroupBox {
            border: 1px solid #d1d5db;
            border-radius: 8px;
            margin-top: 15px;
            padding-top: 30px;
            background-color: white;
        }
        QGroupBox::title {
            subcontrol-origin: content;
            subcontrol-position: top left;
            padding: 0 8px;
            font-weight: bold;
        }
        QHeaderView::section {
            background-color: #e5e7eb;
            padding: 6px;
            font-weight: bold;
        }
    """)

# ================= MASTER BARANG =================
class BarangWindow(QWidget):
    data_changed = pyqtSignal()

    def __init__(self):
        super().__init__()

        box = QGroupBox("Master Barang")

        self.nama = QLineEdit()
        self.kategori = QComboBox()
        self.harga = QLineEdit()
        self.stok = QLineEdit()

        self.nama.setPlaceholderText("Nama Barang")
        self.kategori.addItems(["Baju Karate (GI)", "Sabuk", "Pelindung", "Aksesoris"])
        self.harga.setPlaceholderText("Harga")
        self.stok.setPlaceholderText("Stok Awal")

        btn = QPushButton("Simpan Barang")
        btn.clicked.connect(self.simpan)

        form = QVBoxLayout()
        for w in (self.nama, self.kategori, self.harga, self.stok, btn):
            form.addWidget(w)
        box.setLayout(form)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Nama", "Kategori", "Harga", "Stok"])
        # Agar tabel mengisi seluruh area
        self.table.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        # Agar kolom melebar otomatis (FULL WIDTH)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # Rapikan tampilan
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        layout = QHBoxLayout(self)
        layout.addWidget(box, 1)
        layout.addWidget(self.table, 3)

        self.load_data()

    def load_data(self):
        self.table.setRowCount(0)
        for i, b in enumerate(load_db()["barang"], start=1):
            self.table.insertRow(self.table.rowCount())
            for c, v in enumerate([i, b["nama"], b["kategori"], b["harga"], b["stok"]]):
                self.table.setItem(self.table.rowCount()-1, c, QTableWidgetItem(str(v)))

    def simpan(self):
        if not self.nama.text() or not self.harga.text() or not self.stok.text():
            QMessageBox.warning(self, "Error", "Data belum lengkap")
            return

        db = load_db()
        db["barang"].append({
            "nama": self.nama.text(),
            "kategori": self.kategori.currentText(),
            "harga": int(self.harga.text()),
            "stok": int(self.stok.text())
        })
        save_db(db)

        self.load_data()
        self.data_changed.emit()

        self.nama.clear()
        self.harga.clear()
        self.stok.clear()

# ================= TRANSAKSI =================
class TransaksiWindow(QWidget):
    data_changed = pyqtSignal()

    def __init__(self, jenis):
        super().__init__()
        self.jenis = jenis

        box = QGroupBox("Stok Masuk" if jenis == "IN" else "Penjualan")

        self.combo = QComboBox()
        self.jumlah = QLineEdit()
        self.jumlah.setPlaceholderText("Jumlah")

        btn = QPushButton("Simpan Transaksi")
        btn.clicked.connect(self.simpan)

        layout = QVBoxLayout(box)
        layout.setSpacing(12)          # Jarak antar widget
        layout.setContentsMargins(12, 20, 12, 12)  # Margin dalam GroupBox

        label = QLabel("Pilih Barang")
        layout.addWidget(label)
        layout.addSpacing(8)           # Jarak khusus antara judul dan label

        layout.addWidget(self.combo)
        layout.addWidget(self.jumlah)
        layout.addWidget(btn)


        main = QVBoxLayout(self)
        main.addWidget(box)
        main.addStretch()

        self.load_barang()

    def load_barang(self):
        self.combo.clear()
        data = load_db()["barang"]
        if not data:
            self.combo.addItem("Data barang kosong")
            self.combo.setEnabled(False)
            return

        self.combo.setEnabled(True)
        for b in data:
            self.combo.addItem(f'{b["nama"]} | Stok: {b["stok"]} | Rp {b["harga"]}', b)

    def simpan(self):
        if not self.combo.isEnabled() or not self.jumlah.text().isdigit():
            return

        jumlah = int(self.jumlah.text())
        barang = self.combo.currentData()
        db = load_db()

        for b in db["barang"]:
            if b["nama"] == barang["nama"]:
                if self.jenis == "OUT" and jumlah > b["stok"]:
                    QMessageBox.warning(self, "Error", "Stok tidak cukup")
                    return

                b["stok"] += jumlah if self.jenis == "IN" else -jumlah

                db["transaksi"].append({
                    "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "barang": b["nama"],
                    "jenis": self.jenis,
                    "jumlah": jumlah,
                    "total": jumlah * b["harga"] if self.jenis == "OUT" else 0,
                    "stok_akhir": b["stok"]
                })
                break

        save_db(db)

        QMessageBox.information(self, "Sukses", "Transaksi berhasil")
        self.jumlah.clear()
        self.load_barang()
        self.data_changed.emit()

# ================= RIWAYAT =================
class RiwayatWindow(QWidget):
    def __init__(self):
        super().__init__()

        box = QGroupBox("Riwayat Transaksi")
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["Tanggal", "Barang", "Jenis", "Jumlah", "Total", "Stok Akhir"]
        )
        # Agar tabel mengisi seluruh area
        self.table.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        # Agar kolom melebar otomatis (FULL WIDTH)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # Optional: rapikan tampilan
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)

        layout = QVBoxLayout(box)
        layout.setSpacing(10)
        layout.setContentsMargins(12, 28, 12, 12)  # Jarak judul ke tabel

        layout.addSpacing(8)   # Jarak khusus dari judul
        layout.addWidget(self.table)

        main = QVBoxLayout(self)
        main.addWidget(box)

        self.load_data()

    def load_data(self):
        self.table.setRowCount(0)
        for t in reversed(load_db()["transaksi"]):
            self.table.insertRow(self.table.rowCount())
            for c, v in enumerate(t.values()):
                self.table.setItem(self.table.rowCount()-1, c, QTableWidgetItem(str(v)))

# ================= MAIN =================
class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Inventory Gudang Peralatan Karate")
        self.resize(1200, 680)

        self.barang = BarangWindow()
        self.masuk = TransaksiWindow("IN")
        self.keluar = TransaksiWindow("OUT")
        self.riwayat = RiwayatWindow()

        self.barang.data_changed.connect(self.refresh_all)
        self.masuk.data_changed.connect(self.refresh_all)
        self.keluar.data_changed.connect(self.refresh_all)

        self.stack = QStackedWidget()
        for w in (self.barang, self.masuk, self.keluar, self.riwayat):
            self.stack.addWidget(w)

        sidebar = QVBoxLayout()
        for text, idx in [
            ("Master Barang", 0),
            ("Stok Masuk", 1),
            ("Penjualan", 2),
            ("Riwayat", 3)
        ]:
            btn = QPushButton(text)
            btn.clicked.connect(lambda _, i=idx: self.stack.setCurrentIndex(i))
            sidebar.addWidget(btn)
        sidebar.addStretch()

        side = QWidget()
        side.setObjectName("sidebar")
        side.setLayout(sidebar)

        layout = QHBoxLayout(self)
        layout.addWidget(side, 1)
        layout.addWidget(self.stack, 5)

    def refresh_all(self):
        self.barang.load_data()
        self.masuk.load_barang()
        self.keluar.load_barang()
        self.riwayat.load_data()

# ================= RUN =================
if __name__ == "__main__":
    init_db()
    app = QApplication(sys.argv)
    apply_style(app)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
