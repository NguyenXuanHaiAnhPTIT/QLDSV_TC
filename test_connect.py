import pyodbc
from cau_hinh import HTKN_SERVER, HTKN_DB, HTKN_USER, HTKN_PASS

def test_ket_noi():
    print(f"🔄 Đang kết nối tới Server: {HTKN_SERVER}...")
    
    # Chuỗi kết nối ODBC
    conn_str = (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={HTKN_SERVER};"
        f"DATABASE={HTKN_DB};"
        f"UID={HTKN_USER};"
        f"PWD={HTKN_PASS};"
        f"TrustServerCertificate=yes"
    )
    
    try:
        conn = pyodbc.connect(conn_str, timeout=5)
        print("🎉 KẾT NỐI THÀNH CÔNG THÀNH CÔNG RỒI EM NHÉ!")
        
        # Thử đọc danh sách Phân mảnh từ View V_DS_PHANMANH
        cursor = conn.cursor()
        cursor.execute("SELECT TENCN, TENSERVER FROM V_DS_PHANMANH")
        rows = cursor.fetchall()
        
        print("\n📋 Danh sách Phân mảnh đọc được từ CSDL:")
        for r in rows:
            print(f"   - Khoa/Site: {r.TENCN} ---> Server: {r.TENSERVER}")
            
        conn.close()
        
    except pyodbc.Error as e:
        print("\n❌ LỖI KẾT NỐI:")
        print(e)

if __name__ == "__main__":
    test_ket_noi()