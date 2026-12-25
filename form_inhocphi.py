import html
import os
import tempfile
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk


def doc_so_thanh_chu(so: int) -> str:
    """Chuyển số nguyên thành chữ tiếng Việt (đọc tiền tệ)."""
    if so == 0:
        return "Không đồng"

    chu_so = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]
    don_vi = ["", " nghìn", " triệu", " tỷ", " nghìn tỷ", " triệu tỷ"]

    def doc_ba_so(ba_so: int, day_du: bool) -> str:
        tram = ba_so // 100
        chuc = (ba_so % 100) // 10
        donvi = ba_so % 10
        kq = ""

        if tram > 0 or day_du:
            kq += chu_so[tram] + " trăm"
            if chuc == 0 and donvi > 0:
                kq += " linh"

        if chuc > 1:
            kq += " " + chu_so[chuc] + " mươi"
            if donvi == 1:
                kq += " mốt"
            elif donvi == 5:
                kq += " lăm"
            elif donvi > 0:
                kq += " " + chu_so[donvi]
        elif chuc == 1:
            kq += " mười"
            if donvi == 5:
                kq += " lăm"
            elif donvi > 0:
                kq += " " + chu_so[donvi]
        elif donvi > 0:
            kq += " " + chu_so[donvi]

        return kq.strip()

    nhom = []
    temp = abs(int(so))
    while temp > 0:
        nhom.append(temp % 1000)
        temp //= 1000

    ket_qua = []
    for i in range(len(nhom) - 1, -1, -1):
        if nhom[i] != 0:
            day_du = i < len(nhom) - 1
            ket_qua.append(doc_ba_so(nhom[i], day_du) + don_vi[i])

    chuoi = " ".join(ket_qua).strip()
    chuoi = chuoi[0].upper() + chuoi[1:] + " đồng"
    return chuoi


