import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import holidays
from test_services import tao_kho
from services import XacThucService, QuanLyService, DangKyService, LoiNghiepVu
from models import TaiKhoan, bam_mat_khau, BuoiHoc
from storage import KhoDuLieu, LoiDuLieu, save_json


class TestNew(unittest.TestCase):
    def setUp(self):
        self.k = tao_kho()
        self.a = self.k.tai_khoan["admin"] = TaiKhoan("admin", bam_mat_khau("admin123"), "quantri")
        self.auth = XacThucService(self.k)
        self.ql = QuanLyService(self.k)
        self.row = dict(date="2026-01-01", localName=" Tết  ", countryCode="VN")

    def test_account(self):
        self.auth.tao_tai_khoan(self.a,"sv025","Anh","Demo@1234")
        self.auth.doi_mat_khau("SV025","Demo@1234","Demo@5678")
        k = KhoDuLieu(self.k.thu_muc)
        k.tai()
        self.assertEqual(XacThucService(k).dang_nhap("SV025","Demo@5678").ma_sv,"SV025")
        with self.assertRaises(LoiNghiepVu):
            XacThucService(k).dang_nhap("SV025","Demo@1234")

    def test_wrong_old(self):
        with self.assertRaises(LoiNghiepVu):
            self.auth.doi_mat_khau("admin","wrong","Demo@5678")

    def test_role(self):
        with self.assertRaises(LoiNghiepVu):
            self.auth.tao_tai_khoan(self.k.tai_khoan["S1"],"SV025","Anh","Demo@1234")

    def test_regex(self):
        with self.assertRaises(LoiNghiepVu):
            self.auth.tao_tai_khoan(self.a,"SV!","Anh","Demo@1234")
        with self.assertRaises(LoiNghiepVu):
            self.ql.them_mon("ABC!", "Mon",3,[])

    def test_cycle(self):
        with self.assertRaises(LoiNghiepVu):
            self.ql.sua_mon("A","A",3,["B"])

    def test_schedule(self):
        dk = DangKyService(self.k, False)
        dk.dang_ky("S1","A_01")
        dk.dang_ky("S1","C_02")
        with self.assertRaises(LoiNghiepVu):
            self.ql.sua_lop("C_02","C","GV1",5,[BuoiHoc(2,2,4)])

    def test_backup(self):
        self.k.luu()
        self.ql.sua_mon("A","Revised",4,[])
        p = next((Path(self.k.thu_muc)/"backup").glob("*/monhoc.json"))
        self.assertIn("Mon A", p.read_text(encoding="utf8"))
        self.k.tai()
        self.assertEqual(self.k.mon_hoc["A"].so_tc,4)

    def test_api(self):
        with patch("holidays.urlopen") as fetch, patch("holidays.json.load",return_value=[self.row]*2):
            self.assertEqual(holidays.fetch(self.k,2026),1)
        self.assertIn("Tết",Path(holidays.path(self.k)).read_text(encoding="utf8"))

    def test_api_missing(self):
        for rows in ([], [{}], [dict(self.row,date="2026-02-30")]):
            with self.assertRaises(ValueError):
                holidays.clean(rows,2026)

    def test_timeout(self):
        save_json(holidays.path(self.k),[self.row])
        with patch("holidays.urlopen", side_effect=TimeoutError), self.assertRaises(TimeoutError):
            holidays.fetch(self.k,2026)
        self.assertIn("2026",Path(holidays.path(self.k)).read_text(encoding="utf8"))

    def test_missing(self):
        from main import UngDung
        self.k.luu()
        Path(self.k.thu_muc,"monhoc.json").unlink()
        p = Path(self.k.thu_muc,"taikhoan.json")
        before = p.read_bytes()
        with patch("main.messagebox.showerror"):
            self.assertFalse(UngDung._nap_du_lieu(type("App",(),{"kho":self.k})()))
        self.assertEqual(before,p.read_bytes())

    def test_empty(self):
        self.k.luu()
        Path(self.k.thu_muc,"monhoc.json").write_bytes(b"")
        with self.assertRaises(LoiDuLieu):
            self.k.tai()

