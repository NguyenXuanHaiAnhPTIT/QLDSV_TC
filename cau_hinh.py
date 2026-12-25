# Cấu hình Server chứa V_DS_PHANMANH
HTKN_SERVER = r"localhost"  # Thay bằng tên Server chứa view phân mảnh của bạn
HTKN_DB     = "QLDSV_TC"
HTKN_USER   = "HTKN"
HTKN_PASS   = "1234"

# 2. Login dùng chung cho Sinh viên tra cứu
SV_USER     = "SV_LOGIN"
SV_LOGIN    = "SV_LOGIN"
SV_PASS     = "1234"

# Cấu hình Database theo Site
DB_BY_SITE = {"HOCPHI": "QLDSV_TC"}             # Đổi tên DB nếu Site HOCPHI khác [1]
DEFAULT_DB = "QLDSV_TC"
PKT_SITE   = "HOCPHI"