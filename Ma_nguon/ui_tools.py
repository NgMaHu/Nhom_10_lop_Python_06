import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date
from queue import Queue, Empty
from threading import Thread
from http.client import HTTPException
import holidays
from services import LoiNghiepVu
from storage import LoiDuLieu


def account(app, create=False):
    win = tk.Toplevel(app)
    win.title("Cấp tài khoản sinh viên" if create else "Đổi mật khẩu")
    win.transient(app)
    win.grab_set()
    labels = ["Mã sinh viên (SV021)", "Họ và tên"] if create else ["Mật khẩu hiện tại"]
    fields = []
    for i, label in enumerate(labels + ["Mật khẩu mới (8–128 ký tự)", "Nhập lại mật khẩu mới"]):
        ttk.Label(win, text=label).grid(row=i, column=0, padx=12, pady=8, sticky="w")
        entry = ttk.Entry(win, width=28, show="" if create and i < 2 else "*")
        entry.grid(row=i, column=1, padx=12, pady=8)
        fields.append(entry)

    def submit():
        values = [e.get() for e in fields]
        if values[-1] != values[-2]:
            return messagebox.showerror("Tài khoản", "Hai mật khẩu mới không khớp.", parent=win)
        try:
            if create:
                app.xac_thuc.tao_tai_khoan(app.user, *values[:-1])
            else:
                app.xac_thuc.doi_mat_khau(app.user.ten_dn, *values[:-1])
        except LoiNghiepVu as err:
            return messagebox.showerror("Tài khoản", str(err), parent=win)
        win.destroy()
        messagebox.showinfo("Tài khoản", "Đã tạo tài khoản sinh viên." if create else "Đã đổi mật khẩu.")
    ttk.Button(win, text="Lưu", command=submit).grid(row=len(fields), column=1, pady=12)
    win.bind("<Return>", lambda e: submit())
    win.bind("<Escape>", lambda e: win.destroy())
    fields[0].focus_set()


def update(app):
    if getattr(app, "busy", False):
        return messagebox.showinfo("Lịch lễ", "Đang tải dữ liệu.")
    year = simpledialog.askinteger("Nager.Date • Việt Nam", "Năm cần cập nhật (thay lịch hiện có)",
                                   initialvalue=date.today().year, minvalue=2000, maxvalue=2100)
    if not year:
        return
    result = Queue()
    app.busy = True

    def run():
        try:
            result.put((True, f"Đã lưu {holidays.fetch(app.kho, year)} ngày lễ năm {year}."))
        except (HTTPException, OSError, ValueError, TypeError, LoiDuLieu) as err:
            result.put((False, f"Giữ lịch cũ. Không tải được lịch mới.\n{err}"))

    def check():
        try:
            ok, msg = result.get_nowait()
        except Empty:
            app.after(100, check)
            return
        app.busy = False
        (messagebox.showinfo if ok else messagebox.showerror)("Nager.Date", msg)
    Thread(target=run, daemon=True).start()
    check()


def show_days(frame):
    try:
        rows = holidays.matches(frame.kho, frame.app.dk.lop_da_dang_ky(frame.ma_sv))
    except (KeyError, ValueError, TypeError, LoiDuLieu) as err:
        return messagebox.showerror("Lịch lễ", f"Cần cập nhật lại lịch. {err}")
    win = tk.Toplevel(frame)
    win.title("Lịch lễ Việt Nam • Nager.Date")
    ttk.Label(win, text="Ngày lễ cùng thứ với lớp đã đăng ký. Đối chiếu tuần học và thông báo của trường.",
              padding=12).pack()
    box = tk.Text(win, width=82, height=15, wrap="word", padx=12, pady=8)
    box.pack(fill="both", expand=True)
    box.insert("end", "\n".join(rows) or "Chưa có ngày trùng. Kiểm tra lịch lễ và các lớp đã đăng ký.")
    box.config(state="disabled")


def menu(app):
    bar = tk.Menu(app)
    bar.add_command(label="Đổi mật khẩu", command=lambda: account(app))
    if app.user.vai_tro == "quantri":
        bar.add_command(label="Tạo tài khoản sinh viên", command=lambda: account(app, True))
        bar.add_command(label="Cập nhật lịch lễ từ API", command=lambda: update(app))
    app.config(menu=bar)
