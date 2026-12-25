import tkinter as tk
from tkinter import messagebox, ttk


class FormDangKy:
    def __init__(self, window, conn, user_info):
        self.window = window
        self.conn = conn
        self.user_info = user_info
        self.current_masv = ""

        self.window.title("ĐĂNG KÝ LỚP TÍN CHỈ")
        self.window.geometry("950x600")
        self.window.resizable(False, False)

        self.setup_ui()

        # Tự động điền mã SV đang đăng nhập nếu có
        default_masv = str(self.user_info.get("username", "")).strip()
        if default_masv:
            self.txt_masv.insert(0, default_masv)
            self.tim_sinh_vien()

    def setup_ui(self):
        tk.Label(
            self.window,
            text="ĐĂNG KÝ LỚP TÍN CHỈ",
            font=("Arial", 14, "bold"),
            fg="navy",
        ).pack(pady=10)

        # ---------------- 1. THÔNG TIN SINH VIÊN ----------------
        f_sv = tk.LabelFrame(
            self.window,
            text=" Thông tin sinh viên ",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=8,
        )
        f_sv.pack(fill="x", padx=15, pady=5)

        tk.Label(f_sv, text="Mã Sinh Viên:").grid(row=0, column=0, padx=5, pady=4, sticky="e")
        self.txt_masv = tk.Entry(f_sv, width=18)
        self.txt_masv.grid(row=0, column=1, padx=5, pady=4, sticky="w")
        self.txt_masv.bind("<Return>", lambda e: self.tim_sinh_vien())

        tk.Button(
            f_sv,
            text="🔍 Tìm SV",
            width=10,
            command=self.tim_sinh_vien,
        ).grid(row=0, column=2, padx=6, pady=4)

        tk.Label(f_sv, text="Họ:").grid(row=0, column=3, padx=(15, 5), pady=4, sticky="e")
        self.txt_ho = tk.Entry(f_sv, width=22, state="readonly")
        self.txt_ho.grid(row=0, column=4, padx=5, pady=4, sticky="w")

        tk.Label(f_sv, text="Tên:").grid(row=0, column=5, padx=5, pady=4, sticky="e")
        self.txt_ten = tk.Entry(f_sv, width=14, state="readonly")
        self.txt_ten.grid(row=0, column=6, padx=5, pady=4, sticky="w")

        tk.Label(f_sv, text="Mã Lớp:").grid(row=0, column=7, padx=5, pady=4, sticky="e")
        self.txt_malop = tk.Entry(f_sv, width=15, state="readonly")
        self.txt_malop.grid(row=0, column=8, padx=5, pady=4, sticky="w")

        # ---------------- 2. BỘ LỌC NIÊN KHÓA - HỌC KỲ ----------------
        f_loc = tk.LabelFrame(
            self.window,
            text=" Lọc lớp tín chỉ đã mở ",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=8,
        )
        f_loc.pack(fill="x", padx=15, pady=5)

        tk.Label(f_loc, text="Niên Khóa (VD: 2021-2022):").pack(side=tk.LEFT, padx=5)
        self.txt_nienkhoa = tk.Entry(f_loc, width=14)
        self.txt_nienkhoa.insert(0, "2021-2022")
        self.txt_nienkhoa.pack(side=tk.LEFT, padx=5)

        tk.Label(f_loc, text="Học Kỳ:").pack(side=tk.LEFT, padx=(15, 5))
        self.cb_hocky = ttk.Combobox(f_loc, values=["1", "2", "3", "4"], state="readonly", width=6)
        self.cb_hocky.set("1")
        self.cb_hocky.pack(side=tk.LEFT, padx=5)

        tk.Button(
            f_loc,
            text="📋 Lọc Lớp Tín Chỉ",
            bg="#2196F3",
            fg="white",
            width=18,
            command=self.load_ds_ltc,
        ).pack(side=tk.LEFT, padx=15)

        # ---------------- 3. BẢNG DANH SÁCH LỚP TÍN CHỈ ----------------
        f_table = tk.Frame(self.window)
        f_table.pack(fill="both", expand=True, padx=15, pady=6)

        cols = ("MALTC", "MAMH", "TENMH", "NHOM", "HOTENGV", "SOSVTOITHIEU", "SOSVDADK", "TRANGTHAI")
        self.tree = ttk.Treeview(f_table, columns=cols, show="headings", height=12)

        self.tree.heading("MALTC", text="Mã LTC")
        self.tree.heading("MAMH", text="Mã MH")
        self.tree.heading("TENMH", text="Tên Môn Học")
        self.tree.heading("NHOM", text="Nhóm")
        self.tree.heading("HOTENGV", text="Giảng Viên Giảng")
        self.tree.heading("SOSVTOITHIEU", text="SV Tối Thiểu")
        self.tree.heading("SOSVDADK", text="SV Đã ĐK")
        self.tree.heading("TRANGTHAI", text="Trạng Thái")

        self.tree.column("MALTC", width=70, anchor="center")
        self.tree.column("MAMH", width=85, anchor="center")
        self.tree.column("TENMH", width=230, anchor="w")
        self.tree.column("NHOM", width=60, anchor="center")
        self.tree.column("HOTENGV", width=180, anchor="w")
        self.tree.column("SOSVTOITHIEU", width=90, anchor="center")
        self.tree.column("SOSVDADK", width=85, anchor="center")
        self.tree.column("TRANGTHAI", width=100, anchor="center")

        scroll_y = ttk.Scrollbar(f_table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)
        self.tree.pack(side=tk.LEFT, fill="both", expand=True)
        scroll_y.pack(side=tk.RIGHT, fill="y")

        # ---------------- 4. NÚT ĐĂNG KÝ / HỦY ----------------
        f_btn = tk.Frame(self.window)
        f_btn.pack(pady=10)

        tk.Button(
            f_btn,
            text="✅ Đăng Ký",
            width=16,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            command=lambda: self.thuc_hien_dang_ky(huy=0),
        ).pack(side=tk.LEFT, padx=8)

        tk.Button(
            f_btn,
            text="❌ Hủy Đăng Ký",
            width=16,
            bg="#f44336",
            fg="white",
            font=("Arial", 10, "bold"),
            command=lambda: self.thuc_hien_dang_ky(huy=1),
        ).pack(side=tk.LEFT, padx=8)

        tk.Button(
            f_btn,
            text="Thoát",
            width=12,
            command=self.window.destroy,
        ).pack(side=tk.LEFT, padx=8)

    def _set_readonly_entry(self, entry, value):
        entry.config(state="normal")
        entry.delete(0, tk.END)
        entry.insert(0, value)
        entry.config(state="readonly")

    def tim_sinh_vien(self):
        masv = self.txt_masv.get().strip().upper()
        if not masv:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Mã sinh viên!")
            return

        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_TT_SV_DK ?", (masv,))
            row = cur.fetchone()
            cur.close()

            if not row:
                raise Exception("Không tìm thấy sinh viên.")

            self.current_masv = str(row[0]).strip()
            self._set_readonly_entry(self.txt_ho, str(row[1]).strip() if row[1] else "")
            self._set_readonly_entry(self.txt_ten, str(row[2]).strip() if row[2] else "")
            self._set_readonly_entry(self.txt_malop, str(row[3]).strip() if row[3] else "")

            # Tự động lọc nếu đã có niên khóa
            if self.txt_nienkhoa.get().strip():
                self.load_ds_ltc()
        except Exception as e:
            self.current_masv = ""
            self._set_readonly_entry(self.txt_ho, "")
            self._set_readonly_entry(self.txt_ten, "")
            self._set_readonly_entry(self.txt_malop, "")
            for item in self.tree.get_children():
                self.tree.delete(item)
            messagebox.showerror("Lỗi tra cứu SV", str(e))

    def load_ds_ltc(self):
        if not self.current_masv:
            messagebox.showwarning("Chưa có SV", "Vui lòng nhập và tìm thông tin sinh viên trước!")
            return

        nienkhoa = self.txt_nienkhoa.get().strip()
        hocky_str = self.cb_hocky.get().strip()
        if not nienkhoa or not hocky_str:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Niên khóa và chọn Học kỳ!")
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            cur = self.conn.cursor()
            cur.execute(
                "EXEC dbo.SP_DS_LTC_DANGKY ?, ?, ?",
                (nienkhoa, int(hocky_str), self.current_masv),
            )
            rows = cur.fetchall()
            cur.close()

            for r in rows:
                maltc = r[0]
                mamh = str(r[1]).strip() if r[1] else ""
                tenmh = str(r[2]).strip() if r[2] else ""
                nhom = r[3]
                hotengv = str(r[4]).strip() if r[4] else ""
                sv_tt = r[5]
                sv_dadk = r[6]
                dadk = "Đã ĐK" if bool(r[7]) else "Chưa ĐK"
                self.tree.insert(
                    "",
                    "end",
                    values=(maltc, mamh, tenmh, nhom, hotengv, sv_tt, sv_dadk, dadk),
                )
        except Exception as e:
            messagebox.showerror("Lỗi tải lớp tín chỉ", str(e))

    def thuc_hien_dang_ky(self, huy):
        if not self.current_masv:
            messagebox.showwarning("Chưa có SV", "Vui lòng tìm thông tin sinh viên trước!")
            return

        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Chưa chọn lớp", "Vui lòng chọn một lớp tín chỉ trong bảng!")
            return

        vals = self.tree.item(selected[0])["values"]
        maltc = int(vals[0])
        tenmh = vals[2]
        nhom = vals[3]

        hanh_dong = "Hủy đăng ký" if huy == 1 else "Đăng ký"
        if not messagebox.askyesno("Xác nhận", f"{hanh_dong} môn [{tenmh}] - Nhóm {nhom}?"):
            return

        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_DANGKY ?, ?, ?", (maltc, self.current_masv, huy))
            self.conn.commit()
            cur.close()
            messagebox.showinfo("Thành công", f"{hanh_dong} thành công!")
            self.load_ds_ltc()
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Lỗi", str(e))