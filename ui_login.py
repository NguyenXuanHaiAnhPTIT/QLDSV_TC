
import tkinter as tk
from tkinter import messagebox, ttk
from cau_hinh import HTKN_DB, HTKN_PASS, HTKN_USER
from database import lay_danh_sach_phan_manh, lay_ket_noi
from main_app import MainApp
from xu_ly_login import (
    kiem_tra_quyen_site,
    thuc_thi_dang_nhap_gv,
    thuc_thi_dang_nhap_sv,
)


class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ĐĂNG NHẬP HỆ THỐNG - QLDSV_TC")
        self.root.geometry("460x390")
        self.root.resizable(False, False)

        # Lưu kết quả đăng nhập để truyền ra ngoài vòng lặp chính
        self.login_data = None

        # 1. Lấy danh sách phân mảnh (Khoa) từ View
        try:
            self.sites = lay_danh_sach_phan_manh()
        except Exception as e:
            messagebox.showerror(
                "Lỗi CSDL", f"Không thể lấy danh sách Phân mảnh:\n{str(e)}"
            )
            self.sites = {}

        self.setup_ui()

    def setup_ui(self):
        lbl_title = tk.Label(
            self.root,
            text="ĐĂNG NHẬP HỆ THỐNG",
            font=("Arial", 14, "bold"),
            fg="navy",
        )
        lbl_title.pack(pady=15)

        f_form = tk.Frame(self.root, padx=20, pady=5)
        f_form.pack(fill="both", expand=True)

        # 1. Combobox chọn Chi nhánh / Khoa
        tk.Label(
            f_form, text="Chi Nhánh / Khoa:", font=("Arial", 10, "bold")
        ).grid(row=0, column=0, sticky="w", pady=8)
        self.cb_site = ttk.Combobox(
            f_form,
            values=list(self.sites.keys()),
            state="readonly",
            width=25,
            font=("Arial", 10),
        )
        if self.sites:
            self.cb_site.current(0)
        self.cb_site.grid(row=0, column=1, sticky="w", padx=10, pady=8)

        # 2. Radiobutton chọn Cán bộ / Sinh viên
        tk.Label(f_form, text="Đối tượng:", font=("Arial", 10, "bold")).grid(
            row=1, column=0, sticky="w", pady=8
        )
        self.var_role = tk.StringVar(value="CANBO")
        f_radio = tk.Frame(f_form)
        rb_cb = tk.Radiobutton(
            f_radio,
            text="Giảng viên / PGV",
            variable=self.var_role,
            value="CANBO",
            command=self.on_role_change,
        )
        rb_sv = tk.Radiobutton(
            f_radio,
            text="Sinh viên",
            variable=self.var_role,
            value="SV",
            command=self.on_role_change,
        )
        rb_cb.pack(side="left")
        rb_sv.pack(side="left", padx=10)
        f_radio.grid(row=1, column=1, sticky="w", padx=10, pady=8)

        # 3. Entry Tên đăng nhập / Mã SV
        self.lbl_user = tk.Label(
            f_form, text="Tên Đăng Nhập:", font=("Arial", 10, "bold")
        )
        self.lbl_user.grid(row=2, column=0, sticky="w", pady=8)
        self.entry_user = tk.Entry(f_form, width=27, font=("Arial", 10))
        self.entry_user.grid(row=2, column=1, sticky="w", padx=10, pady=8)
        self.entry_user.focus()

        # 4. Entry Mật khẩu
        tk.Label(f_form, text="Mật Khẩu:", font=("Arial", 10, "bold")).grid(
            row=3, column=0, sticky="w", pady=8
        )
        self.entry_pass = tk.Entry(
            f_form, width=27, show="*", font=("Arial", 10)
        )
        self.entry_pass.grid(row=3, column=1, sticky="w", padx=10, pady=8)

        # Nút bấm Đăng nhập & Thoát
        f_btn = tk.Frame(self.root)
        f_btn.pack(pady=15)

        btn_login = tk.Button(
            f_btn,
            text="Đăng Nhập",
            width=12,
            font=("Arial", 10, "bold"),
            bg="#1E88E5",
            fg="white",
            command=self.xy_ly_dang_nhap,
        )
        btn_login.pack(side="left", padx=10)

        btn_exit = tk.Button(
            f_btn,
            text="Thoát",
            width=12,
            font=("Arial", 10),
            command=self.root.destroy,
        )
        btn_exit.pack(side="left", padx=10)

        self.root.bind("<Return>", lambda e: self.xy_ly_dang_nhap())

    def on_role_change(self):
        if self.var_role.get() == "SV":
            self.lbl_user.config(text="Mã Sinh Viên:")
        else:
            self.lbl_user.config(text="Tên Đăng Nhập:")

    def xy_ly_dang_nhap(self):
        site_name = self.cb_site.get()
        if not site_name:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn Chi nhánh / Khoa!")
            return

        server_name = self.sites.get(site_name, "")
        username = self.entry_user.get().strip()
        password = self.entry_pass.get()
        is_sv = self.var_role.get() == "SV"

        if not username:
            messagebox.showwarning(
                "Thiếu thông tin", "Vui lòng nhập Tên đăng nhập / Mã sinh viên!"
            )
            return

        # Bước 1: Kết nối SQL Server
        if not is_sv:
            conn, code, msg = lay_ket_noi(
                server_name, HTKN_DB, username, password
            )
        else:
            conn, code, msg = lay_ket_noi(
                server_name, HTKN_DB, HTKN_USER, HTKN_PASS
            )

        if not conn:
            messagebox.showerror("Lỗi Kết Nối", f"Không thể kết nối:\n{msg}")
            return

        # Bước 2: Lấy thông tin tài khoản
        if not is_sv:
            user_info = thuc_thi_dang_nhap_gv(conn, username)
        else:
            user_info = thuc_thi_dang_nhap_sv(conn, username, password)

        if not user_info:
            conn.close()
            messagebox.showerror(
                "Lỗi Đăng Nhập",
                "Tài khoản/Mật khẩu không chính xác hoặc không có quyền truy cập!",
            )
            return

        # Bước 3: Kiểm tra ràng buộc site (PKT chỉ được vào site Học phí)
        pkt_site_key = next(
            (s for s in self.sites.keys() if "HOCPHI" in s.upper() or "PKT" in s.upper()),
            site_name,
        )
        ok_site, msg_site = kiem_tra_quyen_site(
            user_info["group"], site_name, pkt_site_key
        )
        if not ok_site:
            conn.close()
            messagebox.showerror("Truy Cập Bị Chặn", msg_site)
            return

        # Bước 4: Lưu thông tin và đóng cửa sổ Login để mở MainApp
        self.login_data = {
            "conn": conn,
            "user_info": user_info,
            "current_site": site_name,
            "sites": self.sites,
            "password": password,
        }
        self.root.destroy()


if __name__ == "__main__":
    while True:
        root = tk.Tk()
        login_app = LoginApp(root)
        root.mainloop()

        # Nếu bấm Thoát hoặc dấu X ở màn hình Login -> dừng hẳn chương trình
        if not login_app.login_data:
            break

        # Mở màn hình chính (chỉ có 1 cửa sổ tk.Tk() duy nhất tại một thời điểm)
        main_app = MainApp(**login_app.login_data)
        main_app.run()

        # Nếu không phải bấm nút Đăng Xuất (tức bấm Thoát / dấu X) -> dừng hẳn chương trình
        if not getattr(main_app, "is_logout", False):
            break