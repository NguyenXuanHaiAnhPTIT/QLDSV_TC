import pyodbc
from cau_hinh import HTKN_SERVER, HTKN_DB, HTKN_USER, HTKN_PASS

DRIVER = "ODBC Driver 17 for SQL Server"

def lay_ket_noi(server, database, user, pwd, timeout=5):
    cs = (f"DRIVER={{{DRIVER}}};SERVER={server};DATABASE={database};"
          f"UID={user};PWD={pwd};TrustServerCertificate=yes")
    try:
        return pyodbc.connect(cs, timeout=timeout), None, ""
    except pyodbc.Error as e:
        m = str(e)
        if "28000" in m or "18456" in m:
            return None, "AUTH", "Sai tài khoản hoặc mật khẩu!"
        return None, "NETWORK", "Không kết nối được tới site: " + m

def lay_danh_sach_phan_manh():
    """Lấy danh sách các phân mảnh (Khoa) từ View V_DS_PHANMANH"""
    conn, _, msg = lay_ket_noi(HTKN_SERVER, HTKN_DB, HTKN_USER, HTKN_PASS)
    if not conn:
        raise RuntimeError(msg)
    try:
        cur = conn.cursor()
        cur.execute("SELECT TENCN, TENSERVER FROM V_DS_PHANMANH")
        return {r.TENCN: r.TENSERVER for r in cur.fetchall()}
    finally:
        conn.close()
        # --- BỔ SUNG HÀM NÀY VÀO CUỐI FILE DATABASE.PY ---
def xac_thuc_dang_nhap(conn, username, is_sinhvien=False, password_sv=""):
  """Xác thực người dùng qua Stored Procedure SP_DANGNHAP / SP_DANGNHAP_SV"""
  try:
    cur = conn.cursor()
    if not is_sinhvien:
      # Dành cho Giảng viên / PGV / PKT
      cur.execute("EXEC dbo.SP_DANGNHAP ?", username)
      row = cur.fetchone()
      if row:
        user_info = {
            "username": str(row[0]).strip() if row[0] else username,
            "hoten": str(row[1]).strip() if row[1] else "",
            "group": str(row[2]).strip() if row[2] else "",
            "login_name": username,
        }
        cur.close()
        return user_info, True, "Đăng nhập thành công!"
      cur.close()
      return None, False, "Tài khoản không tồn tại hoặc không có quyền!"
    else:
      # Dành cho Sinh viên
      cur.execute("EXEC dbo.SP_DANGNHAP_SV ?, ?", username, password_sv)
      row = cur.fetchone()
      if row:
        user_info = {
            "username": username,
            "hoten": str(row[0]).strip() if row[0] else "",
            "group": "SV",
            "login_name": username,
        }
        cur.close()
        return user_info, True, "Đăng nhập thành công!"
      cur.close()
      return None, False, "Mã sinh viên hoặc mật khẩu không chính xác!"
  except Exception as e:
    return None, False, f"Lỗi xác thực: {str(e)}"