import tkinter as tk
from tkinter import messagebox, ttk


class FormXemDiem:
    def __init__(self, window, conn, user_info):
        self.window = window
        self.conn = conn
        self.user_info = user_info
        self.masv = str(self.user_info.get("username", "")).strip()
        self.hoten = str(self.user_info.get("hoten", "")).strip()
        self.all_rows = []  # Lưu toàn bộ dữ liệu để lọc nhanh trên giao diện

        self.window.title("XEM BẢNG ĐIỂM CÁ NHÂN")
        self.window.geometry("950x580")
        self.window.resizable(False, False)

        self.setup_ui()
        self.load_bang_diem()

    def setup_ui(self):
        tk.Label(
            self.window,
            text="BẢNG ĐIỂM CÁ NHÂN SINH VIÊN",
            font=("Arial", 14, "bold"),
            fg="navy",
        ).pack(pady=10)

        # ---------------- 1. THÔNG TIN SINH VIÊN & BỘ LỌC ----------------
        f_top = tk.LabelFrame(
            self.window,
            text=" Thông tin sinh viên & Lọc học kỳ ",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=8,
        )
        f_top.pack(fill="x", padx=15, pady=5)

        tk.Label(f_top, text="Mã SV:", font=("Arial", 9, "bold")).grid(row=0, column=0, padx=5, pady=4, sticky="e")
        tk.Label(f_top, text=self.masv, fg="blue", font=("Arial", 10, "bold")).grid(row=0, column=1, padx=5, pady=4, sticky="w")

        tk.Label(f_top, text="Họ Tên:", font=("Arial", 9, "bold")).grid(row=0, column=2, padx=(15, 5), pady=4, sticky="e")
        tk.Label(f_top, text=self.hoten, fg="blue", font=("Arial", 10, "bold")).grid(row=0, column=3, padx=5, pady=4, sticky="w")

        tk.Label(f_top, text="Niên Khóa:").grid(row=0, column=4, padx=(20, 5), pady=4, sticky="e")
        self.cb_nienkhoa = ttk.Combobox(f_top, state="readonly", width=13)
        self.cb_nienkhoa.grid(row=0, column=5, padx=5, pady=4, sticky="w")
        self.cb_nienkhoa.bind("<<ComboboxSelected>>", lambda e: self.loc_bang_diem())

        tk.Label(f_top, text="Học Kỳ:").grid(row=0, column=6, padx=5, pady=4, sticky="e")
        self.cb_hocky = ttk.Combobox(f_top, values=["Tất cả", "1", "2", "3", "4"], state="readonly", width=8)
        self.cb_hocky.set("Tất cả")
        self.cb_hocky.grid(row=0, column=7, padx=5, pady=4, sticky="w")
        self.cb_hocky.bind("<<ComboboxSelected>>", lambda e: self.loc_bang_diem())

        tk.Button(
            f_top,
            text="🔄 Làm mới",
            width=11,
            command=self.load_bang_diem,
        ).grid(row=0, column=8, padx=(12, 5), pady=4)

        # ---------------- 2. BẢNG ĐIỂM CHI TIẾT ----------------
        f_table = tk.Frame(self.window)
        f_table.pack(fill="both", expand=True, padx=15, pady=6)

        cols = ("STT", "NIENKHOA", "HOCKY", "MAMH", "TENMH", "NHOM", "DIEM_CC", "DIEM_GK", "DIEM_CK", "DIEM_HETMON")
        self.tree = ttk.Treeview(f_table, columns=cols, show="headings", height=14)

        self.tree.heading("STT", text="STT")
        self.tree.heading("NIENKHOA", text="Niên Khóa")
        self.tree.heading("HOCKY", text="HK")
        self.tree.heading("MAMH", text="Mã MH")
        self.tree.heading("TENMH", text="Tên Môn Học")
        self.tree.heading("NHOM", text="Nhóm")
        self.tree.heading("DIEM_CC", text="Điểm CC")
        self.tree.heading("DIEM_GK", text="Điểm GK")
        self.tree.heading("DIEM_CK", text="Điểm CK")
        self.tree.heading("DIEM_HETMON", text="Điểm Hết Môn")

        self.tree.column("STT", width=45, anchor="center")
        self.tree.column("NIENKHOA", width=95, anchor="center")
        self.tree.column("HOCKY", width=45, anchor="center")
        self.tree.column("MAMH", width=80, anchor="center")
        self.tree.column("TENMH", width=230, anchor="w")
        self.tree.column("NHOM", width=55, anchor="center")
        self.tree.column("DIEM_CC", width=80, anchor="center")
        self.tree.column("DIEM_GK", width=80, anchor="center")
        self.tree.column("DIEM_CK", width=80, anchor="center")
        self.tree.column("DIEM_HETMON", width=110, anchor="center")

        scroll_y = ttk.Scrollbar(f_table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)
        self.tree.pack(side=tk.LEFT, fill="both", expand=True)
        scroll_y.pack(side=tk.RIGHT, fill="y")

        # ---------------- 3. THỐNG KÊ & NÚT THOÁT ----------------
        f_bottom = tk.Frame(self.window)
        f_bottom.pack(fill="x", padx=15, pady=10)

        self.lbl_tongket = tk.Label(
            f_bottom,
            text="Tổng số môn đã đăng ký: 0 | Điểm trung bình các môn đã có điểm: --",
            font=("Arial", 10, "bold"),
            fg="darkgreen",
        )
        self.lbl_tongket.pack(side=tk.LEFT)

        tk.Button(
            f_bottom,
            text="Thoát",
            width=12,
            command=self.window.destroy,
        ).pack(side=tk.RIGHT)

    def load_bang_diem(self):
        if not self.masv:
            messagebox.showwarning("Thiếu thông tin", "Không xác định được Mã sinh viên đang đăng nhập!")
            return

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_XEM_DIEM_SV ?", (self.masv,))
            rows = cur.fetchall()

            self.all_rows = []
            ds_nienkhoa = set()
            for r in rows:
                # Thứ tự cột theo SP_XEM_DIEM_SV:
                # 0 NIENKHOA, 1 HOCKY, 2 MAMH, 3 TENMH, 4 NHOM,
                # 5 DIEM_CC, 6 DIEM_GK, 7 DIEM_CK, 8 DIEM_HETMON
                nk = str(r[0]).strip() if r[0] is not None else ""
                hk = str(r[1]).strip() if r[1] is not None else ""
                mamh = str(r[2]).strip() if r[2] is not None else ""
                tenmh = str(r[3]).strip() if r[3] is not None else ""
                nhom = str(r[4]).strip() if r[4] is not None else ""
                dcc = "" if r[5] is None else str(int(r[5]))
                dgk = "" if r[6] is None else f"{float(r[6]):g}"
                dck = "" if r[7] is None else f"{float(r[7]):g}"
                dhm_val = None if r[8] is None else float(r[8])
                dhm = "" if dhm_val is None else f"{dhm_val:.2f}"

                self.all_rows.append((nk, hk, mamh, tenmh, nhom, dcc, dgk, dck, dhm, dhm_val))
                if nk:
                    ds_nienkhoa.add(nk)

            nk_options = ["Tất cả"] + sorted(ds_nienkhoa, reverse=True)
            self.cb_nienkhoa["values"] = nk_options
            if self.cb_nienkhoa.get() not in nk_options:
                self.cb_nienkhoa.set("Tất cả")

            self.loc_bang_diem()
        except Exception as e:
            messagebox.showerror("Lỗi tải bảng điểm", str(e))
        finally:
            if cur is not None:
                cur.close()

    def loc_bang_diem(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        nk_chon = self.cb_nienkhoa.get().strip()
        hk_chon = self.cb_hocky.get().strip()

        stt = 0
        ds_diem = []
        for row in self.all_rows:
            nk, hk, mamh, tenmh, nhom, dcc, dgk, dck, dhm, dhm_val = row
            if nk_chon and nk_chon != "Tất cả" and nk != nk_chon:
                continue
            if hk_chon and hk_chon != "Tất cả" and hk != hk_chon:
                continue

            stt += 1
            self.tree.insert("", "end", values=(stt, nk, hk, mamh, tenmh, nhom, dcc, dgk, dck, dhm))
            if dhm_val is not None:
                ds_diem.append(dhm_val)

        if ds_diem:
            dtb = sum(ds_diem) / len(ds_diem)
            self.lbl_tongket.config(
                text=f"Tổng số lớp hiển thị: {stt} | Đã có điểm: {len(ds_diem)} | Điểm TB: {dtb:.2f}"
            )
        else:
            self.lbl_tongket.config(
                text=f"Tổng số lớp hiển thị: {stt} | Đã có điểm: 0 | Điểm TB: --"
            )