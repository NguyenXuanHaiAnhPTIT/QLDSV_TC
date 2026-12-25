import html
import os
import tempfile
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk


class FormInAnKhoa:
    def __init__(self, window, conn, user_info):
        self.window = window
        self.conn = conn
        self.user_info = user_info

        self.ds_monhoc = []   # [(mamh, tenmh), ...]
        self.ds_sv = []       # [(masv, hoten, malop), ...]
        self.ds_lop = []      # [(malop, tenlop), ...]
        self.report_cache = {}

        self.window.title("IN ẤN & BÁO CÁO (PGV / KHOA)")
        self.window.geometry("1040x700")
        self.window.resizable(True, True)

        self.setup_ui()
        self.load_danh_muc()

    def setup_ui(self):
        tk.Label(
            self.window,
            text="BÁO CÁO & IN ẤN ĐÀO TẠO",
            font=("Arial", 14, "bold"),
            fg="navy",
        ).pack(pady=8)

        self.nb = ttk.Notebook(self.window)
        self.nb.pack(fill="both", expand=True, padx=12, pady=5)

        self.tab1 = tk.Frame(self.nb, padx=10, pady=8)
        self.tab2 = tk.Frame(self.nb, padx=10, pady=8)
        self.tab3 = tk.Frame(self.nb, padx=10, pady=8)
        self.tab4 = tk.Frame(self.nb, padx=10, pady=8)
        self.tab5 = tk.Frame(self.nb, padx=10, pady=8)

        self.nb.add(self.tab1, text="1. DS Lớp Tín Chỉ")
        self.nb.add(self.tab2, text="2. DS SV Đăng Ký LTC")
        self.nb.add(self.tab3, text="3. Bảng Điểm Môn Học")
        self.nb.add(self.tab4, text="4. Phiếu Điểm SV")
        self.nb.add(self.tab5, text="5. Bảng Điểm Tổng Kết")

        self._build_tab1()
        self._build_tab2()
        self._build_tab3()
        self._build_tab4()
        self._build_tab5()

        f_bot = tk.Frame(self.window, pady=6)
        f_bot.pack(fill="x", padx=12)
        tk.Button(
            f_bot,
            text="Thoát",
            width=12,
            command=self.window.destroy,
        ).pack(side=tk.RIGHT)

    # ------------------------------------------------------------------
    # TẢI DỮ LIỆU COMBOBOX (MÔN HỌC, SINH VIÊN, LỚP)
    # ------------------------------------------------------------------
    def load_danh_muc(self):
        cur = None
        try:
            cur = self.conn.cursor()

            # 1. Môn học
            cur.execute("EXEC dbo.SP_IN_DS_MONHOC")
            self.ds_monhoc = [
                (str(r[0]).strip(), str(r[1]).strip()) for r in cur.fetchall()
            ]
            mh_vals = [f"{m[0]} - {m[1]}" for m in self.ds_monhoc]
            self.t2_cb_mh["values"] = mh_vals
            self.t3_cb_mh["values"] = mh_vals
            if mh_vals:
                self.t2_cb_mh.current(0)
                self.t3_cb_mh.current(0)

            # 2. Sinh viên đang học thuộc khoa hiện tại
            cur.execute("EXEC dbo.SP_IN_DS_SV_DANGHOC")
            self.ds_sv = [
                (str(r[0]).strip(), str(r[1]).strip(), str(r[2]).strip())
                for r in cur.fetchall()
            ]
            sv_vals = [f"{s[0]} - {s[1]} ({s[2]})" for s in self.ds_sv]
            self.t4_cb_sv["values"] = sv_vals
            if sv_vals:
                self.t4_cb_sv.current(0)
                self.t4_on_select_sv(None)

            # 3. Lớp thuộc khoa hiện tại
            cur.execute("EXEC dbo.SP_DS_LOP")
            self.ds_lop = [
                (str(r[0]).strip(), str(r[1]).strip())
                for r in cur.fetchall()
            ]
            lop_vals = [f"{l[0]} - {l[1]}" for l in self.ds_lop]
            self.t5_cb_lop["values"] = lop_vals
            if lop_vals:
                self.t5_cb_lop.current(0)
        except Exception as e:
            messagebox.showerror("Lỗi tải danh mục", str(e))
        finally:
            if cur is not None:
                cur.close()

    # ------------------------------------------------------------------
    # HÀM DÙNG CHUNG: TẠO KHUNG XEM BÁO CÁO & XUẤT HTML IN
    # ------------------------------------------------------------------
    def _create_preview_area(self, parent, report_key):
        f_head = tk.Frame(parent, pady=4)
        f_head.pack(fill="x")
        lbl_info = tk.Label(
            f_head, text="", font=("Arial", 10, "bold"), fg="navy", justify="center"
        )
        lbl_info.pack()

        f_tbl = tk.Frame(parent)
        f_tbl.pack(fill="both", expand=True, pady=4)

        tv = ttk.Treeview(f_tbl, show="headings")
        sb_y = ttk.Scrollbar(f_tbl, orient="vertical", command=tv.yview)
        sb_x = ttk.Scrollbar(f_tbl, orient="horizontal", command=tv.xview)
        tv.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)

        tv.grid(row=0, column=0, sticky="nsew")
        sb_y.grid(row=0, column=1, sticky="ns")
        sb_x.grid(row=1, column=0, sticky="ew")
        f_tbl.rowconfigure(0, weight=1)
        f_tbl.columnconfigure(0, weight=1)

        lbl_foot = tk.Label(
            parent, text="", font=("Arial", 10, "bold"), fg="darkgreen", anchor="w"
        )
        lbl_foot.pack(fill="x", pady=4)

        self.report_cache[report_key] = None
        return lbl_info, tv, lbl_foot

    def _render_table(self, report_key, lbl_info, tv, lbl_foot, title, subtitles, columns, rows, footers, col_widths=None):
        sub_display = [s for s in subtitles if s]
        lbl_info.config(text=f"{title}\n" + " | ".join(sub_display))
        lbl_foot.config(text="   |   ".join(footers))

        for item in tv.get_children():
            tv.delete(item)

        tv["columns"] = columns
        for idx, col in enumerate(columns):
            tv.heading(col, text=col)
            w = 130
            if col_widths and idx < len(col_widths):
                w = col_widths[idx]
            anchor = "center" if idx == 0 else "w"
            tv.column(col, width=w, minwidth=70, anchor=anchor)

        for r in rows:
            tv.insert("", "end", values=r)

        self.report_cache[report_key] = {
            "title": title,
            "subtitles": sub_display,
            "columns": columns,
            "rows": rows,
            "footers": footers,
        }

    def _print_html(self, report_key):
        data = self.report_cache.get(report_key)
        if not data:
            messagebox.showwarning("Chưa có dữ liệu", "Vui lòng bấm 'Xem Báo Cáo' trước khi in!")
            return

        title_esc = html.escape(data["title"])
        subs_html = "".join(
            f"<div class='sub'>{html.escape(s)}</div>" for s in data["subtitles"]
        )
        ths_html = "".join(f"<th>{html.escape(str(c))}</th>" for c in data["columns"])
        trs_html = ""
        for row in data["rows"]:
            tds = "".join(f"<td>{html.escape(str(cell))}</td>" for cell in row)
            trs_html += f"<tr>{tds}</tr>"
        foots_html = "".join(
            f"<div class='foot'>{html.escape(f)}</div>" for f in data["footers"]
        )

        html_content = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>{title_esc}</title>
