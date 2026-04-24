import streamlit as st
from auth import login
from crud import get_data, get_data_by_month, tambah_data, update_data, delete_data
import pandas as pd
import io
from datetime import date
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(page_title="PhoneHub Admin", layout="wide", page_icon="📱")

# ================================================================
#  GLOBAL CSS
# ================================================================
st.markdown(
    """
<style>

/* ================= BASE ================= */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
    background-color: #f8fafc !important;
}

#MainMenu, footer, header { visibility: hidden; }

.block-container {
    padding: 20px !important;
}

/* ================= COLOR SYSTEM ================= */
:root {
    --bg: #f8fafc;
    --card: #ffffff;
    --border: #e5e7eb;
    --text: #0f172a;
    --muted: #64748b;

    --primary: #6366f1;
    --primary-hover: #4f46e5;

    --success: #22c55e;
    --danger: #ef4444;
}

/* ================= SIDEBAR ================= */
section[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid var(--border) !important;
}

section[data-testid="stSidebar"] * {
    color: var(--text) !important;
}

section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    height: 42px;
    border-radius: 8px;
    border: none;
    background: transparent;
    color: var(--muted);
    text-align: left;
    padding: 0 12px;
    font-size: 14px;
    transition: 0.2s;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: #f1f5f9;
    color: var(--text);
}

/* ================= BUTTON ================= */
.stButton > button {
    background: var(--primary);
    color: white !important;
    border-radius: 8px;
    border: none;
    font-size: 13px;
    padding: 6px 12px;
}

.stButton > button:hover {
    background: var(--primary-hover);
}

/* ================= INPUT ================= */
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    background: white !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px;
    color: var(--text) !important;
}

/* ================= CARD ================= */
.card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px;
}

/* ================= TABLE ================= */
.table-container {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
}

.table-header {
    background: #f1f5f9;
    font-weight: 600;
    font-size: 13px;
}

.table-row {
    border-top: 1px solid var(--border);
    font-size: 13px;
}

.table-cell {
    padding: 10px;
}

/* ================= TOAST ================= */
.toast {
    position: fixed;
    top: 20px;
    right: 20px;
    background: white;
    border-left: 4px solid var(--success);
    padding: 12px 16px;
    border-radius: 8px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}

/* ================= CLEAN SPACING ================= */
h1, h2, h3 {
    color: var(--text);
}

</style>
""",
    unsafe_allow_html=True,
)


# ================================================================
#  HELPERS
# ================================================================
def _css(raw):
    st.markdown(f"<style>{raw}</style>", unsafe_allow_html=True)


def _html(raw):
    st.markdown(raw, unsafe_allow_html=True)


def fmt_rp(n):
    return f"Rp {int(n):,}".replace(",", ".")


