# giao_dien_dang_nhap.py - GIAO DIỆN ĐĂNG NHẬP (FILE CHẠY CHÍNH)
import tkinter as tk
from tkinter import messagebox
from cau_hinh import *
from database import lay_ket_noi, lay_danh_sach_phan_manh
from xu_ly_login import thuc_thi_dang_nhap_gv, thuc_thi_dang_nhap_sv, kiem_tra_quyen_site
from main_app import MainApp

class FormDangNhap:
    def __init__(self, root):
        self.root = root
        root.title("ĐĂNG NHẬP HỆ THỐNG - QLDSV_TC")
        root.geometry("400x320")

        try:
            self.sites = lay_danh_sach_phan_manh()
        except Exception as e:
            messagebox.showerror("Lỗi kết nối", f"Không tải được danh sách phân mảnh:\n{e}")
            root.destroy()
            return

        tk.Label(root, text="Chọn Chi Nhánh / Khoa:").pack(pady=(15, 2))
        
        danh_sach_site = list(self.sites.keys()) if self.sites else []
        
        # 1. Đặt giá trị mặc định ban đầu là chuỗi rỗng "" (ĐỂ TRỐNG)
        self.site_var = tk.StringVar(value="")
        
        # 2. Tạo Menu thả xuống: Ban đầu để trống, khi chọn mới hiển thị tên Chi nhánh
        self.opt_site = tk.OptionMenu(root, self.site_var, *danh_sach_site)
        self.opt_site.config(width=22)
        self.opt_site.pack()

        self.is_sv = tk.BooleanVar()
        tk.Checkbutton(root, text="Đăng nhập là Sinh viên", variable=self.is_sv).pack(pady=5)

        tk.Label(root, text="Tài khoản / Mã SV:").pack(pady=(5, 2))
        self.e_user = tk.Entry(root, width=30)
        self.e_user.pack()

        tk.Label(root, text="Mật khẩu:").pack(pady=(5, 2))
        self.e_pass = tk.Entry(root, width=30, show="*")
        self.e_pass.pack()

        tk.Button(root, text="ĐĂNG NHẬP", command=self.handle_login, bg="#007acc", fg="white", font=("Arial", 10, "bold")).pack(pady=15)

    def handle_login(self):
        site = self.site_var.get()
        
        # 3. Kiểm tra bắt buộc: Nếu ô vẫn đang để trống ("") thì chặn và báo lỗi
        if not site or site not in self.sites:
            messagebox.showerror("Thông báo", "Vui lòng chọn Chi Nhánh / Khoa!")
            return

        server = self.sites[site]
        db = DB_BY_SITE.get(site, DEFAULT_DB)
        user, pwd = self.e_user.get().strip(), self.e_pass.get()

        if not user or not pwd:
            messagebox.showerror("Thông báo", "Vui lòng nhập đầy đủ tài khoản và mật khẩu!")
            return

        sv = self.is_sv.get()
        conn, _, msg = lay_ket_noi(server, db, SV_USER if sv else user, SV_PASS if sv else pwd)
        if not conn:
            messagebox.showerror("Lỗi Đăng Nhập", msg)
            return

        try:
            info = thuc_thi_dang_nhap_sv(conn, user, pwd) if sv else thuc_thi_dang_nhap_gv(conn, user)
            if not info:
                messagebox.showerror("Lỗi", "Không tìm thấy thông tin phân quyền tài khoản!")
                conn.close()
                return

            ok, why = kiem_tra_quyen_site(info["group"], site, PKT_SITE)
            if not ok:
                messagebox.showerror("Cảnh báo Quyền", why)
                conn.close()
                return

        except Exception as e:
            conn.close()
            messagebox.showerror("Lỗi Thực Thi", str(e))
            return

        self.root.destroy()
        MainApp(conn, info, site, self.sites, pwd).run()

if __name__ == "__main__":
    r = tk.Tk()
    FormDangNhap(r)
    r.mainloop()
