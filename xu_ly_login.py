from database import lay_ket_noi

# -----------------------------------------------------------------
# CÁC HÀM BỔ TRỢ GỌI STORED PROCEDURE & KIỂM TRA QUYỀN
# -----------------------------------------------------------------
def thuc_thi_dang_nhap_gv(conn, username):
    """Gọi SP_DANGNHAP lấy thông tin USERNAME, HOTEN, TENNHOM cho Giảng viên/Cán bộ"""
    cur = conn.cursor()
    try:
        cur.execute("EXEC SP_DANGNHAP ?", username)
        row = cur.fetchone()
        if not row:
            return None
        return {
            "login_name": username,  # Tên Login kết nối SQL Server (VD: PGV1)
            "username": row[0],      # Mã GV (VD: GV01)
            "hoten": row[1],
            "group": str(row[2]).strip().upper()
        }
    finally:
        cur.close()

def thuc_thi_dang_nhap_sv(conn, masv, pwd):
    """Gọi SP_DANGNHAP_SV kiểm tra Mã SV và Mật khẩu"""
    cur = conn.cursor()
    try:
        cur.execute("EXEC SP_DANGNHAP_SV ?, ?", masv, pwd)
        row = cur.fetchone()
        if not row:
            return None
        return {
            "login_name": masv,
            "username": row[0],
            "hoten": row[1],
            "group": "SV"
        }
    finally:
        cur.close()

def kiem_tra_quyen_site(group, site_name, pkt_site="Site Học Phí"):
    """Ràng buộc vị trí đăng nhập theo Nhóm quyền"""
    if group == "PKT" and site_name != pkt_site:
        return False, f"Tài khoản PKT chỉ được truy cập vào {pkt_site}."
    if group in ["PGV", "KHOA"] and site_name == pkt_site:
        return False, f"Tài khoản {group} không được truy cập vào {pkt_site}."
    return True, ""


# -----------------------------------------------------------------
# HÀM XỬ LÝ ĐĂNG NHẬP CHÍNH (GỌI TỪ UI_LOGIN.PY)
# -----------------------------------------------------------------
def dang_nhap_he_thong(server, site_name, username, password, role):
    """
    Xử lý đăng nhập phân loại cho Giảng viên/Cán bộ và Sinh viên
    Return: (conn, user_info, message)
    """
    username = username.strip()
    password = password.strip()

    if not username or not password:
        return None, None, "Vui lòng nhập đầy đủ Tài khoản và Mật khẩu!"

    # =============================================================
    # TRƯỜNG HỢP 1: ĐĂNG NHẬP CHO SINH VIÊN
    # =============================================================
    if role == "Sinh viên":
        # 1. Dùng Login chung SV_LOGIN kết nối tới SQL Server
        conn, _, msg = lay_ket_noi(server, "QLDSV_TC", "SV_LOGIN", "123")
        if not conn:
            return None, None, f"Lỗi kết nối Server qua SV_LOGIN:\n{msg}"

        # 2. Gọi SP_DANGNHAP_SV kiểm tra Mã SV & Mật khẩu cá nhân
        try:
            user_info = thuc_thi_dang_nhap_sv(conn, username, password)
            if not user_info:
                conn.close()
                return None, None, "Mã sinh viên hoặc Mật khẩu không chính xác!"
            
            return conn, user_info, "OK"
        except Exception as e:
            conn.close()
            return None, None, f"Lỗi thực thi SP_DANGNHAP_SV:\n{e}"

    # =============================================================
    # TRƯỜNG HỢP 2: ĐĂNG NHẬP CHO GIẢNG VIÊN / PGV / PKT
    # =============================================================
    else:
        # 1. Kết nối SQL Server bằng Login Name và Password nhập từ màn hình
        conn, _, msg = lay_ket_noi(server, "QLDSV_TC", username, password)
        if not conn:
            return None, None, f"Đăng nhập SQL Server thất bại:\n{msg}"

        # 2. Gọi SP_DANGNHAP lấy thông tin Nhóm quyền và Họ tên
        try:
            user_info = thuc_thi_dang_nhap_gv(conn, username)
            if not user_info:
                conn.close()
                return None, None, "Không lấy được thông tin người dùng từ CSDL!"

            # 3. Kiểm tra ràng buộc Site (PKT chỉ vào Site HOCPHI, PGV/KHOA không vào HOCPHI)
            hop_le, msg_site = kiem_tra_quyen_site(user_info["group"], site_name)
            if not hop_le:
                conn.close()
                return None, None, msg_site

            return conn, user_info, "OK"

        except Exception as e:
            conn.close()
            return None, None, f"Lỗi thực thi SP_DANGNHAP:\n{e}"