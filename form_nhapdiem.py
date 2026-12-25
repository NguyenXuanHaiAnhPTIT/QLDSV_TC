import tkinter as tk
from tkinter import messagebox, ttk


class FormNhapDiem:
    def __init__(self, window, conn, user_info):
        self.window = window
        self.conn = conn
        self.user_info = user_info

        self.current_maltc = None
        self.ds_monhoc = []  # [(mamh, tenmh), ...]
        self.selected_iid = None

        self.window.title("NHẬP ĐIỂM MÔN HỌC")
        self.window.geometry("950x640")
        self.window.resizable(False, False)

        self.setup_ui()
        self.load_monhoc()

    def setup_ui(self):
        tk.Label(
            self.window,
            text="NHẬP ĐIỂM LỚP TÍN CHỈ",
            font=("Arial", 14, "bold"),
            fg="navy",
        ).pack(pady=10)

        # ---------------- 1. BỘ LỌC LỚP TÍN CHỈ ----------------
        f_loc = tk.LabelFrame(
            self.window,
            text=" Thông tin lớp tín chỉ ",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=8,
        )
        f_loc.pack(fill="x", padx=15, pady=5)

        tk.Label(f_loc, text="Niên Khóa:").grid(row=0, column=0, padx=5, pady=4, sticky="e")
        self.txt_nienkhoa = tk.Entry(f_loc, width=13)
        self.txt_nienkhoa.insert(0, "2021-2022")
        self.txt_nienkhoa.grid(row=0, column=1, padx=5, pady=4, sticky="w")

        tk.Label(f_loc, text="Học Kỳ:").grid(row=0, column=2, padx=5, pady=4, sticky="e")
        self.cb_hocky = ttk.Combobox(f_loc, values=["1", "2", "3", "4"], state="readonly", width=5)
        self.cb_hocky.set("1")
        self.cb_hocky.grid(row=0, column=3, padx=5, pady=4, sticky="w")

        tk.Label(f_loc, text="Môn Học:").grid(row=0, column=4, padx=5, pady=4, sticky="e")
        self.cb_monhoc = ttk.Combobox(f_loc, state="readonly", width=34)
        self.cb_monhoc.grid(row=0, column=5, padx=5, pady=4, sticky="w")

        tk.Label(f_loc, text="Nhóm:").grid(row=0, column=6, padx=5, pady=4, sticky="e")
        self.txt_nhom = tk.Entry(f_loc, width=6)
        self.txt_nhom.insert(0, "1")
        self.txt_nhom.grid(row=0, column=7, padx=5, pady=4, sticky="w")

        self.btn_batdau = tk.Button(
            f_loc,
            text="▶ Bắt đầu",
            bg="#2196F3",
            fg="white",
            font=("Arial", 9, "bold"),
            width=12,
            command=self.bat_dau_load_sv,
        )
        self.btn_batdau.grid(row=0, column=8, padx=(12, 5), pady=4)

        # ---------------- 2. BẢNG DANH SÁCH SINH VIÊN & ĐIỂM ----------------
        f_table = tk.Frame(self.window)
        f_table.pack(fill="both", expand=True, padx=15, pady=6)

        cols = ("MASV", "HOTEN", "DIEM_CC", "DIEM_GK", "DIEM_CK", "DIEM_HETMON")
        self.tree = ttk.Treeview(f_table, columns=cols, show="headings", height=12)

        self.tree.heading("MASV", text="Mã SV")
        self.tree.heading("HOTEN", text="Họ Tên Sinh Viên")
        self.tree.heading("DIEM_CC", text="Điểm Chuyên Cần")
        self.tree.heading("DIEM_GK", text="Điểm Giữa Kỳ")
        self.tree.heading("DIEM_CK", text="Điểm Cuối Kỳ")
        self.tree.heading("DIEM_HETMON", text="Điểm Hết Môn")

        self.tree.column("MASV", width=130, anchor="center")
        self.tree.column("HOTEN", width=260, anchor="w")
        self.tree.column("DIEM_CC", width=125, anchor="center")
        self.tree.column("DIEM_GK", width=125, anchor="center")
        self.tree.column("DIEM_CK", width=125, anchor="center")
        self.tree.column("DIEM_HETMON", width=130, anchor="center")

        scroll_y = ttk.Scrollbar(f_table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)
        self.tree.pack(side=tk.LEFT, fill="both", expand=True)
        scroll_y.pack(side=tk.RIGHT, fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_select_sv)

        # ---------------- 3. KHUNG NHẬP ĐIỂM SINH VIÊN ĐANG CHỌN ----------------
        f_nhap = tk.LabelFrame(
            self.window,
            text=" Nhập điểm sinh viên đang chọn (nhấn Enter ở Điểm CK để cập nhật & qua SV kế tiếp) ",
            font=("Arial", 9, "bold"),
            padx=12,
            pady=10,
        )
        f_nhap.pack(fill="x", padx=15, pady=5)

        tk.Label(f_nhap, text="Mã SV:").grid(row=0, column=0, padx=5, pady=4, sticky="e")
        self.txt_masv = tk.Entry(f_nhap, width=15, state="readonly")
        self.txt_masv.grid(row=0, column=1, padx=5, pady=4, sticky="w")

        tk.Label(f_nhap, text="Họ Tên SV:").grid(row=0, column=2, padx=5, pady=4, sticky="e")
        self.txt_hoten = tk.Entry(f_nhap, width=30, state="readonly")
        self.txt_hoten.grid(row=0, column=3, columnspan=3, padx=5, pady=4, sticky="w")

        self.var_cc = tk.StringVar(master=self.window)
        self.var_gk = tk.StringVar(master=self.window)
        self.var_ck = tk.StringVar(master=self.window)

        tk.Label(f_nhap, text="Điểm CC (0-10, nguyên):").grid(row=1, column=0, padx=5, pady=4, sticky="e")
        self.txt_cc = tk.Entry(f_nhap, width=12, textvariable=self.var_cc)
        self.txt_cc.grid(row=1, column=1, padx=5, pady=4, sticky="w")
        self.txt_cc.bind("<KeyRelease>", lambda e: self.tinh_diem_het_mon_realtime())

        tk.Label(f_nhap, text="Điểm GK (0-10):").grid(row=1, column=2, padx=5, pady=4, sticky="e")
        self.txt_gk = tk.Entry(f_nhap, width=12, textvariable=self.var_gk)
        self.txt_gk.grid(row=1, column=3, padx=5, pady=4, sticky="w")
        self.txt_gk.bind("<KeyRelease>", lambda e: self.tinh_diem_het_mon_realtime())

        tk.Label(f_nhap, text="Điểm CK (0-10):").grid(row=1, column=4, padx=5, pady=4, sticky="e")
        self.txt_ck = tk.Entry(f_nhap, width=12, textvariable=self.var_ck)
        self.txt_ck.grid(row=1, column=5, padx=5, pady=4, sticky="w")
        self.txt_ck.bind("<KeyRelease>", lambda e: self.tinh_diem_het_mon_realtime())
        self.txt_ck.bind("<Return>", lambda e: self.cap_nhat_dong_dang_chon(chuyen_tiep=True))

        tk.Label(f_nhap, text="Điểm Hết Môn:").grid(row=1, column=6, padx=5, pady=4, sticky="e")
        self.txt_hetmon = tk.Entry(f_nhap, width=12, state="readonly")
        self.txt_hetmon.grid(row=1, column=7, padx=5, pady=4, sticky="w")

        tk.Button(
            f_nhap,
            text="✔ Cập nhật bảng",
            width=15,
            command=lambda: self.cap_nhat_dong_dang_chon(chuyen_tiep=False),
        ).grid(row=0, column=7, padx=5, pady=4)

        self.lbl_loi = tk.Label(f_nhap, text="", fg="red", font=("Arial", 9, "italic"))
        self.lbl_loi.grid(row=2, column=0, columnspan=8, sticky="w", padx=5, pady=(2, 0))

        # ---------------- 4. NÚT GHI ĐIỂM & THOÁT ----------------
        f_btn = tk.Frame(self.window)
        f_btn.pack(pady=10)

        self.btn_ghi = tk.Button(
            f_btn,
            text="💾 Ghi điểm",
            width=16,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.ghi_diem_csdl,
        )
        self.btn_ghi.pack(side=tk.LEFT, padx=10)

        tk.Button(
            f_btn,
            text="Thoát",
            width=12,
            command=self.window.destroy,
        ).pack(side=tk.LEFT, padx=10)

    def _set_readonly(self, entry, value):
        entry.config(state="normal")
        entry.delete(0, tk.END)
        entry.insert(0, value)
        entry.config(state="readonly")

    def load_monhoc(self):
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_DS_MONHOC")
            rows = cur.fetchall()
            cur.close()

            self.ds_monhoc = []
            display_list = []
            for r in rows:
                mamh = str(r[0]).strip() if r[0] is not None else ""
                tenmh = str(r[1]).strip() if r[1] is not None else ""
                self.ds_monhoc.append((mamh, tenmh))
                display_list.append(f"{mamh} - {tenmh}")

            self.cb_monhoc["values"] = display_list
            if display_list:
                self.cb_monhoc.current(0)
        except Exception as e:
            messagebox.showerror("Lỗi CSDL", f"Không tải được danh sách môn học:\n{e}")

    def _get_selected_mamh(self):
        idx = self.cb_monhoc.current()
        if idx < 0 or idx >= len(self.ds_monhoc):
            return ""
        return self.ds_monhoc[idx][0]

    def bat_dau_load_sv(self):
        nienkhoa = self.txt_nienkhoa.get().strip()
        hocky_str = self.cb_hocky.get().strip()
        mamh = self._get_selected_mamh()
        nhom_str = self.txt_nhom.get().strip()

        if not nienkhoa or not hocky_str or not mamh or not nhom_str:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đủ Niên khóa, Học kỳ, Môn học và Nhóm!")
            return

        try:
            hocky = int(hocky_str)
            nhom = int(nhom_str)
        except ValueError:
            messagebox.showwarning("Dữ liệu sai", "Học kỳ và Nhóm phải là số nguyên!")
            return

        for item in self.tree.get_children():
            self.tree.delete(item)
        self.current_maltc = None
        self.selected_iid = None
        self._clear_nhap_diem()

        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_DS_SV_NHAPDIEM ?, ?, ?, ?", (nienkhoa, hocky, mamh, nhom))
            rows = cur.fetchall()
            cur.close()

            if not rows:
                messagebox.showinfo("Thông báo", "Lớp tín chỉ này chưa có sinh viên đăng ký!")
                return

            self.current_maltc = int(rows[0][0])
            for r in rows:
                masv = str(r[1]).strip() if r[1] is not None else ""
                hoten = str(r[2]).strip() if r[2] is not None else ""
                dcc = "" if r[3] is None else str(int(r[3]))
                dgk = "" if r[4] is None else f"{float(r[4]):g}"
                dck = "" if r[5] is None else f"{float(r[5]):g}"
                dhm = "" if r[6] is None else f"{float(r[6]):.2f}"
                self.tree.insert("", "end", values=(masv, hoten, dcc, dgk, dck, dhm))

            children = self.tree.get_children()
            if children:
                self.tree.selection_set(children[0])
                self.tree.focus(children[0])
        except Exception as e:
            messagebox.showerror("Lỗi tải danh sách", str(e))

    def _clear_nhap_diem(self):
        self._set_readonly(self.txt_masv, "")
        self._set_readonly(self.txt_hoten, "")
        self.var_cc.set("")
        self.var_gk.set("")
        self.var_ck.set("")
        self._set_readonly(self.txt_hetmon, "")
        self.lbl_loi.config(text="")

    def on_select_sv(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        self.selected_iid = selected[0]
        vals = self.tree.item(self.selected_iid)["values"]
        if not vals or len(vals) < 6:
            return

        self._set_readonly(self.txt_masv, str(vals[0]))
        self._set_readonly(self.txt_hoten, str(vals[1]))
        self.var_cc.set("" if str(vals[2]) in ("", "None") else str(vals[2]))
        self.var_gk.set("" if str(vals[3]) in ("", "None") else str(vals[3]))
        self.var_ck.set("" if str(vals[4]) in ("", "None") else str(vals[4]))
        self.tinh_diem_het_mon_realtime()

    @staticmethod
    def _lam_tron_05(val):
        return round(val * 2.0) / 2.0

    def _parse_and_validate(self):
        cc_s = self.txt_cc.get().strip()
        gk_s = self.txt_gk.get().strip()
        ck_s = self.txt_ck.get().strip()

        dcc = None
        if cc_s != "":
            try:
                dcc = int(cc_s)
            except ValueError:
                raise ValueError("Điểm chuyên cần phải là số nguyên (0 - 10)!")
            if dcc < 0 or dcc > 10:
                raise ValueError("Điểm chuyên cần phải nằm trong khoảng 0 - 10!")

        dgk = None
        if gk_s != "":
            try:
                dgk = float(gk_s)
            except ValueError:
                raise ValueError("Điểm giữa kỳ phải là số (0 - 10)!")
            if dgk < 0 or dgk > 10:
                raise ValueError("Điểm giữa kỳ phải nằm trong khoảng 0 - 10!")
            dgk = self._lam_tron_05(dgk)

        dck = None
        if ck_s != "":
            try:
                dck = float(ck_s)
            except ValueError:
                raise ValueError("Điểm cuối kỳ phải là số (0 - 10)!")
            if dck < 0 or dck > 10:
                raise ValueError("Điểm cuối kỳ phải nằm trong khoảng 0 - 10!")
            dck = self._lam_tron_05(dck)

        return dcc, dgk, dck

    def tinh_diem_het_mon_realtime(self):
        try:
            dcc, dgk, dck = self._parse_and_validate()
            self.lbl_loi.config(text="")
            if dcc is None and dgk is None and dck is None:
                self._set_readonly(self.txt_hetmon, "")
                return
            dhm = (dcc or 0) * 0.1 + (dgk or 0.0) * 0.3 + (dck or 0.0) * 0.6
            self._set_readonly(self.txt_hetmon, f"{dhm:.2f}")
        except ValueError as e:
            self._set_readonly(self.txt_hetmon, "")
            self.lbl_loi.config(text=f"⚠ {e}")

    def cap_nhat_dong_dang_chon(self, chuyen_tiep=False):
        if not self.selected_iid:
            selected = self.tree.selection()
            if selected:
                self.selected_iid = selected[0]
            else:
                messagebox.showwarning("Chưa chọn SV", "Vui lòng chọn một sinh viên trong bảng!")
                return False

        try:
            dcc, dgk, dck = self._parse_and_validate()
        except ValueError as e:
            messagebox.showwarning("Dữ liệu điểm không hợp lệ", str(e))
            return False

        vals = list(self.tree.item(self.selected_iid)["values"])
        masv = vals[0]
        hoten = vals[1]

        cc_str = "" if dcc is None else str(dcc)
        gk_str = "" if dgk is None else f"{dgk:g}"
        ck_str = "" if dck is None else f"{dck:g}"

        if dcc is None and dgk is None and dck is None:
            hm_str = ""
        else:
            dhm = (dcc or 0) * 0.1 + (dgk or 0.0) * 0.3 + (dck or 0.0) * 0.6
            hm_str = f"{dhm:.2f}"

        self.tree.item(self.selected_iid, values=(masv, hoten, cc_str, gk_str, ck_str, hm_str))
        self.lbl_loi.config(text="")

        if chuyen_tiep:
            children = self.tree.get_children()
            idx = children.index(self.selected_iid)
            if idx + 1 < len(children):
                next_iid = children[idx + 1]
                self.tree.selection_set(next_iid)
                self.tree.focus(next_iid)
                self.tree.see(next_iid)
                self.txt_cc.focus()
        return True

    def ghi_diem_csdl(self):
        if not self.current_maltc:
            messagebox.showwarning("Chưa có dữ liệu", "Vui lòng bấm 'Bắt đầu' để tải danh sách sinh viên trước!")
            return

        items = self.tree.get_children()
        if not items:
            return

        if self.selected_iid:
            if not self.cap_nhat_dong_dang_chon(chuyen_tiep=False):
                return

        try:
            cur = self.conn.cursor()
            for iid in items:
                vals = self.tree.item(iid)["values"]
                masv = str(vals[0]).strip()
                dcc = None if str(vals[2]).strip() in ("", "None") else int(vals[2])
                dgk = None if str(vals[3]).strip() in ("", "None") else float(vals[3])
                dck = None if str(vals[4]).strip() in ("", "None") else float(vals[4])

                cur.execute(
                    "EXEC dbo.SP_GHI_DIEM ?, ?, ?, ?, ?",
                    (self.current_maltc, masv, dcc, dgk, dck),
                )
            self.conn.commit()
            cur.close()
            messagebox.showinfo("Thành công", "Đã ghi toàn bộ điểm vào CSDL!")
            self.bat_dau_load_sv()
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Lỗi ghi điểm", str(e))