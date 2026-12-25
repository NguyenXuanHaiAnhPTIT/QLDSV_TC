import tkinter as tk
from tkinter import messagebox, ttk


class FormLopTinChi:
    def __init__(self, parent, conn, user_info):
        self.window = tk.Toplevel(parent)
        self.window.title("QUẢN LÝ MỞ LỚP TÍN CHỈ")
        self.window.geometry("1080x620")
        self.window.resizable(False, False)

        # Giữ cửa sổ con hiển thị tập trung trên cửa sổ chính
        self.window.transient(parent)
        self.window.grab_set()

        self.conn = conn
        self.user_info = user_info

        # Trạng thái form: "XEM", "THEM", "SUA"
        self.mode = "XEM"
        self.current_maltc = None
        self.old_row_data = None
        self.undo_stack = []

        # Map hiển thị Combobox <-> Mã
        self.mh_display_to_code = {}
        self.mh_code_to_display = {}
        self.gv_display_to_code = {}
        self.gv_code_to_display = {}

        self.setup_ui()
        self.load_combobox_data()
        self.load_data()
        self.set_state("XEM")

    # ------------------------------------------------------------------
    # GIAO DIỆN
    # ------------------------------------------------------------------
    def setup_ui(self):
        tk.Label(
            self.window,
            text="DANH SÁCH LỚP TÍN CHỈ",
            font=("Arial", 14, "bold"),
            fg="navy",
        ).pack(pady=10)

        # 1. Bảng danh sách Lớp tín chỉ (Treeview)
        f_table = tk.Frame(self.window)
        f_table.pack(fill="both", expand=True, padx=15, pady=5)

        columns = (
            "MALTC",
            "NIENKHOA",
            "HOCKY",
            "MAMH",
            "TENMH",
            "NHOM",
            "MAGV",
            "HOTENGV",
            "SOSVTOITHIEU",
            "HUYLOP",
        )
        self.tree = ttk.Treeview(
            f_table, columns=columns, show="headings", height=11
        )

        self.tree.heading("MALTC", text="Mã LTC")
        self.tree.heading("NIENKHOA", text="Niên Khóa")
        self.tree.heading("HOCKY", text="Học Kỳ")
        self.tree.heading("MAMH", text="Mã MH")
        self.tree.heading("TENMH", text="Tên Môn Học")
        self.tree.heading("NHOM", text="Nhóm")
        self.tree.heading("MAGV", text="Mã GV")
        self.tree.heading("HOTENGV", text="Giảng Viên")
        self.tree.heading("SOSVTOITHIEU", text="SV Tối Thiểu")
        self.tree.heading("HUYLOP", text="Hủy Lớp")

        self.tree.column("MALTC", width=65, anchor="center")
        self.tree.column("NIENKHOA", width=95, anchor="center")
        self.tree.column("HOCKY", width=65, anchor="center")
        self.tree.column("MAMH", width=80, anchor="center")
        self.tree.column("TENMH", width=220, anchor="w")
        self.tree.column("NHOM", width=60, anchor="center")
        self.tree.column("MAGV", width=75, anchor="center")
        self.tree.column("HOTENGV", width=180, anchor="w")
        self.tree.column("SOSVTOITHIEU", width=95, anchor="center")
        self.tree.column("HUYLOP", width=75, anchor="center")

        scroll_y = ttk.Scrollbar(
            f_table, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scroll_y.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # 2. Khung nhập thông tin chi tiết
        f_detail = tk.LabelFrame(
            self.window,
            text=" Thông tin lớp tín chỉ ",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=10,
        )
        f_detail.pack(fill="x", padx=15, pady=5)

        # Hàng 1: Mã LTC, Niên khóa, Học kỳ, Nhóm
        tk.Label(f_detail, text="Mã LTC:").grid(
            row=0, column=0, sticky="e", padx=5, pady=5
        )
        self.entry_maltc = tk.Entry(f_detail, width=12)
        self.entry_maltc.grid(row=0, column=1, sticky="w", padx=5, pady=5)

        tk.Label(f_detail, text="Niên Khóa (VD: 2025-2026):").grid(
            row=0, column=2, sticky="e", padx=5, pady=5
        )
        self.entry_nienkhoa = tk.Entry(f_detail, width=15)
        self.entry_nienkhoa.grid(row=0, column=3, sticky="w", padx=5, pady=5)

        tk.Label(f_detail, text="Học Kỳ:").grid(
            row=0, column=4, sticky="e", padx=5, pady=5
        )
        self.cb_hocky = ttk.Combobox(
            f_detail, values=["1", "2", "3", "4"], state="readonly", width=8
        )
        self.cb_hocky.grid(row=0, column=5, sticky="w", padx=5, pady=5)

        tk.Label(f_detail, text="Nhóm:").grid(
            row=0, column=6, sticky="e", padx=5, pady=5
        )
        self.entry_nhom = tk.Entry(f_detail, width=10)
        self.entry_nhom.grid(row=0, column=7, sticky="w", padx=5, pady=5)

        # Hàng 2: Môn học, Giảng viên, SV tối thiểu, Hủy lớp
        tk.Label(f_detail, text="Môn Học:").grid(
            row=1, column=0, sticky="e", padx=5, pady=5
        )
        self.cb_monhoc = ttk.Combobox(
            f_detail, state="readonly", width=32
        )
        self.cb_monhoc.grid(
            row=1, column=1, columnspan=3, sticky="w", padx=5, pady=5
        )

        tk.Label(f_detail, text="Giảng Viên:").grid(
            row=1, column=4, sticky="e", padx=5, pady=5
        )
        self.cb_giangvien = ttk.Combobox(
            f_detail, state="readonly", width=28
        )
        self.cb_giangvien.grid(
            row=1, column=5, columnspan=3, sticky="w", padx=5, pady=5
        )

        tk.Label(f_detail, text="SV Tối Thiểu:").grid(
            row=2, column=0, sticky="e", padx=5, pady=5
        )
        self.entry_sosv = tk.Entry(f_detail, width=12)
        self.entry_sosv.grid(row=2, column=1, sticky="w", padx=5, pady=5)

        self.var_huylop = tk.BooleanVar(value=False)
        self.chk_huylop = tk.Checkbutton(
            f_detail, text="Hủy Lớp", variable=self.var_huylop
        )
        self.chk_huylop.grid(row=2, column=3, sticky="w", padx=5, pady=5)

        # 3. Khung các nút chức năng
        f_action = tk.Frame(self.window)
        f_action.pack(pady=10)

        self.btn_them = tk.Button(
            f_action, text="➕ Thêm", width=11, command=self.action_them
        )
        self.btn_them.grid(row=0, column=0, padx=5)

        self.btn_sua = tk.Button(
            f_action, text="✏️ Sửa", width=11, command=self.action_sua
        )
        self.btn_sua.grid(row=0, column=1, padx=5)

        self.btn_xoa = tk.Button(
            f_action, text="🗑️ Xóa", width=11, command=self.action_xoa
        )
        self.btn_xoa.grid(row=0, column=2, padx=5)

        self.btn_ghi = tk.Button(
            f_action,
            text="💾 Ghi (Lưu)",
            width=12,
            bg="#4CAF50",
            fg="white",
            command=self.action_ghi,
        )
        self.btn_ghi.grid(row=0, column=3, padx=5)

        self.btn_phuchoi = tk.Button(
            f_action,
            text="↩️ Phục hồi",
            width=12,
            bg="lightyellow",
            command=self.action_phuchoi,
        )
        self.btn_phuchoi.grid(row=0, column=4, padx=5)

        self.btn_lammoi = tk.Button(
            f_action, text="🔄 Làm mới", width=11, command=self.load_data
        )
        self.btn_lammoi.grid(row=0, column=5, padx=5)

        self.btn_thoat = tk.Button(
            f_action, text="Thoát", width=10, command=self.window.destroy
        )
        self.btn_thoat.grid(row=0, column=6, padx=5)

    # ------------------------------------------------------------------
    # TẢI DỮ LIỆU TỪ SQL SERVER
    # ------------------------------------------------------------------
    def load_combobox_data(self):
        # Load Môn học (SP_DS_MONHOC trả về: MAMH, TENMH, SOTIET_LT, SOTIET_TH)
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_DS_MONHOC")
            mh_rows = cur.fetchall()
            cur.close()

            self.mh_display_to_code.clear()
            self.mh_code_to_display.clear()
            mh_values = []
            for r in mh_rows:
                mamh_raw, tenmh_raw, *_ = r
                mamh = str(mamh_raw).strip()
                tenmh = str(tenmh_raw).strip()
                disp = f"{mamh} - {tenmh}"
                self.mh_display_to_code[disp] = mamh
                self.mh_code_to_display[mamh] = disp
                mh_values.append(disp)
            self.cb_monhoc["values"] = mh_values
        except Exception as e:
            messagebox.showerror(
                "Lỗi", f"Không tải được danh sách môn học:\n{e}"
            )

        # Load Giảng viên (trả về: MAGV, HOTENGV)
        try:
            cur = self.conn.cursor()
            try:
                cur.execute("EXEC dbo.SP_DS_GIANGVIEN")
            except Exception:
                cur.execute(
                    "SELECT MAGV, HO + N' ' + TEN AS HOTENGV "
                    "FROM dbo.GIANGVIEN ORDER BY TEN, HO"
                )
            gv_rows = cur.fetchall()
            cur.close()

            self.gv_display_to_code.clear()
            self.gv_code_to_display.clear()
            gv_values = []
            for r in gv_rows:
                magv_raw, hoten_raw, *_ = r
                magv = str(magv_raw).strip()
                hoten = str(hoten_raw).strip()
                disp = f"{magv} - {hoten}"
                self.gv_display_to_code[disp] = magv
                self.gv_code_to_display[magv] = disp
                gv_values.append(disp)
            self.cb_giangvien["values"] = gv_values
        except Exception as e:
            messagebox.showerror(
                "Lỗi", f"Không tải được danh sách giảng viên:\n{e}"
            )

    def load_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_DS_LTC")
            rows = cur.fetchall()
            for r in rows:
                (
                    maltc,
                    nienkhoa_raw,
                    hocky,
                    mamh_raw,
                    tenmh_raw,
                    nhom,
                    magv_raw,
                    hotengv_raw,
                    sosv,
                    huylop_raw,
                ) = r

                nienkhoa = str(nienkhoa_raw).strip() if nienkhoa_raw is not None else ""
                mamh = str(mamh_raw).strip() if mamh_raw is not None else ""
                tenmh = str(tenmh_raw).strip() if tenmh_raw is not None else ""
                magv = str(magv_raw).strip() if magv_raw is not None else ""
                hotengv = str(hotengv_raw).strip() if hotengv_raw is not None else ""
                huylop_str = "Có" if bool(huylop_raw) else "Không"

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        maltc,
                        nienkhoa,
                        hocky,
                        mamh,
                        tenmh,
                        nhom,
                        magv,
                        hotengv,
                        sosv,
                        huylop_str,
                    ),
                )
            cur.close()
        except Exception as e:
            messagebox.showerror(
                "Lỗi CSDL", f"Không tải được danh sách lớp tín chỉ:\n{e}"
            )

    # ------------------------------------------------------------------
    # QUẢN LÝ TRẠNG THÁI NHẬP LIỆU & NÚT BẤM
    # ------------------------------------------------------------------
    def set_state(self, state):
        self.mode = state
        is_editing = state in ("THEM", "SUA")

        # Mã LTC luôn tự tăng nên luôn khóa
        self.entry_maltc.config(state="disabled")

        input_state = "normal" if is_editing else "disabled"
        combo_state = "readonly" if is_editing else "disabled"

        self.entry_nienkhoa.config(state=input_state)
        self.cb_hocky.config(state=combo_state)
        self.entry_nhom.config(state=input_state)
        self.cb_monhoc.config(state=combo_state)
        self.cb_giangvien.config(state=combo_state)
        self.entry_sosv.config(state=input_state)
        self.chk_huylop.config(state=input_state)

        self.btn_them.config(state="disabled" if is_editing else "normal")
        self.btn_sua.config(state="disabled" if is_editing else "normal")
        self.btn_xoa.config(state="disabled" if is_editing else "normal")
        self.btn_lammoi.config(state="disabled" if is_editing else "normal")
        self.btn_ghi.config(state="normal" if is_editing else "disabled")

        phuchoi_state = (
            "normal" if (is_editing or len(self.undo_stack) > 0) else "disabled"
        )
        self.btn_phuchoi.config(state=phuchoi_state)

    def clear_entries(self):
        for entry in (
            self.entry_maltc,
            self.entry_nienkhoa,
            self.entry_nhom,
            self.entry_sosv,
        ):
            entry.config(state="normal")
            entry.delete(0, tk.END)
        self.cb_hocky.set("1")
        self.cb_monhoc.set("")
        self.cb_giangvien.set("")
        self.var_huylop.set(False)

    def on_select(self, event):
        if self.mode != "XEM":
            return
        selected = self.tree.selection()
        if not selected:
            return
        item_id = next(iter(selected))
        vals = self.tree.item(item_id)["values"]
        if not vals or len(vals) < 10:
            return

        (
            maltc,
            nienkhoa,
            hocky,
            mamh_raw,
            tenmh,
            nhom,
            magv_raw,
            hotengv,
            sosv,
            huylop_str,
        ) = vals

        self.current_maltc = int(maltc)

        for entry in (
            self.entry_maltc,
            self.entry_nienkhoa,
            self.entry_nhom,
            self.entry_sosv,
        ):
            entry.config(state="normal")
            entry.delete(0, tk.END)

        self.entry_maltc.insert(0, str(maltc))
        self.entry_nienkhoa.insert(0, str(nienkhoa))
        self.cb_hocky.set(str(hocky))
        self.entry_nhom.insert(0, str(nhom))
        self.entry_sosv.insert(0, str(sosv))

        mamh = str(mamh_raw).strip()
        magv = str(magv_raw).strip()
        self.cb_monhoc.set(self.mh_code_to_display.get(mamh, mamh))
        self.cb_giangvien.set(self.gv_code_to_display.get(magv, magv))
        self.var_huylop.set(True if str(huylop_str) == "Có" else False)

        self.set_state("XEM")

    # ------------------------------------------------------------------
    # XỬ LÝ CÁC NÚT BẤM
    # ------------------------------------------------------------------
    def action_them(self):
        self.current_maltc = None
        self.old_row_data = None
        self.clear_entries()
        self.set_state("THEM")
        self.entry_nienkhoa.focus()

    def action_sua(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                "Cảnh báo", "Vui lòng chọn một Lớp tín chỉ để sửa!"
            )
            return
        item_id = next(iter(selected))
        vals = self.tree.item(item_id)["values"]
        (
            maltc,
            nienkhoa,
            hocky,
            mamh,
            tenmh,
            nhom,
            magv,
            hotengv,
            sosv,
            huylop_str,
        ) = vals

        self.current_maltc = int(maltc)
        self.old_row_data = {
            "maltc": int(maltc),
            "nienkhoa": str(nienkhoa).strip(),
            "hocky": int(hocky),
            "mamh": str(mamh).strip(),
            "nhom": int(nhom),
            "magv": str(magv).strip(),
            "sosv": int(sosv),
            "huylop": 1 if str(huylop_str) == "Có" else 0,
        }
        self.set_state("SUA")
        self.entry_nienkhoa.focus()

    def action_xoa(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                "Cảnh báo", "Vui lòng chọn một Lớp tín chỉ để xóa!"
            )
            return

        item_id = next(iter(selected))
        vals = self.tree.item(item_id)["values"]
        (
            maltc_raw,
            nienkhoa,
            hocky,
            mamh,
            tenmh_raw,
            nhom,
            magv,
            hotengv,
            sosv,
            huylop_str,
        ) = vals

        maltc = int(maltc_raw)
        tenmh = str(tenmh_raw).strip()

        ok = messagebox.askyesno(
            "Xác nhận xóa",
            f"Bạn có chắc muốn xóa lớp tín chỉ [{tenmh} - Nhóm {nhom}] (Mã {maltc}) không?",
        )
        if not ok:
            return

        old_data = {
            "nienkhoa": str(nienkhoa).strip(),
            "hocky": int(hocky),
            "mamh": str(mamh).strip(),
            "nhom": int(nhom),
            "magv": str(magv).strip(),
            "sosv": int(sosv),
            "huylop": 1 if str(huylop_str) == "Có" else 0,
        }

        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_XOA_LTC ?", (maltc,))
            self.conn.commit()
            cur.close()

            self.undo_stack.append(("THEM", old_data))
            messagebox.showinfo("Thành công", "Đã xóa lớp tín chỉ thành công!")
            self.clear_entries()
            self.load_data()
            self.set_state("XEM")
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Lỗi khi xóa", str(e))

    def action_ghi(self):
        nienkhoa = self.entry_nienkhoa.get().strip()
        hk_str = self.cb_hocky.get().strip()
        nhom_str = self.entry_nhom.get().strip()
        mh_disp = self.cb_monhoc.get().strip()
        gv_disp = self.cb_giangvien.get().strip()
        sosv_str = self.entry_sosv.get().strip()
        huylop = 1 if self.var_huylop.get() else 0

        if not nienkhoa or not hk_str or not nhom_str or not mh_disp or not gv_disp or not sosv_str:
            messagebox.showwarning(
                "Thiếu thông tin", "Vui lòng nhập đầy đủ thông tin lớp tín chỉ!"
            )
            return

        try:
            hocky = int(hk_str)
            nhom = int(nhom_str)
            sosv = int(sosv_str)
        except ValueError:
            messagebox.showwarning(
                "Dữ liệu sai", "Học kỳ, Nhóm và SV tối thiểu phải là số nguyên!"
            )
            return

        mamh_fallback = next(iter(mh_disp.split(" - "))).strip()
        magv_fallback = next(iter(gv_disp.split(" - "))).strip()
        mamh = self.mh_display_to_code.get(mh_disp, mamh_fallback)
        magv = self.gv_display_to_code.get(gv_disp, magv_fallback)

        try:
            cur = self.conn.cursor()
            if self.mode == "THEM":
                cur.execute(
                    "EXEC dbo.SP_THEM_LTC ?, ?, ?, ?, ?, ?, ?",
                    (nienkhoa, hocky, mamh, nhom, magv, sosv, huylop),
                )
                while cur.description is None and cur.nextset():
                    pass
                row = cur.fetchone()
                self.conn.commit()
                cur.close()

                if row is not None:
                    new_maltc, *_ = row
                    if new_maltc is not None:
                        self.undo_stack.append(("XOA", int(new_maltc)))
                messagebox.showinfo("Thành công", "Mở lớp tín chỉ mới thành công!")

            elif self.mode == "SUA":
                cur.execute(
                    "EXEC dbo.SP_SUA_LTC ?, ?, ?, ?, ?, ?, ?, ?",
                    (
                        self.current_maltc,
                        nienkhoa,
                        hocky,
                        mamh,
                        nhom,
                        magv,
                        sosv,
                        huylop,
                    ),
                )
                self.conn.commit()
                cur.close()

                if self.old_row_data:
                    self.undo_stack.append(("SUA", self.old_row_data))
                messagebox.showinfo(
                    "Thành công", "Cập nhật lớp tín chỉ thành công!"
                )

            self.load_data()
            self.set_state("XEM")
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Lỗi lưu dữ liệu", str(e))

    def action_phuchoi(self):
        if self.mode in ("THEM", "SUA"):
            self.set_state("XEM")
            self.on_select(None)
            return

        if not self.undo_stack:
            return

        action, data = self.undo_stack.pop()
        try:
            cur = self.conn.cursor()
            if action == "XOA":
                cur.execute("EXEC dbo.SP_XOA_LTC ?", (data,))
            elif action == "THEM":
                cur.execute(
                    "EXEC dbo.SP_THEM_LTC ?, ?, ?, ?, ?, ?, ?",
                    (
                        data["nienkhoa"],
                        data["hocky"],
                        data["mamh"],
                        data["nhom"],
                        data["magv"],
                        data["sosv"],
                        data["huylop"],
                    ),
                )
            elif action == "SUA":
                cur.execute(
                    "EXEC dbo.SP_SUA_LTC ?, ?, ?, ?, ?, ?, ?, ?",
                    (
                        data["maltc"],
                        data["nienkhoa"],
                        data["hocky"],
                        data["mamh"],
                        data["nhom"],
                        data["magv"],
                        data["sosv"],
                        data["huylop"],
                    ),
                )
            self.conn.commit()
            cur.close()
            messagebox.showinfo("Phục hồi", "Đã hoàn tác thao tác trước đó!")
            self.load_data()
            self.set_state("XEM")
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Lỗi phục hồi", str(e))