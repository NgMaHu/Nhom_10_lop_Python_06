import json
import sys
import shutil
import tempfile
from pathlib import Path
import os

from models import (SinhVien, MonHoc, GiangVien, LopHocPhan, DangKy, TaiKhoan)

THU_MUC_DU_LIEU = os.path.join(os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__)), "data")


class LoiDuLieu(Exception):
    pass


def load_json(duong_dan, mac_dinh=None):
    if not os.path.exists(duong_dan):
        return [] if mac_dinh is None else mac_dinh
    try:
        with open(duong_dan, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, UnicodeError) as loi:
        raise LoiDuLieu(f"File {os.path.basename(duong_dan)} sai định dạng JSON: {loi}")
    except OSError as loi:
        raise LoiDuLieu(f"Không đọc được file {os.path.basename(duong_dan)}: {loi}")


def save_json(duong_dan, du_lieu):

    tam = duong_dan + ".tmp"
    try:
        os.makedirs(os.path.dirname(duong_dan), exist_ok=True)
        with open(tam, "w", encoding="utf-8") as f:
            json.dump(du_lieu, f, ensure_ascii=False, indent=2)
        os.replace(tam, duong_dan)
    except OSError as loi:
        raise LoiDuLieu(f"Không ghi được file {os.path.basename(duong_dan)}: {loi}")


class KhoDuLieu:
    TEN_FILE = {
        "sinh_vien": "sinhvien.json",
        "mon_hoc": "monhoc.json",
        "giang_vien": "giangvien.json",
        "lop": "lophocphan.json",
        "dang_ky": "dangky.json",
        "tai_khoan": "taikhoan.json",
    }

    def __init__(self, thu_muc=THU_MUC_DU_LIEU):
        self.thu_muc = thu_muc
        self.xoa_het()

    def xoa_het(self):
        self.sinh_vien = {}
        self.mon_hoc = {}
        self.giang_vien = {}
        self.lop = {}
        self.dang_ky = []
        self.tai_khoan = {}

    def _duong_dan(self, khoa):
        return os.path.join(self.thu_muc, self.TEN_FILE[khoa])

    def co_du_lieu(self):
        return all(os.path.exists(self._duong_dan(k)) for k in self.TEN_FILE)

    def tai(self):
        try:
            self.sinh_vien = {d["ma_sv"]: SinhVien.from_dict(d)
                              for d in load_json(self._duong_dan("sinh_vien"))}
            self.mon_hoc = {d["ma_mon"]: MonHoc.from_dict(d)
                            for d in load_json(self._duong_dan("mon_hoc"))}
            self.giang_vien = {d["ma_gv"]: GiangVien.from_dict(d)
                               for d in load_json(self._duong_dan("giang_vien"))}
            self.lop = {d["ma_lop"]: LopHocPhan.from_dict(d)
                        for d in load_json(self._duong_dan("lop"))}
            self.dang_ky = [DangKy.from_dict(d) for d in load_json(self._duong_dan("dang_ky"))]
            self.tai_khoan = {d["ten_dn"]: TaiKhoan.from_dict(d)
                              for d in load_json(self._duong_dan("tai_khoan"))}
            if not self.tai_khoan:
                raise ValueError("Danh sách tài khoản trống.")
            for t in self.tai_khoan.values():
                if t.vai_tro not in ("sinhvien", "quantri") or (t.vai_tro == "sinhvien" and t.ma_sv not in self.sinh_vien):
                    raise ValueError("Tài khoản không hợp lệ.")
            from services import QuanLyService, LoiNghiepVu
            for lop in self.lop.values():
                if lop.si_so_toi_da <= 0 or lop.ma_mon not in self.mon_hoc or lop.ma_gv not in self.giang_vien:
                    raise ValueError("Lớp thiếu môn, giảng viên hoặc sai sĩ số.")
                try:
                    QuanLyService.kiem_tra_buoi_hoc(lop.buoi_hoc)
                except LoiNghiepVu as e:
                    raise ValueError(str(e)) from e
            for d in self.dang_ky:
                if d.ma_sv not in self.sinh_vien or d.ma_lop not in self.lop:
                    raise ValueError("Đăng ký không hợp lệ.")
        except (KeyError, AttributeError, TypeError, ValueError) as loi:
            raise LoiDuLieu(f"Dữ liệu JSON thiếu hoặc sai trường: {loi}")

    def luu(self):
        # Giữ hai bản gần nhất. Khôi phục cả bộ nếu một lần ghi bị lỗi.
        root = Path(self.thu_muc)
        files = [root / name for name in self.TEN_FILE.values()]
        snapshot = None
        try:
            root.mkdir(parents=True, exist_ok=True)
            if any(p.exists() for p in files):
                folder = root / "backup"
                folder.mkdir(exist_ok=True)
                snapshot = Path(tempfile.mkdtemp(dir=folder, prefix="save-"))
                for p in files:
                    if p.exists():
                        shutil.copy2(p, snapshot / p.name)
                older = sorted((p for p in folder.glob("save-*") if p != snapshot and p.is_dir()),
                               key=lambda p: p.stat().st_mtime, reverse=True)
                for p in older[1:]:
                    if all((p / f.name).is_file() for f in files):
                        shutil.rmtree(p, ignore_errors=True)
            try:
                self._ghi()
            except (LoiDuLieu, OSError):
                if snapshot:
                    for p in files:
                        if (snapshot / p.name).exists():
                            shutil.copy2(snapshot / p.name, p)
                raise
        except OSError as e:
            raise LoiDuLieu(f"Không thể lưu hoặc sao lưu. Kiểm tra quyền ghi: {e}") from e

    def _ghi(self):
        save_json(self._duong_dan("sinh_vien"), [x.to_dict() for x in self.sinh_vien.values()])
        save_json(self._duong_dan("mon_hoc"), [x.to_dict() for x in self.mon_hoc.values()])
        save_json(self._duong_dan("giang_vien"), [x.to_dict() for x in self.giang_vien.values()])
        save_json(self._duong_dan("lop"), [x.to_dict() for x in self.lop.values()])
        save_json(self._duong_dan("dang_ky"), [x.to_dict() for x in self.dang_ky])
        save_json(self._duong_dan("tai_khoan"), [x.to_dict() for x in self.tai_khoan.values()])