class FormInHocPhi:
    def __init__(self, window, conn, user_info):
        self.window = window
        self.conn = conn
        self.user_info = user_info

        self.ds_lop = []      # [(malop, tenlop, makhoa), ...]
        self.report_data = None

        self.window.title("IN DANH SÁCH ĐÓNG HỌC PHÍ (PKT)")
        self.window.geometry("950x660")
        self.window.resizable(True, True)

        self.setup_ui()
        self.load_ds_lop()

    def setup_ui(self):
        tk.Label(
            self.window,
            text="IN DANH SÁCH SINH VIÊN ĐÓNG HỌC PHÍ",
            font=("Arial", 14, "bold"),
            fg="navy",
        ).pack(pady=8)

        # Khung điều kiện lọc
        f_filter = tk.LabelFrame(
            self.window, text=" Điều kiện lọc ", font=("Arial", 10, "bold"), padx=10, pady=8
        )
        f_filter.pack(fill="x", padx=15, pady=4)

        tk.Label(f_filter, text="Chọn Lớp:").pack(side=tk.LEFT, padx=4)
        self.cb_lop = ttk.Combobox(f_filter, state="readonly", width=26)
        self.cb_lop.pack(side=tk.LEFT, padx=4)
        self.cb_lop.bind("<<ComboboxSelected>>", self.on_select_lop)

        tk.Label(f_filter, text="Mã Lớp:").pack(side=tk.LEFT, padx=4)
        self.txt_malop = tk.Entry(f_filter, width=13)
        self.txt_malop.pack(side=tk.LEFT, padx=4)

        tk.Label(f_filter, text="Niên Khóa:").pack(side=tk.LEFT, padx=4)
        self.txt_nk = tk.Entry(f_filter, width=11)
        self.txt_nk.insert(0, "2021-2022")
        self.txt_nk.pack(side=tk.LEFT, padx=4)

        tk.Label(f_filter, text="HK:").pack(side=tk.LEFT, padx=4)
        self.cb_hk = ttk.Combobox(f_filter, values=["1", "2", "3", "4"], state="readonly", width=4)
        self.cb_hk.set("1")
        self.cb_hk.pack(side=tk.LEFT, padx=4)

        tk.Button(
            f_filter, text="🔍 Xem Báo Cáo", bg="#2196F3", fg="white", font=("Arial", 9, "bold"),
            command=self.xem_bao_cao
        ).pack(side=tk.LEFT, padx=8)

        tk.Button(
            f_filter, text="🖨️ In / Xuất PDF", bg="#4CAF50", fg="white", font=("Arial", 9, "bold"),
            command=self.in_bao_cao
        ).pack(side=tk.LEFT, padx=4)

        # Tiêu đề báo cáo xem trước
        self.lbl_header = tk.Label(
            self.window, text="", font=("Arial", 10, "bold"), fg="navy", justify="center"
        )
        self.lbl_header.pack(pady=4)

        # Bảng dữ liệu
        f_tbl = tk.Frame(self.window, padx=15)
        f_tbl.pack(fill="both", expand=True, pady=4)

        cols = ("STT", "HOTEN", "HOCPHI", "DADONG")
        self.tv = ttk.Treeview(f_tbl, columns=cols, show="headings")
        self.tv.heading("STT", text="STT")
        self.tv.heading("HOTEN", text="Họ và tên")
        self.tv.heading("HOCPHI", text="Học phí")
        self.tv.heading("DADONG", text="Số tiền đã đóng")

        self.tv.column("STT", width=70, anchor="center")
        self.tv.column("HOTEN", width=320, anchor="w")
        self.tv.column("HOCPHI", width=200, anchor="e")
        self.tv.column("DADONG", width=200, anchor="e")

        sb = ttk.Scrollbar(f_tbl, orient="vertical", command=self.tv.yview)
        self.tv.configure(yscrollcommand=sb.set)
        self.tv.pack(side=tk.LEFT, fill="both", expand=True)
        sb.pack(side=tk.RIGHT, fill="y")

        # Chân trang tổng kết
        f_bot = tk.Frame(self.window, padx=15, pady=8)
        f_bot.pack(fill="x")

        self.lbl_footer = tk.Label(
            self.bot if hasattr(self, "bot") else f_bot,
            text="", font=("Arial", 10, "bold"), fg="darkgreen", justify="left"
        )
        self.lbl_footer.pack(side=tk.LEFT)

        tk.Button(f_bot, text="Thoát", width=12, command=self.window.destroy).pack(side=tk.RIGHT)

    def load_ds_lop(self):
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_IN_DS_LOP_HOCPHI")
            self.ds_lop = [
                (str(r[0]).strip(), str(r[1]).strip(), str(r[2]).strip())
                for r in cur.fetchall()
            ]
            vals = [f"{l[0]} - {l[1]} ({l[2]})" for l in self.ds_lop]
            self.cb_lop["values"] = vals
            if vals:
                self.cb_lop.current(0)
                self.on_select_lop(None)
        except Exception as e:
            messagebox.showerror("Lỗi tải danh sách lớp", str(e))
        finally:
            if cur is not None:
                cur.close()

    def on_select_lop(self, event):
        idx = self.cb_lop.current()
        if 0 <= idx < len(self.ds_lop):
            self.txt_malop.delete(0, tk.END)
            self.txt_malop.insert(0, self.ds_lop[idx][0])

    def xem_bao_cao(self):
        malop = self.txt_malop.get().strip()
        nk = self.txt_nk.get().strip()
        hk = int(self.cb_hk.get())

        if not malop or not nk:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Mã lớp và Niên khóa!")
            return

        for item in self.tv.get_children():
            self.tv.delete(item)
        self.report_data = None

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_IN_DS_DONGHOCPHI ?, ?, ?", (malop, nk, hk))
            rows = cur.fetchall()
            if not rows:
                messagebox.showinfo("Thông báo", "Lớp này chưa có sinh viên đang học!")
                return

            tenkhoa = str(rows[0][0]).strip()
            malop_db = str(rows[0][1]).strip()

            tong_dadong = 0
            out_rows = []
            for idx, r in enumerate(rows, 1):
                hoten = str(r[2]).strip()
                hp = int(r[3] or 0)
                dadong = int(r[4] or 0)
                tong_dadong += dadong

                row_fmt = (idx, hoten, f"{hp:,}", f"{dadong:,}")
                out_rows.append(row_fmt)
                self.tv.insert("", "end", values=row_fmt)

            tien_chu = doc_so_thanh_chu(tong_dadong)
            self.lbl_header.config(
                text=(
                    f"DANH SÁCH SINH VIÊN ĐÓNG HỌC PHÍ\n"
                    f"MÃ LỚP: {malop_db}   |   KHOA: {tenkhoa}   |   Niên khóa: {nk} – HK: {hk}"
                )
            )
            self.lbl_footer.config(
                text=(
                    f"Tổng số sinh viên: {len(out_rows)}\n"
                    f"Tổng số tiền đã đóng: {tong_dadong:,} ({tien_chu})"
                )
            )

            self.report_data = {
                "malop": malop_db,
                "tenkhoa": tenkhoa,
                "nk": nk,
                "hk": hk,
                "rows": out_rows,
                "tong_sv": len(out_rows),
                "tong_tien": f"{tong_dadong:,}",
                "tien_chu": tien_chu,
            }
        except Exception as e:
            messagebox.showerror("Lỗi tải báo cáo", str(e))
        finally:
            if cur is not None:
                cur.close()

    def in_bao_cao(self):
        if not self.report_data:
            messagebox.showwarning("Chưa có dữ liệu", "Vui lòng bấm 'Xem Báo Cáo' trước khi in!")
            return

        d = self.report_data
        trs_html = ""
        for r in d["rows"]:
            trs_html += (
                f"<tr>"
                f"<td style='text-align:center'>{r[0]}</td>"
                f"<td>{html.escape(str(r[1]))}</td>"
                f"<td style='text-align:right'>{r[2]}</td>"
                f"<td style='text-align:right'>{r[3]}</td>"
                f"</tr>"
            )

        html_content = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Danh sách sinh viên đóng học phí</title>
