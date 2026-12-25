import datetime
import tkinter as tk
from tkinter import messagebox, ttk


class FormDongHocPhi:
    def __init__(self, window, conn, user_info):
        self.window = window
        self.conn = conn
        self.user_info = user_info

        self.current_masv = None
        self.selected_nk = None
        self.selected_hk = None

        self.window.title("ĐÓNG HỌC PHÍ SINH VIÊN")
        self.window.geometry("920x680")
        self.window.resizable(False, False)

        self.setup_ui()

    def setup_ui(self):
        tk.Label(
            self.window,
            text="QUẢN LÝ ĐÓNG HỌC PHÍ SINH VIÊN",
            font=("Arial", 14, "bold"),
            fg="navy",
        ).pack(pady=10)

        # ---------------- 1. TÌM SINH VIÊN ----------------
        f_sv = tk.LabelFrame(
            self.window,
            text=" Thông tin sinh viên ",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=8,
        )
        f_sv.pack(fill="x", padx=15, pady=4)

        tk.Label(f_sv, text="Mã SV:").grid(row=0, column=0, padx=5, pady=4, sticky="e")
        self.txt_masv = tk.Entry(f_sv, width=16)
        self.txt_masv.grid(row=0, column=1, padx=5, pady=4, sticky="w")
        self.txt_masv.bind("<Return>", lambda e: self.tim_sinh_vien())

        tk.Button(
            f_sv,
            text="🔍 Tìm",
            bg="#2196F3",
            fg="white",
            font=("Arial", 9, "bold"),
            width=10,
            command=self.tim_sinh_vien,
        ).grid(row=0, column=2, padx=6, pady=4)

        tk.Label(f_sv, text="Họ Tên:").grid(row=0, column=3, padx=(15, 5), pady=4, sticky="e")
        self.txt_hoten = tk.Entry(f_sv, width=30, state="readonly")
        self.txt_hoten.grid(row=0, column=4, padx=5, pady=4, sticky="w")

        tk.Label(f_sv, text="Mã Lớp:").grid(row=0, column=5, padx=(15, 5), pady=4, sticky="e")
        self.txt_malop = tk.Entry(f_sv, width=15, state="readonly")
        self.txt_malop.grid(row=0, column=6, padx=5, pady=4, sticky="w")

        # ---------------- 2. BẢNG HỌC PHÍ THEO NIÊN KHÓA, HỌC KỲ ----------------
        f_hp = tk.LabelFrame(
            self.window,
            text=" Danh sách học phí theo Niên khóa & Học kỳ (chọn 1 dòng để xem chi tiết đóng tiền) ",
            font=("Arial", 10, "bold"),
            fg="blue",
            padx=10,
            pady=8,
        )
        f_hp.pack(fill="both", expand=True, padx=15, pady=5)

        cols_hp = ("NIENKHOA", "HOCKY", "HOCPHI", "DADONG", "CANDONG")
        self.tv_hp = ttk.Treeview(f_hp, columns=cols_hp, show="headings", height=6)

        self.tv_hp.heading("NIENKHOA", text="Niên Khóa")
        self.tv_hp.heading("HOCKY", text="Học Kỳ")
        self.tv_hp.heading("HOCPHI", text="Học Phí")
        self.tv_hp.heading("DADONG", text="Số Tiền Đã Đóng")
        self.tv_hp.heading("CANDONG", text="Số Tiền Cần Đóng")

        self.tv_hp.column("NIENKHOA", width=130, anchor="center")
        self.tv_hp.column("HOCKY", width=90, anchor="center")
        self.tv_hp.column("HOCPHI", width=180, anchor="e")
        self.tv_hp.column("DADONG", width=180, anchor="e")
        self.tv_hp.column("CANDONG", width=180, anchor="e")

        sb_hp = ttk.Scrollbar(f_hp, orient="vertical", command=self.tv_hp.yview)
        self.tv_hp.configure(yscrollcommand=sb_hp.set)
        self.tv_hp.pack(side=tk.LEFT, fill="both", expand=True)
        sb_hp.pack(side=tk.RIGHT, fill="y")

        self.tv_hp.bind("<<TreeviewSelect>>", self.on_select_hocphi)

        # Khung thêm Học phí cả kỳ
        f_add_hp = tk.LabelFrame(
            self.window,
            text=" Thêm thông tin học phí cả kỳ ",
            font=("Arial", 9, "bold"),
            padx=10,
            pady=6,
        )
        f_add_hp.pack(fill="x", padx=15, pady=4)

        tk.Label(f_add_hp, text="Niên Khóa:").grid(row=0, column=0, padx=5, pady=4, sticky="e")
        self.txt_nk = tk.Entry(f_add_hp, width=14)
        self.txt_nk.insert(0, "2021-2022")
        self.txt_nk.grid(row=0, column=1, padx=5, pady=4, sticky="w")

        tk.Label(f_add_hp, text="Học Kỳ:").grid(row=0, column=2, padx=5, pady=4, sticky="e")
        self.cb_hk = ttk.Combobox(f_add_hp, values=["1", "2", "3", "4"], state="readonly", width=6)
        self.cb_hk.set("1")
        self.cb_hk.grid(row=0, column=3, padx=5, pady=4, sticky="w")

        tk.Label(f_add_hp, text="Học Phí (VNĐ):").grid(row=0, column=4, padx=5, pady=4, sticky="e")
        self.txt_hocphi = tk.Entry(f_add_hp, width=18)
        self.txt_hocphi.insert(0, "6000000")
        self.txt_hocphi.grid(row=0, column=5, padx=5, pady=4, sticky="w")

        tk.Button(
            f_add_hp,
            text="➕ Ghi Học Phí Kỳ",
            bg="#4CAF50",
            fg="white",
            font=("Arial", 9, "bold"),
            width=18,
            command=self.them_hoc_phi_ky,
        ).grid(row=0, column=6, padx=(15, 5), pady=4)

        # ---------------- 3. CHI TIẾT ĐÓNG HỌC PHÍ ----------------
        f_ct = tk.LabelFrame(
            self.window,
            text=" Chi tiết các lần đóng học phí của kỳ đang chọn ",
            font=("Arial", 10, "bold"),
            fg="darkgreen",
            padx=10,
            pady=8,
        )
        f_ct.pack(fill="both", expand=True, padx=15, pady=5)

        cols_ct = ("NGAYDONG", "SOTIENDONG")
        self.tv_ct = ttk.Treeview(f_ct, columns=cols_ct, show="headings", height=5)

        self.tv_ct.heading("NGAYDONG", text="Ngày Đóng")
        self.tv_ct.heading("SOTIENDONG", text="Số Tiền Đóng (VNĐ)")

        self.tv_ct.column("NGAYDONG", width=250, anchor="center")
        self.tv_ct.column("SOTIENDONG", width=300, anchor="e")

        sb_ct = ttk.Scrollbar(f_ct, orient="vertical", command=self.tv_ct.yview)
        self.tv_ct.configure(yscrollcommand=sb_ct.set)
        self.tv_ct.pack(side=tk.LEFT, fill="both", expand=True)
        sb_ct.pack(side=tk.RIGHT, fill="y")

        # Khung nhập đóng tiền
        f_dong = tk.LabelFrame(
            self.window,
            text=" Ghi nhận đóng học phí cho kỳ đang chọn ",
            font=("Arial", 9, "bold"),
            padx=10,
            pady=6,
        )
        f_dong.pack(fill="x", padx=15, pady=4)

        tk.Label(f_dong, text="Ngày Đóng (dd/mm/yyyy):").grid(row=0, column=0, padx=5, pady=4, sticky="e")
        self.txt_ngaydong = tk.Entry(f_dong, width=15)
        self.txt_ngaydong.insert(0, datetime.date.today().strftime("%d/%m/%Y"))
        self.txt_ngaydong.grid(row=0, column=1, padx=5, pady=4, sticky="w")

        tk.Label(f_dong, text="Số Tiền Đóng (VNĐ):").grid(row=0, column=2, padx=5, pady=4, sticky="e")
        self.txt_sotiendong = tk.Entry(f_dong, width=20)
        self.txt_sotiendong.grid(row=0, column=3, padx=5, pady=4, sticky="w")

        tk.Button(
            f_dong,
            text="💵 Ghi Đóng Học Phí",
            bg="#FF9800",
            fg="white",
            font=("Arial", 9, "bold"),
            width=18,
            command=self.ghi_dong_hoc_phi,
        ).grid(row=0, column=4, padx=(15, 5), pady=4)

        tk.Button(
            f_dong,
            text="Thoát",
            width=10,
            command=self.window.destroy,
        ).grid(row=0, column=5, padx=8, pady=4)

    def _set_readonly(self, entry, value):
        entry.config(state="normal")
        entry.delete(0, tk.END)
        entry.insert(0, value)
        entry.config(state="readonly")

    @staticmethod
    def _fmt_money(val):
        try:
            return f"{int(val):,}"
        except Exception:
            return "0"

    def tim_sinh_vien(self):
        masv = self.txt_masv.get().strip()
        if not masv:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Mã sinh viên!")
            return

        self.current_masv = None
        self.selected_nk = None
        self.selected_hk = None
        self._set_readonly(self.txt_hoten, "")
        self._set_readonly(self.txt_malop, "")
        for item in self.tv_hp.get_children():
            self.tv_hp.delete(item)
        for item in self.tv_ct.get_children():
            self.tv_ct.delete(item)

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_TIM_SV_HOCPHI ?", (masv,))
            row = cur.fetchone()
            if not row:
                messagebox.showinfo("Thông báo", "Không tìm thấy sinh viên!")
                return

            self.current_masv = str(row[0]).strip()
            self._set_readonly(self.txt_hoten, str(row[1]).strip())
            self._set_readonly(self.txt_malop, str(row[2]).strip())
        except Exception as e:
            messagebox.showerror("Lỗi tìm sinh viên", str(e))
            return
        finally:
            if cur is not None:
                cur.close()

        self.load_ds_hocphi()

    def load_ds_hocphi(self):
        if not self.current_masv:
            return

        for item in self.tv_hp.get_children():
            self.tv_hp.delete(item)
        for item in self.tv_ct.get_children():
            self.tv_ct.delete(item)
        self.selected_nk = None
        self.selected_hk = None

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_DS_HOCPHI_SV ?", (self.current_masv,))
            rows = cur.fetchall()

            for r in rows:
                nk = str(r[0]).strip()
                hk = str(r[1]).strip()
                hp = self._fmt_money(r[2])
                dadong = self._fmt_money(r[3])
                candong = self._fmt_money(r[4])
                self.tv_hp.insert("", "end", values=(nk, hk, hp, dadong, candong))

            children = self.tv_hp.get_children()
            if children:
                self.tv_hp.selection_set(children[0])
                self.tv_hp.focus(children[0])
        except Exception as e:
            messagebox.showerror("Lỗi tải học phí", str(e))
        finally:
            if cur is not None:
                cur.close()

    def on_select_hocphi(self, event):
        selected = self.tv_hp.selection()
        if not selected:
            return
        vals = self.tv_hp.item(selected[0])["values"]
        if not vals or len(vals) < 2:
            return

        self.selected_nk = str(vals[0]).strip()
        self.selected_hk = int(vals[1])
        self.load_ct_donghocphi()

    def load_ct_donghocphi(self):
        for item in self.tv_ct.get_children():
            self.tv_ct.delete(item)

        if not self.current_masv or not self.selected_nk or not self.selected_hk:
            return

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute(
                "EXEC dbo.SP_CT_DONGHOCPHI_SV ?, ?, ?",
                (self.current_masv, self.selected_nk, self.selected_hk),
            )
            rows = cur.fetchall()
            for r in rows:
                ngay_val = r[0]
                if isinstance(ngay_val, (datetime.date, datetime.datetime)):
                    ngay_str = ngay_val.strftime("%d/%m/%Y")
                else:
                    ngay_str = str(ngay_val).strip()
                tien_str = self._fmt_money(r[1])
                self.tv_ct.insert("", "end", values=(ngay_str, tien_str))
        except Exception as e:
            messagebox.showerror("Lỗi tải chi tiết đóng tiền", str(e))
        finally:
            if cur is not None:
                cur.close()

    def them_hoc_phi_ky(self):
        if not self.current_masv:
            messagebox.showwarning("Chưa có SV", "Vui lòng tìm sinh viên trước!")
            return

        nk = self.txt_nk.get().strip()
        hk_str = self.cb_hk.get().strip()
        hp_str = self.txt_hocphi.get().strip().replace(",", "").replace(".", "")

        if not nk or not hk_str or not hp_str:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đủ Niên khóa, Học kỳ và Học phí!")
            return

        try:
            hk = int(hk_str)
            hp = int(hp_str)
        except ValueError:
            messagebox.showwarning("Dữ liệu sai", "Học kỳ và Học phí phải là số nguyên!")
            return

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_THEM_HOCPHI ?, ?, ?, ?", (self.current_masv, nk, hk, hp))
            self.conn.commit()
            messagebox.showinfo("Thành công", "Đã thêm thông tin học phí kỳ mới!")
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Lỗi thêm học phí", str(e))
            return
        finally:
            if cur is not None:
                cur.close()

        self.load_ds_hocphi()

    def ghi_dong_hoc_phi(self):
        if not self.current_masv:
            messagebox.showwarning("Chưa có SV", "Vui lòng tìm sinh viên trước!")
            return

        if not self.selected_nk or not self.selected_hk:
            messagebox.showwarning("Chưa chọn học kỳ", "Vui lòng chọn 1 dòng học kỳ ở bảng trên để đóng tiền!")
            return

        ngay_raw = self.txt_ngaydong.get().strip()
        tien_raw = self.txt_sotiendong.get().strip().replace(",", "").replace(".", "")

        if not ngay_raw or not tien_raw:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Ngày đóng và Số tiền đóng!")
            return

        ngay_db = None
        for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
            try:
                ngay_db = datetime.datetime.strptime(ngay_raw, fmt).strftime("%Y-%m-%d")
                break
            except ValueError:
                pass
        if not ngay_db:
            messagebox.showwarning("Sai định dạng ngày", "Ngày đóng phải có dạng dd/mm/yyyy (VD: 22/12/2026)!")
            return

        try:
            sotien = int(tien_raw)
        except ValueError:
            messagebox.showwarning("Dữ liệu sai", "Số tiền đóng phải là số nguyên!")
            return

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute(
                "EXEC dbo.SP_DONG_HOCPHI ?, ?, ?, ?, ?",
                (self.current_masv, self.selected_nk, self.selected_hk, ngay_db, sotien),
            )
            self.conn.commit()
            messagebox.showinfo("Thành công", "Đã ghi nhận đóng học phí thành công!")
            self.txt_sotiendong.delete(0, tk.END)
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Lỗi đóng học phí", str(e))
            return
        finally:
            if cur is not None:
                cur.close()

        self.load_ds_hocphi()