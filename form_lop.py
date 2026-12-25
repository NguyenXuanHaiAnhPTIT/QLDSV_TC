import datetime
import re
import tkinter as tk
from tkinter import messagebox, ttk


class FormLopSV:

  def __init__(self, parent, conn, user_info):
    self.window = tk.Toplevel(parent)
    self.window.title("QUẢN LÝ LỚP & SINH VIÊN")
    self.window.geometry("1100x700")

    # Giữ cửa sổ con hiển thị tập trung trên cửa sổ chính
    self.window.transient(parent)
    self.window.grab_set()

    self.conn = conn
    self.user_info = user_info
    self.group = user_info.get("group", "")

    # Trạng thái thao tác: 'THEM_LOP', 'SUA_LOP', 'THEM_SV', 'SUA_SV', None
    self.action_state = None

    self.setup_ui()
    self.load_ds_lop()
    self.window.protocol("WM_DELETE_WINDOW", self.btn_thoat_click)

  def setup_ui(self):
    # ------------------- PHẦN 1: QUẢN LÝ LỚP -------------------
    f_lop = tk.LabelFrame(
        self.window,
        text=" DANH SÁCH LỚP ",
        font=("Arial", 10, "bold"),
        fg="blue",
        padx=10,
        pady=10,
    )
    f_lop.pack(fill="both", expand=True, padx=10, pady=5)

    # Bảng Lớp (Treeview)
    cols_lop = ("MALOP", "TENLOP", "KHOAHOC")
    self.tv_lop = ttk.Treeview(
        f_lop, columns=cols_lop, show="headings", height=5
    )
    self.tv_lop.heading("MALOP", text="Mã Lớp")
    self.tv_lop.heading("TENLOP", text="Tên Lớp")
    self.tv_lop.heading("KHOAHOC", text="Khóa Học")

    self.tv_lop.column("MALOP", width=140, minwidth=100, anchor="center")
    self.tv_lop.column("TENLOP", width=380, minwidth=200, anchor="w")
    self.tv_lop.column("KHOAHOC", width=140, minwidth=100, anchor="center")

    self.tv_lop.pack(side=tk.LEFT, fill="both", expand=True)
    self.tv_lop.bind("<<TreeviewSelect>>", self.on_select_lop)

    sb_lop = ttk.Scrollbar(f_lop, orient="vertical", command=self.tv_lop.yview)
    self.tv_lop.configure(yscrollcommand=sb_lop.set)
    sb_lop.pack(side=tk.RIGHT, fill="y")

    # Khung nhập liệu Lớp
    f_input_lop = tk.Frame(self.window, padx=10, pady=5)
    f_input_lop.pack(fill="x")

    tk.Label(f_input_lop, text="Mã Lớp:").grid(
        row=0, column=0, padx=5, pady=2, sticky="e"
    )
    self.txt_malop = tk.Entry(f_input_lop, width=15)
    self.txt_malop.grid(row=0, column=1, padx=5, pady=2)

    tk.Label(f_input_lop, text="Tên Lớp:").grid(
        row=0, column=2, padx=5, pady=2, sticky="e"
    )
    self.txt_tenlop = tk.Entry(f_input_lop, width=35)
    self.txt_tenlop.grid(row=0, column=3, padx=5, pady=2)

    tk.Label(f_input_lop, text="Khóa Học:").grid(
        row=0, column=4, padx=5, pady=2, sticky="e"
    )
    self.txt_khoahoc = tk.Entry(f_input_lop, width=15)
    self.txt_khoahoc.grid(row=0, column=5, padx=5, pady=2)

    # Nút bấm thao tác Lớp
    f_btn_lop = tk.Frame(self.window, pady=5)
    f_btn_lop.pack(fill="x", padx=10)

    self.btn_them_lop = tk.Button(
        f_btn_lop, text="➕ Thêm Lớp", width=12, command=self.btn_them_lop_click
    )
    self.btn_them_lop.pack(side=tk.LEFT, padx=3)
    self.btn_sua_lop = tk.Button(
        f_btn_lop, text="✏️ Sửa Lớp", width=12, command=self.btn_sua_lop_click
    )
    self.btn_sua_lop.pack(side=tk.LEFT, padx=3)
    self.btn_xoa_lop = tk.Button(
        f_btn_lop, text="🗑️ Xóa Lớp", width=12, command=self.btn_xoa_lop_click
    )
    self.btn_xoa_lop.pack(side=tk.LEFT, padx=3)

    # ------------------- PHẦN 2: QUẢN LÝ SINH VIÊN -------------------
    f_sv = tk.LabelFrame(
        self.window,
        text=" DANH SÁCH SINH VIÊN TRONG LỚP ",
        font=("Arial", 10, "bold"),
        fg="darkgreen",
        padx=10,
        pady=10,
    )
    f_sv.pack(fill="both", expand=True, padx=10, pady=5)

    # Bảng Sinh viên (Treeview)
    cols_sv = ("MASV", "HO", "TEN", "PHAI", "NGAYSINH", "DIACHI", "DANGHIHOC")
    self.tv_sv = ttk.Treeview(
        f_sv, columns=cols_sv, show="headings", height=8
    )
    self.tv_sv.heading("MASV", text="Mã SV")
    self.tv_sv.heading("HO", text="Họ")
    self.tv_sv.heading("TEN", text="Tên")
    self.tv_sv.heading("PHAI", text="Phái")
    self.tv_sv.heading("NGAYSINH", text="Ngày Sinh")
    self.tv_sv.heading("DIACHI", text="Địa Chỉ")
    self.tv_sv.heading("DANGHIHOC", text="Nghỉ Học")

    self.tv_sv.column("MASV", width=110, anchor="center")
    self.tv_sv.column("HO", width=180, anchor="w")
    self.tv_sv.column("TEN", width=80, anchor="w")
    self.tv_sv.column("PHAI", width=60, anchor="center")
    self.tv_sv.column("NGAYSINH", width=110, anchor="center")
    self.tv_sv.column("DIACHI", width=220, anchor="w")
    self.tv_sv.column("DANGHIHOC", width=80, anchor="center")

    self.tv_sv.pack(side=tk.LEFT, fill="both", expand=True)
    self.tv_sv.bind("<<TreeviewSelect>>", self.on_select_sv)

    sb_sv = ttk.Scrollbar(f_sv, orient="vertical", command=self.tv_sv.yview)
    self.tv_sv.configure(yscrollcommand=sb_sv.set)
    sb_sv.pack(side=tk.RIGHT, fill="y")

    # Khung nhập liệu Sinh viên
    f_input_sv = tk.Frame(self.window, padx=10, pady=5)
    f_input_sv.pack(fill="x")

    # Hàng 1 nhập liệu SV
    tk.Label(f_input_sv, text="Mã SV:").grid(
        row=0, column=0, padx=5, pady=3, sticky="e"
    )
    self.txt_masv = tk.Entry(f_input_sv, width=15)
    self.txt_masv.grid(row=0, column=1, padx=5, pady=3, sticky="w")

    tk.Label(f_input_sv, text="Họ:").grid(
        row=0, column=2, padx=5, pady=3, sticky="e"
    )
    self.txt_ho = tk.Entry(f_input_sv, width=22)
    self.txt_ho.grid(row=0, column=3, padx=5, pady=3, sticky="w")

    tk.Label(f_input_sv, text="Tên:").grid(
        row=0, column=4, padx=5, pady=3, sticky="e"
    )
    self.txt_ten = tk.Entry(f_input_sv, width=12)
    self.txt_ten.grid(row=0, column=5, padx=5, pady=3, sticky="w")

    # Hàng 2 nhập liệu SV (Giới tính, Ngày sinh, Địa chỉ, Nghỉ học)
    tk.Label(f_input_sv, text="Giới Tính:").grid(
        row=1, column=0, padx=5, pady=3, sticky="e"
    )
    self.cb_phai = ttk.Combobox(
        f_input_sv, values=["Nam", "Nữ"], state="readonly", width=12
    )
    self.cb_phai.set("Nam")
    self.cb_phai.grid(row=1, column=1, padx=5, pady=3, sticky="w")

    tk.Label(f_input_sv, text="Ngày Sinh (dd/mm/yyyy):").grid(
        row=1, column=2, padx=5, pady=3, sticky="e"
    )
    self.txt_ngaysinh = tk.Entry(f_input_sv, width=22)
    self.txt_ngaysinh.grid(row=1, column=3, padx=5, pady=3, sticky="w")

    tk.Label(f_input_sv, text="Địa Chỉ:").grid(
        row=1, column=4, padx=5, pady=3, sticky="e"
    )
    self.txt_diachi = tk.Entry(f_input_sv, width=22)
    self.txt_diachi.grid(row=1, column=5, padx=5, pady=3, sticky="w")

    self.var_danghihoc = tk.BooleanVar(value=False)
    self.chk_danghihoc = tk.Checkbutton(
        f_input_sv, text="Đã Nghỉ Học", variable=self.var_danghihoc
    )
    self.chk_danghihoc.grid(row=2, column=1, sticky="w", padx=5, pady=2)

    # Nút bấm thao tác Sinh viên
    f_btn_bottom = tk.Frame(self.window, pady=10)
    f_btn_bottom.pack(fill="x", padx=10)

    self.btn_them_sv = tk.Button(
        f_btn_bottom, text="➕ Thêm SV", width=12, command=self.btn_them_sv_click
    )
    self.btn_them_sv.pack(side=tk.LEFT, padx=3)
    self.btn_sua_sv = tk.Button(
        f_btn_bottom, text="✏️ Sửa SV", width=12, command=self.btn_sua_sv_click
    )
    self.btn_sua_sv.pack(side=tk.LEFT, padx=3)
    self.btn_xoa_sv = tk.Button(
        f_btn_bottom, text="🗑️ Xóa SV", width=12, command=self.btn_xoa_sv_click
    )
    self.btn_xoa_sv.pack(side=tk.LEFT, padx=3)

    tk.Label(f_btn_bottom, text=" | ").pack(side=tk.LEFT)

    self.btn_ghi = tk.Button(
        f_btn_bottom,
        text="💾 Ghi (Lưu)",
        width=12,
        bg="lightgreen",
        command=self.btn_ghi_click,
    )
    self.btn_ghi.pack(side=tk.LEFT, padx=5)
    self.btn_phuchoai = tk.Button(
        f_btn_bottom,
        text="↩️ Phục hồi",
        width=12,
        bg="lightyellow",
        command=self.btn_phuchoai_click,
    )
    self.btn_phuchoai.pack(side=tk.LEFT, padx=5)

    self.btn_thoat = tk.Button(
        f_btn_bottom,
        text="🚪 Thoát",
        width=12,
        bg="#f44336",
        fg="white",
        command=self.btn_thoat_click,
    )
    self.btn_thoat.pack(side=tk.LEFT, padx=5)

    self.set_editing_state(False)

  # ------------------- TẢI DỮ LIỆU TỪ SQL -------------------
  def load_ds_lop(self):
    for item in self.tv_lop.get_children():
      self.tv_lop.delete(item)

    try:
      cursor = self.conn.cursor()
      cursor.execute("EXEC dbo.SP_DS_LOP")
      rows = cursor.fetchall()
      for r in rows:
        malop = str(r[0]).strip() if r[0] is not None else ""
        tenlop = str(r[1]).strip() if r[1] is not None else ""
        khoahoc = str(r[2]).strip() if r[2] is not None else ""
        self.tv_lop.insert("", "end", values=(malop, tenlop, khoahoc))
      cursor.close()
    except Exception as e:
      messagebox.showerror("Lỗi CSDL", f"Không lấy được danh sách lớp:\n{e}")

  def load_ds_sv(self, malop):
    for item in self.tv_sv.get_children():
      self.tv_sv.delete(item)

    if not malop:
      return

    try:
      cursor = self.conn.cursor()
      cursor.execute("EXEC dbo.SP_DS_SV ?", (malop,))
      rows = cursor.fetchall()
      for r in rows:
        masv = str(r[0]).strip() if r[0] is not None else ""
        ho = str(r[1]).strip() if r[1] is not None else ""
        ten = str(r[2]).strip() if r[2] is not None else ""

        # r[4] là Phái (BIT): 1 = Nữ, 0 = Nam
        phai_bool = bool(r[4])
        phai_str = "Nữ" if phai_bool else "Nam"

        # r[5] là Ngày sinh (DATETIME)
        ngaysinh_val = r[5]
        if isinstance(ngaysinh_val, (datetime.date, datetime.datetime)):
          ngaysinh_str = ngaysinh_val.strftime("%d/%m/%Y")
        else:
          ngaysinh_str = str(ngaysinh_val).strip() if ngaysinh_val else ""

        diachi = str(r[6]).strip() if r[6] is not None else ""
        nghi_str = "Có" if bool(r[7]) else "Không"

        self.tv_sv.insert(
            "",
            "end",
            values=(
                masv,
                ho,
                ten,
                phai_str,
                ngaysinh_str,
                diachi,
                nghi_str,
            ),
        )
      cursor.close()
    except Exception as e:
      messagebox.showerror(
          "Lỗi CSDL", f"Không lấy được danh sách sinh viên:\n{e}"
      )

  # ------------------- SỰ KIỆN CHỌN BẢNG -------------------
  def on_select_lop(self, event):
    selected = self.tv_lop.selection()
    if not selected or self.action_state is not None:
      return
    item = self.tv_lop.item(selected)["values"]
    if item and len(item) >= 3:
      self.txt_malop.config(state="normal")
      self.txt_tenlop.config(state="normal")
      self.txt_khoahoc.config(state="normal")

      self.txt_malop.delete(0, tk.END)
      self.txt_malop.insert(0, str(item[0]))
      self.txt_tenlop.delete(0, tk.END)
      self.txt_tenlop.insert(0, str(item[1]))
      self.txt_khoahoc.delete(0, tk.END)
      self.txt_khoahoc.insert(0, str(item[2]))

      self.set_editing_state(False)

      # Load sinh viên của lớp đang chọn
      self.load_ds_sv(str(item[0]))

  def on_select_sv(self, event):
    selected = self.tv_sv.selection()
    if not selected or self.action_state is not None:
      return
    item = self.tv_sv.item(selected)["values"]
    if item and len(item) >= 7:
      self.txt_masv.config(state="normal")
      self.txt_ho.config(state="normal")
      self.txt_ten.config(state="normal")
      self.cb_phai.config(state="readonly")
      self.txt_ngaysinh.config(state="normal")
      self.txt_diachi.config(state="normal")

      self.txt_masv.delete(0, tk.END)
      self.txt_masv.insert(0, str(item[0]))
      self.txt_ho.delete(0, tk.END)
      self.txt_ho.insert(0, str(item[1]))
      self.txt_ten.delete(0, tk.END)
      self.txt_ten.insert(0, str(item[2]))

      # Gán Giới tính
      self.cb_phai.set(str(item[3]) if str(item[3]) in ["Nam", "Nữ"] else "Nam")

      # Gán Ngày sinh
      self.txt_ngaysinh.delete(0, tk.END)
      self.txt_ngaysinh.insert(0, str(item[4]))

      # Gán Địa chỉ
      self.txt_diachi.delete(0, tk.END)
      self.txt_diachi.insert(0, str(item[5]))

      # Gán Nghỉ học
      self.var_danghihoc.set(True if str(item[6]) == "Có" else False)

      self.set_editing_state(False)

  # ------------------- BẬT / TẮT TRẠNG THÁI KHÓA -------------------
  def set_editing_state(self, is_editing):
    state = "normal" if is_editing else "disabled"

    self.txt_malop.config(
        state="normal" if self.action_state == "THEM_LOP" else "disabled"
    )
    self.txt_tenlop.config(
        state="normal"
        if self.action_state in ["THEM_LOP", "SUA_LOP"]
        else "disabled"
    )
    self.txt_khoahoc.config(
        state="normal"
        if self.action_state in ["THEM_LOP", "SUA_LOP"]
        else "disabled"
    )

    self.txt_masv.config(
        state="normal" if self.action_state == "THEM_SV" else "disabled"
    )
    self.txt_ho.config(
        state="normal"
        if self.action_state in ["THEM_SV", "SUA_SV"]
        else "disabled"
    )
    self.txt_ten.config(
        state="normal"
        if self.action_state in ["THEM_SV", "SUA_SV"]
        else "disabled"
    )
    self.cb_phai.config(
        state="readonly"
        if self.action_state in ["THEM_SV", "SUA_SV"]
        else "disabled"
    )
    self.txt_ngaysinh.config(
        state="normal"
        if self.action_state in ["THEM_SV", "SUA_SV"]
        else "disabled"
    )
    self.txt_diachi.config(
        state="normal"
        if self.action_state in ["THEM_SV", "SUA_SV"]
        else "disabled"
    )
    self.chk_danghihoc.config(
        state="normal"
        if self.action_state in ["THEM_SV", "SUA_SV"]
        else "disabled"
    )

    self.btn_ghi.config(state=state)
    self.btn_phuchoai.config(state=state)
    self.btn_thoat.config(state="normal")

    btn_state = "disabled" if is_editing else "normal"
    self.btn_them_lop.config(state=btn_state)
    self.btn_sua_lop.config(state=btn_state)
    self.btn_xoa_lop.config(state=btn_state)
    self.btn_them_sv.config(state=btn_state)
    self.btn_sua_sv.config(state=btn_state)
    self.btn_xoa_sv.config(state=btn_state)

  # ------------------- XỬ LÝ NÚT BẤM -------------------
  def btn_them_lop_click(self):
    self.action_state = "THEM_LOP"
    self.txt_malop.config(state="normal")
    self.txt_tenlop.config(state="normal")
    self.txt_khoahoc.config(state="normal")

    self.txt_malop.delete(0, tk.END)
    self.txt_tenlop.delete(0, tk.END)
    self.txt_khoahoc.delete(0, tk.END)
    self.set_editing_state(True)
    self.txt_malop.focus()

  def btn_sua_lop_click(self):
    if not self.txt_malop.get().strip():
      messagebox.showwarning("Cảnh báo", "Vui lòng chọn một Lớp để sửa!")
      return
    self.action_state = "SUA_LOP"
    self.set_editing_state(True)
    self.txt_tenlop.focus()

  def btn_xoa_lop_click(self):
    malop = self.txt_malop.get().strip()
    if not malop:
      messagebox.showwarning("Cảnh báo", "Vui lòng chọn một Lớp để xóa!")
      return
    if messagebox.askyesno(
        "Xác nhận", f"Bạn có chắc muốn xóa Lớp '{malop}' không?"
    ):
      try:
        cursor = self.conn.cursor()
        cursor.execute("EXEC dbo.SP_XOA_LOP ?", (malop,))
        self.conn.commit()
        cursor.close()
        messagebox.showinfo("Thành công", "Đã xóa lớp thành công!")
        self.load_ds_lop()
      except Exception as e:
        messagebox.showerror("Lỗi", f"Không thể xóa lớp:\n{e}")

  def btn_them_sv_click(self):
    if not self.txt_malop.get().strip():
      messagebox.showwarning(
          "Cảnh báo", "Vui lòng chọn một Lớp trước khi thêm Sinh viên!"
      )
      return
    self.action_state = "THEM_SV"
    self.txt_masv.config(state="normal")
    self.txt_ho.config(state="normal")
    self.txt_ten.config(state="normal")
    self.cb_phai.config(state="readonly")
    self.txt_ngaysinh.config(state="normal")
    self.txt_diachi.config(state="normal")

    self.txt_masv.delete(0, tk.END)
    self.txt_ho.delete(0, tk.END)
    self.txt_ten.delete(0, tk.END)
    self.cb_phai.set("Nam")
    self.txt_ngaysinh.delete(0, tk.END)
    self.txt_diachi.delete(0, tk.END)
    self.var_danghihoc.set(False)

    self.set_editing_state(True)
    self.txt_masv.focus()

  def btn_sua_sv_click(self):
    if not self.txt_masv.get().strip():
      messagebox.showwarning("Cảnh báo", "Vui lòng chọn một Sinh viên để sửa!")
      return
    self.action_state = "SUA_SV"
    self.set_editing_state(True)
    self.txt_ho.focus()

  def btn_xoa_sv_click(self):
    masv = self.txt_masv.get().strip()
    if not masv:
      messagebox.showwarning("Cảnh báo", "Vui lòng chọn một Sinh viên để xóa!")
      return
    if messagebox.askyesno(
        "Xác nhận", f"Bạn có chắc muốn xóa Sinh viên '{masv}' không?"
    ):
      try:
        cursor = self.conn.cursor()
        cursor.execute("EXEC dbo.SP_XOA_SV ?", (masv,))
        self.conn.commit()
        cursor.close()
        messagebox.showinfo("Thành công", "Đã xóa sinh viên thành công!")
        self.load_ds_sv(self.txt_malop.get().strip())
      except Exception as e:
        messagebox.showerror("Lỗi", f"Không thể xóa sinh viên:\n{e}")

  def btn_phuchoai_click(self):
    self.action_state = None
    self.set_editing_state(False)

  def btn_thoat_click(self):
    if self.action_state is not None:
      ok = messagebox.askyesno(
          "Xác nhận thoát",
          "Dữ liệu đang nhập chưa được lưu. Bạn có chắc muốn thoát?",
      )
      if not ok:
        return
    self.window.destroy()

  # ------------------- THỰC THI GHI VÀO DATABASE -------------------
  def parse_date(self, date_str):
    date_str = date_str.strip()
    if not date_str:
      return None
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
      try:
        dt = datetime.datetime.strptime(date_str, fmt)
        return dt.strftime("%Y-%m-%d")
      except ValueError:
        pass
    return None

  def btn_ghi_click(self):
    try:
      cursor = self.conn.cursor()

      if self.action_state == "THEM_LOP":
        cursor.execute(
            "EXEC dbo.SP_THEM_LOP ?, ?, ?",
            (
                self.txt_malop.get().strip(),
                self.txt_tenlop.get().strip(),
                self.txt_khoahoc.get().strip(),
            ),
        )
        self.conn.commit()
        messagebox.showinfo("Thành công", "Thêm Lớp mới thành công!")
        self.load_ds_lop()

      elif self.action_state == "SUA_LOP":
        cursor.execute(
            "EXEC dbo.SP_SUA_LOP ?, ?, ?",
            (
                self.txt_malop.get().strip(),
                self.txt_tenlop.get().strip(),
                self.txt_khoahoc.get().strip(),
            ),
        )
        self.conn.commit()
        messagebox.showinfo("Thành công", "Cập nhật Lớp thành công!")
        self.load_ds_lop()

      elif self.action_state in ["THEM_SV", "SUA_SV"]:
        masv = self.txt_masv.get().strip()
        ho = self.txt_ho.get().strip()
        ten = self.txt_ten.get().strip()
        malop = self.txt_malop.get().strip()

        if not masv or not ho or not ten:
          messagebox.showwarning(
              "Thiếu thông tin",
              "Mã sinh viên, Họ và Tên không được để trống!",
          )
          return

        # RÀNG BUỘC CHỈ CHO PHÉP KÝ TỰ CHỮ (KHÔNG CHỨA CHỮ SỐ 0-9) Ở HỌ VÀ TÊN
        pattern_name = re.compile(r"^[^\d]+$")
        if not pattern_name.match(ho) or not pattern_name.match(ten):
          messagebox.showwarning(
              "Dữ liệu sai",
              "Họ và Tên chỉ được chứa các ký tự chữ cái, không được chứa chữ"
              " số (0-9)!",
          )
          return

        # Giới tính: Nữ -> 1 (True), Nam -> 0 (False)
        phai_val = True if self.cb_phai.get() == "Nữ" else False

        # Parse Ngày sinh
        raw_ns = self.txt_ngaysinh.get().strip()
        ngaysinh_db = self.parse_date(raw_ns)

        if raw_ns and not ngaysinh_db:
          messagebox.showwarning(
              "Định dạng ngày sai",
              "Vui lòng nhập Ngày sinh theo định dạng: dd/mm/yyyy (Ví dụ:"
              " 20/10/2003)",
          )
          return

        diachi = self.txt_diachi.get().strip()
        danghihoc = self.var_danghihoc.get()

        if self.action_state == "THEM_SV":
          cursor.execute(
              "EXEC dbo.SP_THEM_SV ?, ?, ?, ?, ?, ?, ?, ?, '123456'",
              (
                  masv,
                  ho,
                  ten,
                  malop,
                  phai_val,
                  ngaysinh_db,
                  diachi,
                  danghihoc,
              ),
          )
          self.conn.commit()
          messagebox.showinfo("Thành công", "Thêm Sinh viên mới thành công!")
        else:
          cursor.execute(
              "EXEC dbo.SP_SUA_SV ?, ?, ?, ?, ?, ?, ?, ?, '123456'",
              (
                  masv,
                  ho,
                  ten,
                  malop,
                  phai_val,
                  ngaysinh_db,
                  diachi,
                  danghihoc,
              ),
          )
          self.conn.commit()
          messagebox.showinfo("Thành công", "Cập nhật Sinh viên thành công!")

        self.load_ds_sv(malop)

      cursor.close()
      self.action_state = None
      self.set_editing_state(False)

    except Exception as e:
      self.conn.rollback()
      messagebox.showerror("Lỗi CSDL", f"Thao tác thất bại:\n{e}")