<style>
  body {{ font-family: 'Times New Roman', Arial, sans-serif; margin: 35px; color: #000; }}
  .header {{ text-align: center; margin-bottom: 18px; }}
  .header h2 {{ margin: 0 0 8px 0; font-size: 20px; }}
  .sub {{ font-size: 16px; font-weight: bold; margin: 4px 0; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 15px; }}
  th, td {{ border: 1px solid #333; padding: 7px 10px; }}
  th {{ background-color: #f0f0f0; text-align: center; font-weight: bold; }}
  .foot {{ margin-top: 14px; font-size: 15px; font-weight: bold; line-height: 1.7; }}
  .no-print {{ margin-bottom: 15px; text-align: right; }}
  @media print {{ .no-print {{ display: none; }} }}
</style>
</head>
<body>
  <div class="no-print">
    <button onclick="window.print()" style="padding:8px 16px;font-size:14px;cursor:pointer;">🖨️ In / Lưu PDF</button>
  </div>
  <div class="header">
    <h2>DANH SÁCH SINH VIÊN ĐÓNG HỌC PHÍ</h2>
    <div class="sub">MÃ LỚP: {html.escape(d["malop"])}</div>
    <div class="sub">KHOA: {html.escape(d["tenkhoa"])}</div>
    <div class="sub">Niên khóa: {html.escape(d["nk"])} &nbsp;&nbsp; Học kỳ: {d["hk"]}</div>
  </div>
  <table>
    <thead>
      <tr>
        <th style="width:60px;">STT</th>
        <th>Họ và tên</th>
        <th style="width:180px;">Học phí</th>
        <th style="width:180px;">Số tiền đã đóng</th>
      </tr>
    </thead>
    <tbody>{trs_html}</tbody>
  </table>
  <div class="foot">
    <div>Tổng số sinh viên: {d["tong_sv"]}</div>
    <div>Tổng số tiền đã đóng: {d["tong_tien"]} (<i>{html.escape(d["tien_chu"])}</i>)</div>
  </div>
</body>
</html>"""

        fd, path = tempfile.mkstemp(prefix="in_hocphi_", suffix=".html")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(html_content)
        webbrowser.open(f"file://{path}")