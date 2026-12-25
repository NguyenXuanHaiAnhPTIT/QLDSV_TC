import tkinter as tk
from tkinter import messagebox, ttk


class FormMonHoc:

  def __init__(self, window, conn, user_info):
    self.window = window
    self.conn = conn
    self.user_info = user_info

    self.window.title("QUẢN LÝ DANH MỤC MÔN HỌC")
    self.window.geometry("860x520")
    self.window.resizable(False, False)

    # Trạng thái form: "XEM", "THEM", "SUA"
    self.mode = "XEM"

    self.setup_ui()
    self.load_data()
    self.set_state("XEM")
    self.window.protocol("WM_DELETE_WINDOW", self.action_thoat)

  def setup_ui(self):
    # Tiêu đề
    lbl_title = tk.Label(
        self.window,
        text="DANH MỤC MÔN HỌC",
        font=("Arial", 14, "bold"),
        fg="navy",
    )
    lbl_title.pack(pady=10)

    # 1. Bảng danh sách Môn học (Treeview)
    f_table = tk.Frame(self.window)
    f_table.pack(fill="both", expand=True, padx=15, pady=5)

    columns = ("MAMH", "TENMH", "SOTIET_LT", "SOTIET_TH")
    self.tree = ttk.Treeview(
        f_table, columns=columns, show="headings", height=8
    )

    self.tree.heading("MAMH", text="Mã Môn Học")
    self.tree.heading("TENMH", text="Tên Môn Học")
    self.tree.heading("SOTIET_LT", text="Số Tiết LT")
    self.tree.heading("SOTIET_TH", text="Số Tiết TH")

    self.tree.column("MAMH", width=120, anchor="center")
    self.tree.column("TENMH", width=380, anchor="w")
    self.tree.column("SOTIET_LT", width=110, anchor="center")
    self.tree.column("SOTIET_TH", width=110, anchor="center")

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
        text=" Thông tin môn học ",
        font=("Arial", 10, "bold"),
        padx=15,
        pady=10,
    )
    f_detail.pack(fill="x", padx=15, pady=5)

    # Dòng 1: Mã môn học & Tên môn học
    tk.Label(f_detail, text="Mã Môn Học:").grid(
        row=0, column=0, sticky="w", pady=5
    )
    self.entry_mamh = tk.Entry(f_detail, width=20)
    self.entry_mamh.grid(row=0, column=1, sticky="w", padx=5, pady=5)

    tk.Label(f_detail, text="Tên Môn Học:").grid(
        row=0, column=2, sticky="w", padx=(20, 0), pady=5
    )
    self.entry_tenmh = tk.Entry(f_detail, width=35)
    self.entry_tenmh.grid(row=0, column=3, sticky="w", padx=5, pady=5)

    # Dòng 2: Số tiết LT & Số tiết TH
    tk.Label(f_detail, text="Số Tiết LT:").grid(
        row=1, column=0, sticky="w", pady=5
    )
    self.entry_lt = tk.Entry(f_detail, width=20)
    self.entry_lt.grid(row=1, column=1, sticky="w", padx=5, pady=5)

    tk.Label(f_detail, text="Số Tiết TH:").grid(
        row=1, column=2, sticky="w", padx=(20, 0), pady=5
    )
    self.entry_th = tk.Entry(f_detail, width=20)
    self.entry_th.grid(row=1, column=3, sticky="w", padx=5, pady=5)

    # 3. Khung các nút chức năng
    f_action = tk.Frame(self.window)
    f_action.pack(pady=10)

    self.btn_them = tk.Button(
        f_action, text="➕ Thêm", width=10, command=self.action_them
    )
    self.btn_them.grid(row=0, column=0, padx=4)

    self.btn_sua = tk.Button(
        f_action, text="✏️ Sửa", width=10, command=self.action_sua
    )
    self.btn_sua.grid(row=0, column=1, padx=4)

    self.btn_xoa = tk.Button(
        f_action, text="🗑️ Xóa", width=10, command=self.action_xoa
    )
    self.btn_xoa.grid(row=0, column=2, padx=4)

    self.btn_ghi = tk.Button(
        f_action,
        text="💾 Ghi (Lưu)",
        width=11,
        bg="#4CAF50",
        fg="white",
        command=self.action_ghi,
    )
    self.btn_ghi.grid(row=0, column=3, padx=4)

    self.btn_huy = tk.Button(
        f_action, text="↩️ Phục hồi", width=10, command=self.action_huy
    )
    self.btn_huy.grid(row=0, column=4, padx=4)

    self.btn_lammoi = tk.Button(
        f_action, text="🔄 Làm mới", width=10, command=self.load_data
    )
    self.btn_lammoi.grid(row=0, column=5, padx=4)

    self.btn_thoat = tk.Button(
        f_action,
        text="🚪 Thoát",
        width=10,
        bg="#f44336",
        fg="white",
        command=self.action_thoat,
    )
    self.btn_thoat.grid(row=0, column=6, padx=4)

  # ------------------------------------------------------------------
  # TẢI DỮ LIỆU TỪ SQL SERVER
  # ------------------------------------------------------------------
  def load_data(self):
    for row in self.tree.get_children():
      self.tree.delete(row)

    try:
      cur = self.conn.cursor()
      cur.execute("EXEC dbo.SP_DS_MONHOC")
      rows = cur.fetchall()
      for r in rows:
        mamh = str(r[0]).strip() if r[0] is not None else ""
        tenmh = str(r[1]).strip() if r[1] is not None else ""
        st_lt = r[2] if r[2] is not None else 0
        st_th = r[3] if r[3] is not None else 0
        self.tree.insert("", "end", values=(mamh, tenmh, st_lt, st_th))
      cur.close()
    except Exception as e:
      messagebox.showerror(
          "Lỗi", f"Không thể tải danh sách môn học:\n{str(e)}"
      )

  # ------------------------------------------------------------------
  # QUẢN LÝ TRẠNG THÁI CÁC NÚT & ĐIỀU KHIỂN
  # ------------------------------------------------------------------
  def set_state(self, state):
    self.mode = state
    if state == "XEM":
      self.entry_mamh.config(state="disabled")
      self.entry_tenmh.config(state="disabled")
      self.entry_lt.config(state="disabled")
      self.entry_th.config(state="disabled")

      self.btn_them.config(state="normal")
      self.btn_sua.config(state="normal")
      self.btn_xoa.config(state="normal")
      self.btn_ghi.config(state="disabled")
      self.btn_huy.config(state="disabled")
      self.btn_lammoi.config(state="normal")
      self.btn_thoat.config(state="normal")
      self.tree.config(selectmode="browse")

    elif state in ("THEM", "SUA"):
      if state == "THEM":
        self.entry_mamh.config(state="normal")
        self.clear_entries()
      else:  # SUA
        self.entry_mamh.config(state="disabled")  # Không cho sửa Khóa chính

      self.entry_tenmh.config(state="normal")
      self.entry_lt.config(state="normal")
      self.entry_th.config(state="normal")

      self.btn_them.config(state="disabled")
      self.btn_sua.config(state="disabled")
      self.btn_xoa.config(state="disabled")
      self.btn_ghi.config(state="normal")
      self.btn_huy.config(state="normal")
      self.btn_lammoi.config(state="disabled")
      self.btn_thoat.config(state="normal")

  def clear_entries(self):
    self.entry_mamh.delete(0, tk.END)
    self.entry_tenmh.delete(0, tk.END)
    self.entry_lt.delete(0, tk.END)
    self.entry_th.delete(0, tk.END)

  def on_select(self, event):
    if self.mode != "XEM":
      return
    selected = self.tree.selection()
    if not selected:
      return
    item = self.tree.item(selected)
    vals = item["values"]

    self.entry_mamh.config(state="normal")
    self.entry_tenmh.config(state="normal")
    self.entry_lt.config(state="normal")
    self.entry_th.config(state="normal")

    self.clear_entries()
    if vals and len(vals) >= 4:
      self.entry_mamh.insert(0, vals[0])
      self.entry_tenmh.insert(0, vals[1])
      self.entry_lt.insert(0, vals[2])
      self.entry_th.insert(0, vals[3])

    self.entry_mamh.config(state="disabled")
    self.entry_tenmh.config(state="disabled")
    self.entry_lt.config(state="disabled")
    self.entry_th.config(state="disabled")

  # ------------------------------------------------------------------
  # XỬ LÝ CÁC NÚT BẤM
  # ------------------------------------------------------------------
  def action_them(self):
    self.set_state("THEM")
    self.entry_mamh.focus()

  def action_sua(self):
    selected = self.tree.selection()
    if not selected:
      messagebox.showwarning(
          "Cảnh báo", "Vui lòng chọn môn học cần chỉnh sửa!"
      )
      return
    self.set_state("SUA")
    self.entry_tenmh.focus()

  def action_huy(self):
    self.set_state("XEM")
    self.on_select(None)

  def action_thoat(self):
    if self.mode in ("THEM", "SUA"):
      ok = messagebox.askyesno(
          "Xác nhận thoát",
          "Dữ liệu đang nhập chưa được lưu. Bạn có chắc muốn thoát?",
      )
      if not ok:
        return
    self.window.destroy()

  def action_xoa(self):
    selected = self.tree.selection()
    if not selected:
      messagebox.showwarning("Cảnh báo", "Vui lòng chọn môn học cần xóa!")
      return

    vals = self.tree.item(selected)["values"]
    mamh = str(vals[0]).strip()
    tenmh = str(vals[1]).strip()

    ok = messagebox.askyesno(
        "Xác nhận xóa",
        f"Bạn có chắc chắn muốn xóa môn học [{tenmh}] ({mamh}) không?",
    )
    if not ok:
      return

    try:
      cur = self.conn.cursor()
      cur.execute("EXEC dbo.SP_XOA_MONHOC ?", (mamh,))
      self.conn.commit()
      cur.close()
      messagebox.showinfo("Thành công", f"Đã xóa thành công môn học {mamh}!")
      self.load_data()

      self.entry_mamh.config(state="normal")
      self.entry_tenmh.config(state="normal")
      self.entry_lt.config(state="normal")
      self.entry_th.config(state="normal")
      self.clear_entries()
      self.set_state("XEM")
    except Exception as e:
      self.conn.rollback()
      messagebox.showerror("Lỗi khi xóa", str(e))

  def action_ghi(self):
    mamh = self.entry_mamh.get().strip().upper()
    tenmh = self.entry_tenmh.get().strip()
    st_lt_str = self.entry_lt.get().strip()
    st_th_str = self.entry_th.get().strip()

    if not mamh or not tenmh:
      messagebox.showwarning(
          "Thiếu thông tin", "Mã môn học và tên môn học không được để trống!"
      )
      return

    try:
      st_lt = int(st_lt_str) if st_lt_str else 0
      st_th = int(st_th_str) if st_th_str else 0
      if st_lt < 0 or st_th < 0:
        raise ValueError
    except ValueError:
      messagebox.showwarning(
          "Dữ liệu sai",
          "Số tiết lý thuyết và thực hành phải là số nguyên không âm!",
      )
      return

    if (st_lt + st_th) <= 0:
      messagebox.showwarning(
          "Dữ liệu sai",
          "Tổng số tiết lý thuyết và thực hành phải lớn hơn 0!",
      )
      return

    try:
      cur = self.conn.cursor()
      if self.mode == "THEM":
        cur.execute(
            "EXEC dbo.SP_THEM_MONHOC ?, ?, ?, ?", (mamh, tenmh, st_lt, st_th)
        )
      elif self.mode == "SUA":
        cur.execute(
            "EXEC dbo.SP_SUA_MONHOC ?, ?, ?, ?", (mamh, tenmh, st_lt, st_th)
        )

      self.conn.commit()
      cur.close()

      messagebox.showinfo(
          "Thành công",
          "Thêm môn học thành công!"
          if self.mode == "THEM"
          else "Cập nhật thông tin môn học thành công!",
      )
      self.load_data()
      self.set_state("XEM")
    except Exception as e:
      self.conn.rollback()
      messagebox.showerror("Lỗi lưu dữ liệu", str(e))