# ================================================================
#  SESSION DEFAULTS
# ================================================================
defaults = {
    "login": False,
    "menu": "Dashboard",
    "edit_id": None,
    "page": 1,
    "toast": None,  # {"msg": str, "type": "success"|"error"}
    "confirm_delete_id": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ================================================================
#  TOAST NOTIFICATION
# ================================================================
def show_toast():
    t = st.session_state.get("toast")
    if t:
        color = "#10b981" if t["type"] == "success" else "#ef4444"
        icon = "✅" if t["type"] == "success" else "❌"
        _html(
            f"""
        <div class="toast-success" style="border-color:{color};border-left-color:{color}">
            <span style="font-size:18px">{icon}</span>
            <div>
                <div style="font-size:13px;font-weight:600;color:var(--text)">{t['msg']}</div>
            </div>
        </div>
        """
        )
        st.session_state["toast"] = None


# ================================================================
#  LOGIN PAGE
# ================================================================
def render_login():
    _css(
        """
    body, .main .block-container { background: var(--bg) !important; }
    .login-wrap {
        max-width: 380px;
        margin: 80px auto 0;
        padding: 0 16px;
    }
    .login-card {
        background: var(--panel);
        border: 1px solid var(--border2);
        border-radius: 18px;
        padding: 36px 32px;
    }
    """
    )

    _html(
        """
    <div class="login-wrap">
        <div style="text-align:center;margin-bottom:28px">
            <div style="width:56px;height:56px;background:var(--accent);border-radius:16px;
                        display:flex;align-items:center;justify-content:center;
                        font-size:28px;margin:0 auto 16px">📱</div>
            <div style="font-family:var(--font-disp);font-size:26px;font-weight:800;
                        color:var(--text);letter-spacing:-0.5px">PhoneHub Admin</div>
            <div style="font-size:12px;color:var(--muted);margin-top:6px">
                Masuk untuk mengelola data penjualan
            </div>
        </div>
        <div class="login-card">
    """
    )

    col_l, col_c, col_r = st.columns([1, 4, 1])
    with col_c:
        username = st.text_input("Username", placeholder="Masukkan username")
        password = st.text_input(
            "Password", type="password", placeholder="Masukkan password"
        )
        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

        if st.button("🔐  Masuk ke Dashboard", use_container_width=True):
            user = login(username, password)
            if user:
                st.session_state["login"] = True
                st.session_state["menu"] = "Dashboard"
                st.session_state["toast"] = {
                    "msg": f"Selamat datang, {username}!",
                    "type": "success",
                }
                st.rerun()
            else:
                st.error("Username atau password salah.")

    _html(
        """
        <div style="height:1px;background:var(--border);margin:20px 0"></div>
        <div style="font-size:11px;color:var(--muted);text-align:center">
            Gunakan kredensial yang diberikan administrator
        </div>
        </div>
        <div style="text-align:center;font-size:11px;color:var(--muted);margin-top:20px">
            PhoneHub v1.0 &nbsp;·&nbsp; © 2026 All rights reserved
        </div>
    </div>
    """
    )


# ================================================================
#  SIDEBAR
# ================================================================
def render_sidebar():
    with st.sidebar:
        _html(
            """
        <div style="padding:24px 20px 18px;border-bottom:1px solid var(--border);margin-bottom:10px">
            <div style="display:flex;align-items:center;gap:12px">
                <div style="width:40px;height:40px;background:var(--accent);border-radius:12px;
                            display:flex;align-items:center;justify-content:center;font-size:20px">📱</div>
                <div>
                    <div style="font-family:var(--font-disp);font-size:16px;font-weight:800;
                                color:var(--text);letter-spacing:-0.3px">PhoneHub</div>
                    <div style="font-size:10px;color:var(--muted);margin-top:1px">Sales Management</div>
                </div>
            </div>
        </div>
        <div style="padding:0 12px 4px">
            <div style="font-size:10px;font-weight:600;letter-spacing:1.2px;
                        color:var(--muted);text-transform:uppercase;padding:0 4px;margin-bottom:6px">
                Menu
            </div>
        </div>
        """
        )

        def nav(label, key):
            if st.button(label, key=f"nav_{key}"):
                st.session_state["menu"] = key
                st.session_state["page"] = 1
                st.rerun()

        nav("▣  Dashboard", "Dashboard")
        nav("➕  Tambah Data", "Tambah")
        nav("📋  Laporan", "Laporan")

        # Spacer + logout di bawah
        _html("<div style='flex:1;min-height:40px'></div>")
        _html(
            """
        <div style="padding:0 12px 4px;margin-top:32px">
            <div style="height:1px;background:var(--border);margin-bottom:12px"></div>
        </div>
        """
        )

        # User info
        _html(
            """
        <div style="padding:0 16px 12px;display:flex;align-items:center;gap:10px">
            <div style="width:32px;height:32px;border-radius:50%;
                        background:linear-gradient(135deg,#3b82f6,#8b5cf6);
                        display:flex;align-items:center;justify-content:center;
                        font-size:12px;font-weight:600;color:white">AD</div>
            <div>
                <div style="font-size:12px;font-weight:500;color:var(--text)">Administrator</div>
                <div style="font-size:10px;color:var(--muted)">Super Admin</div>
            </div>
        </div>
        """
        )

        if st.button("🚪  Logout", key="nav_logout"):
            st.session_state["login"] = False
            st.session_state["menu"] = "Dashboard"
            st.rerun()


# ================================================================
#  STAT CARDS (Dashboard)
# ================================================================
def stat_cards(data: pd.DataFrame):
    total_transaksi = len(data)
    total_pendapatan = (data["harga"] * data["jumlah"]).sum() if not data.empty else 0
    total_unit = data["jumlah"].sum() if not data.empty else 0

    cards = [
        (
            "Total Barang (Unit)",
            f"{int(total_unit):,}",
            "📦",
            "#3b82f6",
            "rgba(59,130,246,.12)",
        ),
        (
            "Total Transaksi",
            f"{total_transaksi:,}",
            "🧾",
            "#f59e0b",
            "rgba(245,158,11,.12)",
        ),
        (
            "Total Pendapatan",
            fmt_rp(total_pendapatan),
            "💰",
            "#10b981",
            "rgba(16,185,129,.12)",
        ),
    ]

    cols = st.columns(3)
    for col, (label, value, icon, color, bg) in zip(cols, cards):
        with col:
            _html(
                f"""
            <div style="background:var(--card);border:1px solid var(--border);
                        border-radius:12px;padding:20px 18px">
                <div style="display:flex;justify-content:space-between;align-items:flex-start">
                    <div style="font-size:11px;color:var(--muted);font-weight:500;
                                letter-spacing:.3px;margin-bottom:12px">{label}</div>
                    <div style="width:32px;height:32px;border-radius:9px;background:{bg};
                                display:flex;align-items:center;justify-content:center;font-size:16px">{icon}</div>
                </div>
                <div style="font-family:var(--font-disp);font-size:24px;font-weight:800;
                            color:var(--text);line-height:1">{value}</div>
            </div>
            """
            )


# ================================================================
#  KONFIRMASI HAPUS (inline dialog via session state)
# ================================================================
def render_confirm_delete():
    cid = st.session_state.get("confirm_delete_id")
    if cid is None:
        return

    _html(
        f"""
    <div style="background:var(--card);border:2px solid var(--danger);
                border-radius:14px;padding:20px 22px;margin-bottom:12px;
                display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px">
        <div>
            <div style="font-size:14px;font-weight:600;color:var(--text)">⚠️ Konfirmasi Hapus</div>
            <div style="font-size:12px;color:var(--muted2);margin-top:4px">
                Yakin ingin menghapus data ID <strong style="color:var(--text)">#{cid}</strong>? 
                Tindakan ini tidak bisa dibatalkan.
            </div>
        </div>
    </div>
    """
    )

    col_ya, col_batal, _ = st.columns([1, 1, 5])
    with col_ya:
        if st.button("🗑️ Ya, Hapus", key="confirm_yes"):
            delete_data(cid)
            st.session_state["confirm_delete_id"] = None
            st.session_state["toast"] = {
                "msg": "Data berhasil dihapus.",
                "type": "success",
            }
            st.rerun()
    with col_batal:
        if st.button("✖ Batal", key="confirm_no"):
            st.session_state["confirm_delete_id"] = None
            st.rerun()


# ================================================================
#  TABEL
# ================================================================
def render_table(data_page: pd.DataFrame, start_idx: int):

    if data_page.empty:
        st.info("Tidak ada data")
        return

    hcols = st.columns([0.5, 1.2, 1.5, 1.5, 0.8, 1.8, 1.2, 0.6])

    headers = [
        "No",
        "Merk",
        "Type/Nama",
        "Harga",
        "Jumlah Terjual",
        "Total",
        "Tanggal",
        "Edit",
    ]

    for hc, h in zip(hcols, headers):
        hc.markdown(f"**{h}**")

    for i, (_, row) in enumerate(data_page.iterrows()):
        total = int(row["total"])
        no = start_idx + i + 1

        cols = st.columns([0.5, 1.2, 1.5, 1.5, 0.8, 1.8, 1.2, 0.6])

        cols[0].write(no)
        cols[1].write(row["merk"])
        cols[2].write(row["nama_produk"])
        cols[3].write(fmt_rp(row["harga"]))
        cols[4].write(row["jumlah"])
        cols[5].write(fmt_rp(total))
        cols[6].write(row["tanggal"])

        if cols[7].button("✏️", key=f"edit_{row['id']}"):
            st.session_state["edit_id"] = row["id"]
            st.session_state["menu"] = "Edit"
            st.rerun()


# ================================================================
#  DASHBOARD
# ================================================================
def render_dashboard():
    show_toast()

    _html(
        """
    <div style="padding:22px 28px 16px;border-bottom:1px solid var(--border);background:var(--bg)">
        <div style="font-family:var(--font-disp);font-size:22px;font-weight:800;
                    color:var(--text);letter-spacing:-0.4px">Dashboard Penjualan</div>
        <div style="font-size:12px;color:var(--muted);margin-top:3px">
            Pantau seluruh transaksi penjualan HP Anda
        </div>
    </div>
    <div style="padding:20px 28px;display:flex;flex-direction:column;gap:16px">
    """
    )

    data = get_data()

    # ===============================
    # 🔥 GROUPING PRODUK + TANGGAL
    # ===============================
    if not data.empty:
        data["tanggal"] = pd.to_datetime(data["tanggal"]).dt.date

        data = data.groupby(["nama_produk", "merk", "tanggal"], as_index=False).agg(
            {
                "harga": "first",
                "jumlah": "sum",
                "id": "first",
            }
        )

        data["total"] = data["harga"] * data["jumlah"]

        data = data.sort_values(by="tanggal", ascending=False)

    # ===============================
    # 🔍 SEARCH PRODUK
    # ===============================
    search = st.text_input("🔍 Cari Produk", placeholder="Ketik nama produk...")

    if search:
        data = data[data["nama_produk"].str.contains(search, case=False, na=False)]

    # ===============================
    # PAGINATION
    # ===============================
    per_page = 10
    total_data = len(data)
    total_page = max(1, (total_data + per_page - 1) // per_page)

    page = st.session_state["page"]

    # 🔥 FIX jika page melebihi total_page
    if page > total_page:
        page = total_page
        st.session_state["page"] = page

    start = (page - 1) * per_page
    end = start + per_page

    data_page = data.iloc[start:end]

    # ===============================
    # TABLE
    # ===============================
    render_table(data_page, start)

    # ===============================
    # PAGINATION UI
    # ===============================
    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

    pag_cols = st.columns([3, *([0.4] * min(total_page, 10))])

    with pag_cols[0]:
        _html(
            f"<div style='font-size:11px;color:var(--muted);padding-top:10px'>"
            f"Menampilkan {start+1}–{min(end,total_data)} dari {total_data} data</div>"
        )

    for i in range(min(total_page, 10)):
        with pag_cols[i + 1]:
            if st.button(str(i + 1), key=f"pag_{i}"):
                st.session_state["page"] = i + 1
                st.rerun()

    # ===============================
    # STATISTIK
    # ===============================
    _html(
        """
    <div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:18px 20px;margin-top:10px">
        <div style="font-size:14px;font-weight:600;color:var(--text);margin-bottom:14px">📊 Statistik</div>
    """
    )
    stat_cards(data)
    _html("</div>")

    # ===============================
    # GRAFIK
    # ===============================
    _html(
        """
    <div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:18px 20px">
        <div style="font-size:14px;font-weight:600;color:var(--text);margin-bottom:14px">
            📈 Grafik Penjualan per Bulan
        </div>
    """
    )

    if not data.empty:
        data2 = data.copy()
        data2["bulan"] = pd.to_datetime(data2["tanggal"]).astype(str)
        grafik = data2.groupby("bulan")["jumlah"].sum()
        st.line_chart(grafik, use_container_width=True, height=220)
    else:
        _html("<div style='text-align:center'>Belum ada data</div>")

    _html("</div></div>")


# ================================================================
#  TAMBAH DATA
# ================================================================
def render_tambah():
    show_toast()

    _html(
        """
    <div style="padding:22px 28px 0;border-bottom:1px solid var(--border);background:var(--bg)">
        <div style="font-family:var(--font-disp);font-size:22px;font-weight:800;
                    color:var(--text);letter-spacing:-0.4px">Tambah Data</div>
        <div style="font-size:12px;color:var(--muted);margin-top:3px;margin-bottom:16px">
            Input manual atau import dari file Excel
        </div>
    </div>
    <div style="padding:24px 28px">
    """
    )

    tab1, tab2 = st.tabs(["  ✍️  Input Manual  ", "  📂  Upload Excel  "])

    with tab1:
        _html(
            """
        <div style="background:var(--card);border:1px solid var(--border);
                    border-radius:12px;padding:24px 22px;margin-top:12px;max-width:640px">
        """
        )
        col1, col2 = st.columns(2)
        with col1:
            merk = st.text_input("Merk / Brand", placeholder="e.g. Samsung")
            harga = st.number_input("Harga (Rp)", value=0, step=100000, min_value=0)
            tanggal = st.date_input("Tanggal Penjualan", value=date.today())
        with col2:
            tipe = st.text_input("Type / Nama Produk", placeholder="e.g. Galaxy A55")
            jumlah = st.number_input("Jumlah Unit", value=1, step=1, min_value=1)

        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        col_save, col_batal = st.columns([1, 1])
        with col_save:
            if st.button("💾  Simpan Data", use_container_width=True, key="btn_simpan"):
                if tipe.strip() and merk.strip():
                    tambah_data(tipe, merk, int(harga), int(jumlah), tanggal)
                    st.session_state["toast"] = {
                        "msg": f"Data '{tipe}' berhasil ditambahkan!",
                        "type": "success",
                    }
                    st.rerun()
                else:
                    st.error("Merk dan Type/Nama Produk tidak boleh kosong.")
        with col_batal:
            if st.button("✖  Batal", use_container_width=True, key="btn_batal_tambah"):
                st.session_state["menu"] = "Dashboard"
                st.rerun()
        _html("</div>")

    with tab2:
        _html(
            """
        <div style="background:var(--card);border:1px solid var(--border);
                    border-radius:12px;padding:24px 22px;margin-top:12px">
        <div style="background:rgba(59,130,246,.08);border:1px solid rgba(59,130,246,.2);
                    border-radius:9px;padding:12px 16px;margin-bottom:16px;font-size:12px;color:#93c5fd">
            📋 <strong>Format CSV:</strong>
            type/nama produk ; merk ; harga ; tanggal (format tanggal: dd/mm/yyyy)
        </div>
        """
        )

        file = st.file_uploader("Pilih file CSV (.csv)", type=["csv"])

        if file:
            # 🔥 FIX separator
            df = pd.read_csv(file, sep=";")

            # 🔥 bersihin kolom
            df.columns = df.columns.str.strip().str.lower()

            st.write("Kolom terbaca:", df.columns.tolist())

            try:
                st.markdown("**Preview data:**")
                st.dataframe(df, use_container_width=True)

                if st.button("📥 Import Semua Data", use_container_width=True):

                    for _, row in df.iterrows():
                        # 🔥 convert tanggal format 01/01/2024
                        tanggal = pd.to_datetime(row["tanggal"], dayfirst=True)

                        tambah_data(
                            row["type/nama produk"],
                            row["merk"],
                            int(row["harga"]),
                            1,  # default jumlah
                            tanggal,
                        )

                    st.session_state["toast"] = {
                        "msg": f"{len(df)} data berhasil diimport!",
                        "type": "success",
                    }
                    st.rerun()

            except Exception as e:
                st.error(f"❌ Terjadi error: {e}")

        _html("</div>")


# ================================================================
#  LAPORAN
# ================================================================
def render_laporan():
    show_toast()

    _html(
        """
    <div style="padding:22px 28px 0;border-bottom:1px solid var(--border);background:var(--bg)">
        <div style="font-size:22px;font-weight:800;color:var(--text)">Laporan Penjualan</div>
        <div style="font-size:12px;color:var(--muted);margin-top:3px;margin-bottom:16px">
            Export laporan penjualan per bulan
        </div>
    </div>
    <div style="padding:24px 28px">
    <div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:24px 22px;max-width:640px">
    """
    )

    today = date.today()

    col1, col2 = st.columns(2)
    with col1:
        bulan = st.selectbox(
            "Bulan",
            list(range(1, 13)),
            format_func=lambda m: [
                "Januari",
                "Februari",
                "Maret",
                "April",
                "Mei",
                "Juni",
                "Juli",
                "Agustus",
                "September",
                "Oktober",
                "November",
                "Desember",
            ][m - 1],
            index=today.month - 1,
        )
    with col2:
        tahun = st.number_input(
            "Tahun", value=today.year, min_value=2000, max_value=2100
        )

    if st.button("🔍 Tampilkan Data", use_container_width=True):
        st.session_state["laporan_bulan"] = bulan
        st.session_state["laporan_tahun"] = int(tahun)
        st.rerun()

    lb = st.session_state.get("laporan_bulan")
    lt = st.session_state.get("laporan_tahun")

    # ✅ FIX WAJIB (biar tidak error)
    df_lap = pd.DataFrame()

    if lb and lt:
        df_lap = get_data_by_month(lt, lb)

        nama_bulan = [
            "Januari",
            "Februari",
            "Maret",
            "April",
            "Mei",
            "Juni",
            "Juli",
            "Agustus",
            "September",
            "Oktober",
            "November",
            "Desember",
        ][lb - 1]

        if df_lap.empty:
            st.warning(f"Tidak ada data untuk {nama_bulan} {lt}")
        else:
            # ===============================
            # 🔥 GROUPING PRODUK + TANGGAL
            # ===============================
            df_lap["tanggal"] = pd.to_datetime(df_lap["tanggal"]).dt.date

            df_lap = df_lap.groupby(
                ["nama_produk", "merk", "tanggal"], as_index=False
            ).agg(
                {
                    "harga": "first",
                    "jumlah": "sum",
                }
            )

            df_lap["total"] = df_lap["harga"] * df_lap["jumlah"]
            df_lap = df_lap.sort_values(by="tanggal", ascending=False)

            # ===============================
            # 📊 STATISTIK
            # ===============================
            total_pendapatan = df_lap["total"].sum()
            total_unit = df_lap["jumlah"].sum()

            _html(
                f"""
            <div style="margin:16px 0">
                <b>Laporan {nama_bulan} {lt}</b><br>
                📦 {int(total_unit)} unit | 💰 {fmt_rp(total_pendapatan)}
            </div>
            """
            )

            # ===============================
            # 📋 TABEL
            # ===============================
            df_view = df_lap.rename(
                columns={
                    "nama_produk": "Type/Nama",
                    "merk": "Merk",
                    "harga": "Harga",
                    "jumlah": "Jumlah Terjual",
                    "total": "Total",
                    "tanggal": "Tanggal",
                }
            )

            st.dataframe(df_view, use_container_width=True)

            # ===============================
            # 📥 EXPORT
            # ===============================
            col1, col2 = st.columns(2)

            with col1:
                buf = io.BytesIO()
                with pd.ExcelWriter(buf, engine="openpyxl") as writer:
                    df_view.to_excel(writer, index=False)
                buf.seek(0)

                st.download_button(
                    "📥 Export Excel",
                    data=buf,
                    file_name=f"laporan_{nama_bulan}_{lt}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )

            with col2:
                buffer = io.BytesIO()

                doc = SimpleDocTemplate(buffer, pagesize=A4)
                elements = []

                styles = getSampleStyleSheet()

                # Judul
                elements.append(
                    Paragraph(f"Laporan Penjualan - {nama_bulan} {lt}", styles["Title"])
                )
                elements.append(Spacer(1, 12))

                elements.append(
                    Paragraph(f"Total Unit: {int(total_unit)}", styles["Normal"])
                )
                elements.append(
                    Paragraph(
                        f"Total Pendapatan: {fmt_rp(total_pendapatan)}",
                        styles["Normal"],
                    )
                )
                elements.append(Spacer(1, 12))

                # Table data
                data_table = [df_view.columns.tolist()] + df_view.values.tolist()

                table = Table(data_table)

                table.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                        ]
                    )
                )

                elements.append(table)

                doc.build(elements)

                buffer.seek(0)

                st.download_button(
                    label="📄 Export PDF",
                    data=buffer,
                    file_name=f"laporan_{nama_bulan}_{lt}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )

    _html("</div></div>")


# ================================================================
#  EDIT DATA
# ================================================================
def render_edit():
    show_toast()

    _html(
        """
    <div style="padding:22px 28px 0;border-bottom:1px solid var(--border);background:var(--bg)">
        <div style="font-family:var(--font-disp);font-size:22px;font-weight:800;
                    color:var(--text);letter-spacing:-0.4px">Edit Data</div>
        <div style="font-size:12px;color:var(--muted);margin-top:3px;margin-bottom:16px">
            Ubah informasi data penjualan yang dipilih
        </div>
    </div>
    <div style="padding:24px 28px">
    <div style="background:var(--card);border:1px solid var(--border);
                border-radius:12px;padding:24px 22px;max-width:640px">
    """
    )

    data = get_data()
    row = data[data["id"] == st.session_state["edit_id"]]

    if row.empty:
        st.error("Data tidak ditemukan.")
        _html("</div></div>")
        return

    r = row.iloc[0]
    col1, col2 = st.columns(2)
    with col1:
        merk = st.text_input("Merk / Brand", value=r["merk"])
        harga = st.number_input(
            "Harga (Rp)", value=int(r["harga"]), step=100000, min_value=0
        )
        tanggal = st.date_input("Tanggal")
    with col2:
        tipe = st.text_input("Type / Nama Produk", value=r["nama_produk"])
        jumlah = st.number_input(
            "Jumlah Unit", value=int(r["jumlah"]), step=1, min_value=1
        )

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    col_save, col_batal = st.columns([1, 1])
    with col_save:
        if st.button("✅  Update Data", use_container_width=True):
            update_data(st.session_state["edit_id"], tipe, merk, harga, jumlah, tanggal)
            st.session_state["toast"] = {
                "msg": f"Data '{tipe}' berhasil diupdate!",
                "type": "success",
            }
            st.session_state["menu"] = "Dashboard"
            st.rerun()
    with col_batal:
        if st.button("✖  Batal", use_container_width=True, key="btn_batal_edit"):
            st.session_state["menu"] = "Dashboard"
            st.rerun()

    _html("</div></div>")


# ================================================================
#  ROUTER
# ================================================================
if not st.session_state["login"]:
    render_login()
else:
    render_sidebar()
    show_toast()
    menu = st.session_state["menu"]
    if menu == "Dashboard":
        render_dashboard()
    elif menu == "Tambah":
        render_tambah()
    elif menu == "Laporan":
        render_laporan()
    elif menu == "Edit":
        render_edit()
