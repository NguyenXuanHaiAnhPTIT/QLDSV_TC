import tkinter as tk
from tkinter import messagebox, ttk


class FormTaoTaiKhoan:
    def __init__(self, window, conn, user_info):
        self.window = window
        self.conn = conn
        self.user_info = user_info
        self.group = str(user_info.get("group", "")).strip().upper()

        self.ds_giangvien = []  # [(magv, hoten), ...]

        self.window.title("TẠO TÀI KHOẢN ĐĂNG NHẬP")
        self.window.geometry("540x390")
        self.window.resizable(False, False)

        self.setup_ui()
        self.load_giangvien()

    def setup_ui(self):
        tk.Label(
            self.window,
            text="TẠO TÀI KHOẢN HỆ THỐNG",
            font=("Arial", 14, "bold"),
            fg="navy",
        ).pack(pady=12)

        f_form = tk.LabelFrame(
            self.window,
            text=" Thông tin tài khoản mới ",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=12,
        )
        f_form.pack(fill="both", expand=True, padx=20, pady=5)

        # 1. Chọn Giảng viên (chỉ dùng hỗ trợ điền nhanh MAGV cho PGV / KHOA)
        tk.Label(f_form, text="Chọn Giảng Viên:").grid(row=0, column=0, padx=6, pady=7, sticky="e")
        self.cb_giangvien = ttk.Combobox(f_form, state="readonly", width=34)
        self.cb_giangvien.grid(row=0, column=1, padx=6, pady=7, sticky="w")
        self.cb_giangvien.bind("<<ComboboxSelected>>", self.on_select_giangvien)

        # 2. Mã người dùng (User trong DB - trùng MAGV đối với PGV/KHOA)
        tk.Label(f_form, text="Mã User (MAGV / Mã NV):").grid(row=1, column=0, padx=6, pady=7, sticky="e")
        self.txt_username = tk.Entry(f_form, width=37)
        self.txt_username.grid(row=1, column=1, padx=6, pady=7, sticky="w")

        # 3. Tên đăng nhập SQL Server (Login Name)
        tk.Label(f_form, text="Tên Đăng Nhập (Login):").grid(row=2, column=0, padx=6, pady=7, sticky="e")
        self.txt_lgname = tk.Entry(f_form, width=37)
        self.txt_lgname.grid(row=2, column=1, padx=6, pady=7, sticky="w")

        # 4. Mật khẩu
        tk.Label(f_form, text="Mật Khẩu:").grid(row=3, column=0, padx=6, pady=7, sticky="e")
        self.txt_pass = tk.Entry(f_form, width=37, show="*")
        self.txt_pass.grid(row=3, column=1, padx=6, pady=7, sticky="w")

        # 5. Xác nhận mật khẩu
        tk.Label(f_form, text="Nhập Lại Mật Khẩu:").grid(row=4, column=0, padx=6, pady=7, sticky="e")
        self.txt_repass = tk.Entry(f_form, width=37, show="*")
        self.txt_repass.grid(row=4, column=1, padx=6, pady=7, sticky="w")

        # 6. Nhóm quyền được phép tạo theo phân quyền người đăng nhập
        tk.Label(f_form, text="Nhóm Quyền:").grid(row=5, column=0, padx=6, pady=7, sticky="e")
        if self.group == "PGV":
            roles = ["PGV", "KHOA"]
        elif self.group == "KHOA":
            roles = ["KHOA"]
        elif self.group == "PKT":
            roles = ["PKT"]
        else:
            roles = []

        self.cb_role = ttk.Combobox(f_form, values=roles, state="readonly", width=20)
        if roles:
            self.cb_role.current(0)
        self.cb_role.grid(row=5, column=1, padx=6, pady=7, sticky="w")

        # Nếu là PKT (Site HOCPHI) thì không có bảng GIANGVIEN -> khóa combobox GV
        if self.group == "PKT":
            self.cb_giangvien.set("-- Nhập trực tiếp Mã NV bên dưới --")
            self.cb_giangvien.config(state="disabled")

        # Ghi chú nhỏ
        tk.Label(
            self.window,
            text="Lưu ý: Với PGV/KHOA, Mã User nên trùng MAGV để hiển thị đúng họ tên khi đăng nhập.",
            font=("Arial", 8, "italic"),
            fg="gray30",
        ).pack(pady=(2, 6))

        # Nút bấm
        f_btn = tk.Frame(self.window)
        f_btn.pack(pady=8)

        tk.Button(
            f_btn,
            text="🔑 Tạo Tài Khoản",
            width=18,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.tao_tai_khoan,
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            f_btn,
            text="Thoát",
            width=12,
            command=self.window.destroy,
        ).pack(side=tk.LEFT, padx=10)

    def load_giangvien(self):
        if self.group == "PKT":
            return

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_DS_GIANGVIEN")
            rows = cur.fetchall()

            self.ds_giangvien = []
            display_list = []
            for r in rows:
                magv = str(r).strip() if r is not None else ""
                hoten = str(r[4]).strip() if len(r) > 1 and r[4] is not None else ""
                self.ds_giangvien.append((magv, hoten))
                display_list.append(f"{magv} - {hoten}" if hoten else magv)

            self.cb_giangvien["values"] = display_list
            if display_list:
                self.cb_giangvien.current(0)
                self.on_select_giangvien(None)
        except Exception:
            # Trường hợp đang ở Site 3 (HOCPHI) không có SP_DS_GIANGVIEN thì cho nhập tay
            self.cb_giangvien.set("-- Nhập trực tiếp Mã User bên dưới --")
            self.cb_giangvien.config(state="disabled")
        finally:
            if cur is not None:
                cur.close()

    def on_select_giangvien(self, event):
        idx = self.cb_giangvien.current()
        if 0 <= idx < len(self.ds_giangvien):
            magv = self.ds_giangvien[idx]
            self.txt_username.delete(0, tk.END)
            self.txt_username.insert(0, magv)

    def tao_tai_khoan(self):
        username = self.txt_username.get().strip()
        lgname = self.txt_lgname.get().strip()
        password = self.txt_pass.get()
        repass = self.txt_repass.get()
        rolename = self.cb_role.get().strip()

        if not username or not lgname or not password or not rolename:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ Tên đăng nhập, Mã User, Mật khẩu và Nhóm quyền!")
            return

        if " " in lgname or " " in username:
            messagebox.showwarning("Dữ liệu không hợp lệ", "Tên đăng nhập và Mã User không được chứa khoảng trắng!")
            return

        if password != repass:
            messagebox.showwarning("Sai mật khẩu", "Mật khẩu nhập lại không khớp!")
            return

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute(
                "EXEC dbo.SP_TAOTAIKHOAN ?, ?, ?, ?",
                (lgname, password, username, rolename),
            )
            self.conn.commit()
            messagebox.showinfo(
                "Thành công",
                f"Đã tạo tài khoản [{lgname}] (User: {username}, Nhóm: {rolename}) thành công!",
            )
            self.txt_lgname.delete(0, tk.END)
            self.txt_pass.delete(0, tk.END)
            self.txt_repass.delete(0, tk.END)
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Lỗi tạo tài khoản", str(e))
        finally:
            if cur is not None:
                cur.close()