<style>
  body {{ font-family: 'Times New Roman', Arial, sans-serif; margin: 30px; color: #000; }}
  .header {{ text-align: center; margin-bottom: 18px; }}
  .header h2 {{ margin: 0 0 8px 0; font-size: 20px; text-transform: uppercase; }}
  .sub {{ font-size: 15px; font-weight: bold; margin: 3px 0; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 14px; }}
  th, td {{ border: 1px solid #333; padding: 6px 8px; text-align: left; }}
  th {{ background-color: #f0f0f0; text-align: center; font-weight: bold; }}
  td:first-child {{ text-align: center; }}
  .foot {{ margin-top: 12px; font-size: 15px; font-weight: bold; }}
  .no-print {{ margin-bottom: 15px; text-align: right; }}
  @media print {{ .no-print {{ display: none; }} }}
</style>
</head>
<body>
  <div class="no-print">
    <button onclick="window.print()" style="padding:8px 16px;font-size:14px;cursor:pointer;">🖨️ In / Lưu PDF</button>
  </div>
  <div class="header">
    <h2>{title_esc}</h2>
    {subs_html}
  </div>
  <table>
    <thead><tr>{ths_html}</tr></thead>
    <tbody>{trs_html}</tbody>
  </table>
  {foots_html}
</body>
</html>"""

        fd, path = tempfile.mkstemp(prefix=f"{report_key}_", suffix=".html")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(html_content)
        webbrowser.open(f"file://{path}")

    # ------------------------------------------------------------------
    # TAB 1: DANH SÁCH LỚP TÍN CHỈ
    # ------------------------------------------------------------------
    def _build_tab1(self):
        f = tk.Frame(self.tab1, pady=5)
        f.pack(fill="x")
        tk.Label(f, text="Niên Khóa:").pack(side=tk.LEFT, padx=4)
        self.t1_nk = tk.Entry(f, width=12)
        self.t1_nk.insert(0, "2021-2022")
        self.t1_nk.pack(side=tk.LEFT, padx=4)

        tk.Label(f, text="Học Kỳ:").pack(side=tk.LEFT, padx=4)
        self.t1_hk = ttk.Combobox(f, values=["1", "2", "3", "4"], state="readonly", width=5)
        self.t1_hk.set("1")
        self.t1_hk.pack(side=tk.LEFT, padx=4)

        tk.Button(
            f, text="🔍 Xem Báo Cáo", bg="#2196F3", fg="white", font=("Arial", 9, "bold"),
            command=self.xem_tab1
        ).pack(side=tk.LEFT, padx=10)
        tk.Button(
            f, text="🖨️ In / Xuất PDF", bg="#4CAF50", fg="white", font=("Arial", 9, "bold"),
            command=lambda: self._print_html("tab1")
        ).pack(side=tk.LEFT, padx=4)

        self.t1_lbl, self.t1_tv, self.t1_foot = self._create_preview_area(self.tab1, "tab1")

    def xem_tab1(self):
        nk = self.t1_nk.get().strip()
        hk = int(self.t1_hk.get())
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_IN_DS_LOPTINCHI ?, ?", (nk, hk))
            rows = cur.fetchall()
            if not rows:
                messagebox.showinfo("Thông báo", "Không có lớp tín chỉ nào đã mở trong kỳ này!")
                return

            tenkhoa = str(rows[0][0]).strip()
            out_rows = []
            for idx, r in enumerate(rows, 1):
                out_rows.append((
                    idx,
                    str(r[1]).strip(),
                    str(r[2]).strip(),
                    str(r[3]).strip(),
                    str(r[4]).strip(),
                    str(r[5]).strip(),
                ))

            self._render_table(
                "tab1", self.t1_lbl, self.t1_tv, self.t1_foot,
                "DANH SÁCH LỚP TÍN CHỈ",
                [f"KHOA {tenkhoa}", f"Niên khóa: {nk}   Học kỳ: {hk}"],
                ["STT", "Tên môn học", "Nhóm", "Họ tên GV giảng", "Số SV tối thiểu", "Số SV đã đăng ký"],
                out_rows,
                [f"Số lượng lớp đã mở: {len(out_rows)}"],
                [60, 260, 80, 220, 140, 150],
            )
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))
        finally:
            if cur is not None:
                cur.close()

    # ------------------------------------------------------------------
    # TAB 2: DANH SÁCH SINH VIÊN ĐĂNG KÝ LỚP TÍN CHỈ
    # ------------------------------------------------------------------
    def _build_tab2(self):
        f = tk.Frame(self.tab2, pady=5)
        f.pack(fill="x")
        tk.Label(f, text="Niên Khóa:").pack(side=tk.LEFT, padx=4)
        self.t2_nk = tk.Entry(f, width=11)
        self.t2_nk.insert(0, "2021-2022")
        self.t2_nk.pack(side=tk.LEFT, padx=4)

        tk.Label(f, text="HK:").pack(side=tk.LEFT, padx=4)
        self.t2_hk = ttk.Combobox(f, values=["1", "2", "3", "4"], state="readonly", width=4)
        self.t2_hk.set("1")
        self.t2_hk.pack(side=tk.LEFT, padx=4)

        tk.Label(f, text="Môn Học:").pack(side=tk.LEFT, padx=4)
        self.t2_cb_mh = ttk.Combobox(f, state="readonly", width=30)
        self.t2_cb_mh.pack(side=tk.LEFT, padx=4)

        tk.Label(f, text="Nhóm:").pack(side=tk.LEFT, padx=4)
        self.t2_nhom = tk.Entry(f, width=5)
        self.t2_nhom.insert(0, "1")
        self.t2_nhom.pack(side=tk.LEFT, padx=4)

        tk.Button(
            f, text="🔍 Xem", bg="#2196F3", fg="white", font=("Arial", 9, "bold"),
            command=self.xem_tab2
        ).pack(side=tk.LEFT, padx=8)
        tk.Button(
            f, text="🖨️ In / PDF", bg="#4CAF50", fg="white", font=("Arial", 9, "bold"),
            command=lambda: self._print_html("tab2")
        ).pack(side=tk.LEFT, padx=4)

        self.t2_lbl, self.t2_tv, self.t2_foot = self._create_preview_area(self.tab2, "tab2")

    def xem_tab2(self):
        idx_mh = self.t2_cb_mh.current()
        if idx_mh < 0:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn Môn học!")
            return
        mamh = self.ds_monhoc[idx_mh][0]
        nk = self.t2_nk.get().strip()
        hk = int(self.t2_hk.get())
        try:
            nhom = int(self.t2_nhom.get().strip())
        except ValueError:
            messagebox.showwarning("Sai dữ liệu", "Nhóm phải là số nguyên!")
            return

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_IN_DS_SV_DANGKY_LTC ?, ?, ?, ?", (nk, hk, mamh, nhom))
            rows = cur.fetchall()
            if not rows:
                messagebox.showinfo("Thông báo", "Không có sinh viên đăng ký lớp tín chỉ này!")
                return

            tenkhoa = str(rows[0][0]).strip()
            tenmh = str(rows[0][1]).strip()
            out_rows = []
            for idx, r in enumerate(rows, 1):
                out_rows.append((
                    idx,
                    str(r[2]).strip(),
                    str(r[3]).strip(),
                    str(r[4]).strip(),
                    str(r[5]).strip(),
                    str(r[6]).strip(),
                ))

            self._render_table(
                "tab2", self.t2_lbl, self.t2_tv, self.t2_foot,
                "DANH SÁCH SINH VIÊN ĐĂNG KÝ LỚP TÍN CHỈ",
                [f"KHOA {tenkhoa}", f"Niên khóa: {nk}   Học kỳ: {hk}", f"Môn học: {tenmh} – Nhóm: {nhom}"],
                ["STT", "Mã SV", "Họ", "Tên", "Phái", "Mã lớp"],
                out_rows,
                [f"Số sinh viên đã đăng ký: {len(out_rows)}"],
                [60, 140, 220, 130, 90, 150],
            )
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))
        finally:
            if cur is not None:
                cur.close()

    # ------------------------------------------------------------------
    # TAB 3: BẢNG ĐIỂM MÔN HỌC CỦA 1 LỚP TÍN CHỈ
    # ------------------------------------------------------------------
    def _build_tab3(self):
        f = tk.Frame(self.tab3, pady=5)
        f.pack(fill="x")
        tk.Label(f, text="Niên Khóa:").pack(side=tk.LEFT, padx=4)
        self.t3_nk = tk.Entry(f, width=11)
        self.t3_nk.insert(0, "2021-2022")
        self.t3_nk.pack(side=tk.LEFT, padx=4)

        tk.Label(f, text="HK:").pack(side=tk.LEFT, padx=4)
        self.t3_hk = ttk.Combobox(f, values=["1", "2", "3", "4"], state="readonly", width=4)
        self.t3_hk.set("1")
        self.t3_hk.pack(side=tk.LEFT, padx=4)

        tk.Label(f, text="Môn Học:").pack(side=tk.LEFT, padx=4)
        self.t3_cb_mh = ttk.Combobox(f, state="readonly", width=30)
        self.t3_cb_mh.pack(side=tk.LEFT, padx=4)

        tk.Label(f, text="Nhóm:").pack(side=tk.LEFT, padx=4)
        self.t3_nhom = tk.Entry(f, width=5)
        self.t3_nhom.insert(0, "1")
        self.t3_nhom.pack(side=tk.LEFT, padx=4)

        tk.Button(
            f, text="🔍 Xem", bg="#2196F3", fg="white", font=("Arial", 9, "bold"),
            command=self.xem_tab3
        ).pack(side=tk.LEFT, padx=8)
        tk.Button(
            f, text="🖨️ In / PDF", bg="#4CAF50", fg="white", font=("Arial", 9, "bold"),
            command=lambda: self._print_html("tab3")
        ).pack(side=tk.LEFT, padx=4)

        self.t3_lbl, self.t3_tv, self.t3_foot = self._create_preview_area(self.tab3, "tab3")

    def xem_tab3(self):
        idx_mh = self.t3_cb_mh.current()
        if idx_mh < 0:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn Môn học!")
            return
        mamh = self.ds_monhoc[idx_mh][0]
        nk = self.t3_nk.get().strip()
        hk = int(self.t3_hk.get())
        try:
            nhom = int(self.t3_nhom.get().strip())
        except ValueError:
            messagebox.showwarning("Sai dữ liệu", "Nhóm phải là số nguyên!")
            return

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_IN_BANGDIEM_MONHOC ?, ?, ?, ?", (nk, hk, mamh, nhom))
            rows = cur.fetchall()
            if not rows:
                messagebox.showinfo("Thông báo", "Không có dữ liệu bảng điểm cho lớp tín chỉ này!")
                return

            tenkhoa = str(rows[0][0]).strip()
            tenmh = str(rows[0][1]).strip()
            out_rows = []
            for idx, r in enumerate(rows, 1):
                cc = "" if r[5] is None else str(r[5])
                gk = "" if r[6] is None else str(r[6])
                ck = "" if r[7] is None else str(r[7])
                hm = "" if r[8] is None else f"{float(r[8]):g}"
                out_rows.append((
                    idx,
                    str(r[2]).strip(),
                    str(r[3]).strip(),
                    str(r[4]).strip(),
                    cc, gk, ck, hm,
                ))

            self._render_table(
                "tab3", self.t3_lbl, self.t3_tv, self.t3_foot,
                "BẢNG ĐIỂM HẾT MÔN",
                [f"KHOA {tenkhoa}", f"Niên khóa: {nk}   Học kỳ: {hk}", f"Môn học: {tenmh} – Nhóm: {nhom}"],
                ["STT", "Mã SV", "Họ", "Tên", "Điểm chuyên cần", "Điểm giữa kỳ", "Điểm cuối kỳ", "Điểm hết môn"],
                out_rows,
                [f"Số sinh viên: {len(out_rows)}"],
                [50, 120, 190, 110, 120, 110, 110, 120],
            )
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))
        finally:
            if cur is not None:
                cur.close()

    # ------------------------------------------------------------------
    # TAB 4: PHIẾU ĐIỂM CÁ NHÂN SINH VIÊN
    # ------------------------------------------------------------------
    def _build_tab4(self):
        f = tk.Frame(self.tab4, pady=5)
        f.pack(fill="x")
        tk.Label(f, text="Chọn SV:").pack(side=tk.LEFT, padx=4)
        self.t4_cb_sv = ttk.Combobox(f, state="readonly", width=34)
        self.t4_cb_sv.pack(side=tk.LEFT, padx=4)
        self.t4_cb_sv.bind("<<ComboboxSelected>>", self.t4_on_select_sv)

        tk.Label(f, text="Hoặc nhập Mã SV:").pack(side=tk.LEFT, padx=4)
        self.t4_masv = tk.Entry(f, width=15)
        self.t4_masv.pack(side=tk.LEFT, padx=4)

        tk.Button(
            f, text="🔍 Xem", bg="#2196F3", fg="white", font=("Arial", 9, "bold"),
            command=self.xem_tab4
        ).pack(side=tk.LEFT, padx=8)
        tk.Button(
            f, text="🖨️ In / PDF", bg="#4CAF50", fg="white", font=("Arial", 9, "bold"),
            command=lambda: self._print_html("tab4")
        ).pack(side=tk.LEFT, padx=4)

        self.t4_lbl, self.t4_tv, self.t4_foot = self._create_preview_area(self.tab4, "tab4")

    def t4_on_select_sv(self, event):
        idx = self.t4_cb_sv.current()
        if 0 <= idx < len(self.ds_sv):
            self.t4_masv.delete(0, tk.END)
            self.t4_masv.insert(0, self.ds_sv[idx][0])

    def xem_tab4(self):
        masv = self.t4_masv.get().strip()
        if not masv:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn hoặc nhập Mã SV!")
            return

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_IN_PHIEUDIEM_SV ?", (masv,))
            rows = cur.fetchall()
            if not rows:
                messagebox.showinfo("Thông báo", "Sinh viên này chưa có dữ liệu môn học/điểm!")
                return

            hoten = ""
            malop = ""
            for s in self.ds_sv:
                if s[0].upper() == masv.upper():
                    hoten, malop = s[1], s[2]
                    break

            out_rows = []
            for idx, r in enumerate(rows, 1):
                diem = "" if r[1] is None else f"{float(r[1]):g}"
                out_rows.append((idx, str(r[0]).strip(), diem))

            self._render_table(
                "tab4", self.t4_lbl, self.t4_tv, self.t4_foot,
                "PHIẾU ĐIỂM SINH VIÊN",
                [f"Mã SV: {masv}", f"Họ tên: {hoten}" if hoten else "", f"Lớp: {malop}" if malop else ""],
                ["STT", "TÊN MÔN HỌC", "ĐIỂM"],
                out_rows,
                [f"Tổng số môn: {len(out_rows)}"],
                [70, 420, 150],
            )
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))
        finally:
            if cur is not None:
                cur.close()

    # ------------------------------------------------------------------
    # TAB 5: BẢNG ĐIỂM TỔNG KẾT CUỐI KHÓA (CROSS-TAB)
    # ------------------------------------------------------------------
    def _build_tab5(self):
        f = tk.Frame(self.tab5, pady=5)
        f.pack(fill="x")
        tk.Label(f, text="Chọn Lớp:").pack(side=tk.LEFT, padx=4)
        self.t5_cb_lop = ttk.Combobox(f, state="readonly", width=36)
        self.t5_cb_lop.pack(side=tk.LEFT, padx=4)

        tk.Button(
            f, text="🔍 Xem", bg="#2196F3", fg="white", font=("Arial", 9, "bold"),
            command=self.xem_tab5
        ).pack(side=tk.LEFT, padx=8)
        tk.Button(
            f, text="🖨️ In / PDF", bg="#4CAF50", fg="white", font=("Arial", 9, "bold"),
            command=lambda: self._print_html("tab5")
        ).pack(side=tk.LEFT, padx=4)

        self.t5_lbl, self.t5_tv, self.t5_foot = self._create_preview_area(self.tab5, "tab5")

    def xem_tab5(self):
        idx = self.t5_cb_lop.current()
        if idx < 0:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn Lớp!")
            return
        malop = self.ds_lop[idx][0]

        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("EXEC dbo.SP_IN_BANGDIEM_TONGKET ?", (malop,))
            rows = cur.fetchall()
            if not rows:
                messagebox.showinfo("Thông báo", "Lớp chưa có sinh viên đang học!")
                return

            tenlop = str(rows[0][0]).strip()
            khoahoc = str(rows[0][1]).strip()
            tenkhoa = str(rows[0][2]).strip()

            mon_list = []
            sv_dict = {}
            for r in rows:
                masv = str(r[3]).strip()
                hoten = str(r[4]).strip()
                tenmh = str(r[5]).strip() if r[5] is not None else None
                diem = r[6]

                if masv not in sv_dict:
                    sv_dict[masv] = {"hoten": hoten, "diem": {}}

                if tenmh:
                    if tenmh not in mon_list:
                        mon_list.append(tenmh)
                    sv_dict[masv]["diem"][tenmh] = "" if diem is None else f"{float(diem):g}"

            mon_list.sort()
            columns = ["MASV - Họ tên"] + mon_list
            out_rows = []
            for masv, info in sv_dict.items():
                row_vals = [f"{masv} - {info['hoten']}"]
                for mh in mon_list:
                    row_vals.append(info["diem"].get(mh, ""))
                out_rows.append(tuple(row_vals))

            widths = [220] + [120] * len(mon_list)
            self._render_table(
                "tab5", self.t5_lbl, self.t5_tv, self.t5_foot,
                "BẢNG ĐIỂM TỔNG KẾT CUỐI KHÓA",
                [f"LỚP: {tenlop} ({malop}) – KHÓA HỌC: {khoahoc}", f"KHOA: {tenkhoa}"],
                columns,
                out_rows,
                [f"Tổng số sinh viên: {len(out_rows)}   |   Số môn học: {len(mon_list)}"],
                widths,
            )
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))
        finally:
            if cur is not None:
                cur.close()
