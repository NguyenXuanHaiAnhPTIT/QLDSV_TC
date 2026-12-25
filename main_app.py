import tkinter as tk
from tkinter import messagebox, ttk
from database import lay_ket_noi

# Import các Form chức năng
from form_monhoc import FormMonHoc
from form_lop import FormLopSV
from form_dangky import FormDangKy
from form_nhapdiem import FormNhapDiem
from form_xemdiem import FormXemDiem
from form_taotaikhoan import FormTaoTaiKhoan
from form_donghocphi import FormDongHocPhi
from form_inan_khoa import FormInAnKhoa
from form_inhocphi import FormInHocPhi

try:
    from form_loptinchi import FormLopTinChi
except ImportError:
    FormLopTinChi = None


class MainApp:
    def __init__(self, conn, user_info, current_site, sites, password):
        self.conn = conn
        self.user_info = user_info
        self.current_site = current_site
        self.sites = sites
        self.password = password
        self.group = user_info.get("group", "")
        self.is_logout = False

    def run(self):
        self.root = tk.Tk()
        self.root.title(f"QLDSV_TC - {self.user_info.get('hoten', '')} ({self.group})")
        self.root.geometry("650x540")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.thoat_chuong_trinh)

        # Header thông tin người dùng
        hoten = self.user_info.get("hoten", "")
        username = self.user_info.get("username", "")
        header = f"👤 {hoten} ({username}) | Nhóm: {self.group} | Site: {self.current_site}"
        self.lbl_header = tk.Label(self.root, text=header, font=("Arial", 11, "bold"), fg="navy")
        self.lbl_header.pack(pady=12)

        # Thanh chuyển Khoa/Chi nhánh (Chỉ dành riêng cho nhóm PGV)
        if self.group == "PGV":
            f_site = tk.Frame(self.root)
            f_site.pack(pady=5)
            tk.Label(f_site, text="Chuyển Chi Nhánh:", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)
            self.cb_site = ttk.Combobox(f_site, values=list(self.sites.keys()), state="readonly", width=25)
            self.cb_site.set(self.current_site)
            self.cb_site.pack(side=tk.LEFT, padx=5)
            self.cb_site.bind("<<ComboboxSelected>>", self.on_change_site)

        # Khung chứa các nút chức năng theo Nhóm quyền
        f_menu = tk.LabelFrame(
            self.root, text=" CHỨC NĂNG HỆ THỐNG ", font=("Arial", 10, "bold"), padx=20, pady=15
        )
        f_menu.pack(fill="both", expand=True, padx=25, pady=10)

        if self.group in ["PGV", "KHOA"]:
            tk.Button(
                f_menu, text="📘 Quản Lý Môn Học", font=("Arial", 10), width=30, height=1,
                command=self.mo_form_monhoc
            ).pack(pady=5)

            tk.Button(
                f_menu, text="🏫 Quản Lý Lớp & Sinh Viên", font=("Arial", 10), width=30, height=1,
                command=self.mo_form_lop
            ).pack(pady=5)

            tk.Button(
                f_menu, text="📝 Mở Lớp Tín Chỉ", font=("Arial", 10), width=30, height=1,
                command=self.mo_form_loptinchi
            ).pack(pady=5)

            tk.Button(
                f_menu, text="📊 Nhập Điểm Môn Học", font=("Arial", 10), width=30, height=1,
                command=self.mo_form_nhapdiem
            ).pack(pady=5)

            tk.Button(
                f_menu, text="🖨️ In Ấn & Báo Cáo", font=("Arial", 10), width=30, height=1,
                command=self.mo_form_inan_khoa
            ).pack(pady=5)

            tk.Button(
                f_menu, text="🔑 Tạo Tài Khoản", font=("Arial", 10), width=30, height=1,
                command=self.mo_form_taotaikhoan
            ).pack(pady=5)

        elif self.group == "PKT":
            tk.Button(
                f_menu, text="💵 Đóng Học Phí Sinh Viên", font=("Arial", 10), width=30, height=1,
                command=self.mo_form_donghocphi
            ).pack(pady=6)

            tk.Button(
                f_menu, text="🖨️ In Danh Sách Đóng Học Phí", font=("Arial", 10), width=30, height=1,
                command=self.mo_form_inhocphi
            ).pack(pady=6)

            tk.Button(
                f_menu, text="🔑 Tạo Tài Khoản", font=("Arial", 10), width=30, height=1,
                command=self.mo_form_taotaikhoan
            ).pack(pady=6)

        elif self.group == "SV":
            tk.Button(
                f_menu, text="✍️ Đăng Ký Lớp Tín Chỉ", font=("Arial", 10), width=30, height=1,
                command=self.mo_form_dangky
            ).pack(pady=6)

            tk.Button(
                f_menu, text="📜 Xem Bảng Điểm Cá Nhân", font=("Arial", 10), width=30, height=1,
                command=self.mo_form_xemdiem
            ).pack(pady=6)

        # Khung nút Đăng xuất & Thoát (hiển thị cho mọi nhóm quyền)
        f_bottom = tk.Frame(self.root, pady=10)
        f_bottom.pack(fill="x", padx=25)

        tk.Button(
            f_bottom, text="🚪 Đăng Xuất (Đổi Tài Khoản)", font=("Arial", 10, "bold"),
            bg="#FF9800", fg="white", width=25, command=self.dang_xuat
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            f_bottom, text="❌ Thoát", font=("Arial", 10),
            width=12, command=self.thoat_chuong_trinh
        ).pack(side=tk.RIGHT, padx=5)

        self.root.mainloop()

    def thong_bao_chua_cai_dat(self, ten_chuc_nang):
        messagebox.showinfo("Thông báo", f"Chức năng [{ten_chuc_nang}] đang được phát triển!")

    # ------------------------------------------------------------------
    # ĐĂNG XUẤT / THOÁT CHƯƠNG TRÌNH
    # ------------------------------------------------------------------
    def dang_xuat(self):
        if messagebox.askyesno("Đăng xuất", "Bạn có muốn đăng xuất để đổi tài khoản khác không?"):
            self.is_logout = True
            try:
                self.conn.close()
            except Exception:
                pass
            self.root.destroy()

    def thoat_chuong_trinh(self):
        self.is_logout = False
        try:
            self.conn.close()
        except Exception:
            pass
        self.root.destroy()

    # ------------------------------------------------------------------
    # CÁC HÀM MỞ FORM CHỨC NĂNG (MỞ BẰNG CỬA SỔ CON TOPLEVEL)
    # ------------------------------------------------------------------
    def mo_form_monhoc(self):
        try:
            win = tk.Toplevel(self.root)
            win.grab_set()
            FormMonHoc(win, self.conn, self.user_info)
        except Exception as e:
            messagebox.showerror("Lỗi mở Form Môn Học", f"Không thể mở Form Môn Học:\n{e}")

    def mo_form_lop(self):
        try:
            win = tk.Toplevel(self.root)
            win.grab_set()
            FormLopSV(win, self.conn, self.user_info)
        except Exception as e:
            messagebox.showerror("Lỗi mở Form Lớp", f"Không thể mở Form Lớp & Sinh Viên:\n{e}")

    def mo_form_loptinchi(self):
        if FormLopTinChi is None:
            self.thong_bao_chua_cai_dat("Mở Lớp Tín Chỉ")
            return
        try:
            win = tk.Toplevel(self.root)
            win.grab_set()
            FormLopTinChi(win, self.conn, self.user_info)
        except Exception as e:
            messagebox.showerror("Lỗi mở Form Lớp Tín Chỉ", f"Không thể mở Form Lớp Tín Chỉ:\n{e}")

    def mo_form_nhapdiem(self):
        try:
            win = tk.Toplevel(self.root)
            win.grab_set()
            FormNhapDiem(win, self.conn, self.user_info)
        except Exception as e:
            messagebox.showerror("Lỗi mở Form Nhập Điểm", f"Không thể mở Form Nhập Điểm:\n{e}")

    def mo_form_inan_khoa(self):
        try:
            win = tk.Toplevel(self.root)
            win.grab_set()
            FormInAnKhoa(win, self.conn, self.user_info)
        except Exception as e:
            messagebox.showerror("Lỗi mở Form In Ấn", f"Không thể mở Form In Ấn:\n{e}")

    def mo_form_taotaikhoan(self):
        try:
            win = tk.Toplevel(self.root)
            win.grab_set()
            FormTaoTaiKhoan(win, self.conn, self.user_info)
        except Exception as e:
            messagebox.showerror("Lỗi mở Form Tạo Tài Khoản", f"Không thể mở Form Tạo Tài Khoản:\n{e}")

    def mo_form_donghocphi(self):
        try:
            win = tk.Toplevel(self.root)
            win.grab_set()
            FormDongHocPhi(win, self.conn, self.user_info)
        except Exception as e:
            messagebox.showerror("Lỗi mở Form Đóng Học Phí", f"Không thể mở Form Đóng Học Phí:\n{e}")

    def mo_form_inhocphi(self):
        try:
            win = tk.Toplevel(self.root)
            win.grab_set()
            FormInHocPhi(win, self.conn, self.user_info)
        except Exception as e:
            messagebox.showerror("Lỗi mở Form In Học Phí", f"Không thể mở Form In Học Phí:\n{e}")

    def mo_form_dangky(self):
        try:
            win = tk.Toplevel(self.root)
            win.grab_set()
            FormDangKy(win, self.conn, self.user_info)
        except Exception as e:
            messagebox.showerror("Lỗi mở Form Đăng Ký", f"Không thể mở Form Đăng Ký:\n{e}")

    def mo_form_xemdiem(self):
        try:
            win = tk.Toplevel(self.root)
            win.grab_set()
            FormXemDiem(win, self.conn, self.user_info)
        except Exception as e:
            messagebox.showerror("Lỗi mở Form Xem Điểm", f"Không thể mở Form Xem Điểm:\n{e}")

    # ------------------------------------------------------------------
    # CHUYỂN KHOA / CHI NHÁNH (DÀNH CHO PGV)
    # ------------------------------------------------------------------
    def on_change_site(self, event):
        new_site = self.cb_site.get()
        if new_site == self.current_site:
            return
        new_server = self.sites[new_site]

        login_user = self.user_info.get("login_name", self.user_info.get("username", ""))

        new_conn, _, msg = lay_ket_noi(new_server, "QLDSV_TC", login_user, self.password)
        if not new_conn:
            messagebox.showerror("Lỗi", f"Không kết nối được {new_site}:\n{msg}")
            self.cb_site.set(self.current_site)
            return

        self.conn.close()
        self.conn = new_conn
        self.current_site = new_site

        hoten = self.user_info.get("hoten", "")
        username = self.user_info.get("username", "")
        self.lbl_header.config(text=f"👤 {hoten} ({username}) | Nhóm: {self.group} | Site: {self.current_site}")
        messagebox.showinfo("Thành công", f"Đã chuyển sang: {new_site}")