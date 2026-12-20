import hashlib, secrets, hmac
from dataclasses import dataclass, field, asdict
from datetime import datetime

THU_TEN = {2: "Thứ 2", 3: "Thứ 3", 4: "Thứ 4", 5: "Thứ 5", 6: "Thứ 6", 7: "Thứ 7"}
SO_TIET_TOI_DA = 12


def bam_mat_khau(mat_khau):
    salt = secrets.token_hex(16)
    return salt + "$" + digest(mat_khau, salt)


def digest(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600000).hex()


class _DuLieu:
    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


@dataclass
class BuoiHoc(_DuLieu):
    thu: int
    tiet_bd: int
    tiet_kt: int
    phong: str = ""

    def trung(self, khac):
        return (self.thu == khac.thu
                and self.tiet_bd <= khac.tiet_kt
                and khac.tiet_bd <= self.tiet_kt)

    def mo_ta(self):
        chuoi = f"{THU_TEN.get(self.thu, self.thu)}, tiết {self.tiet_bd}-{self.tiet_kt}"
        if self.phong:
            chuoi += f" ({self.phong})"
        return chuoi


@dataclass
class SinhVien(_DuLieu):
    ma_sv: str
    ho_ten: str
    lop: str = ""
    ds_da_hoc: list = field(default_factory=list)


@dataclass
class MonHoc(_DuLieu):
    ma_mon: str
    ten_mon: str
    so_tc: int = 3
    tien_quyet: list = field(default_factory=list)


@dataclass
class GiangVien(_DuLieu):
    ma_gv: str
    ho_ten: str
    khoa: str = ""


@dataclass
class LopHocPhan(_DuLieu):
    ma_lop: str
    ma_mon: str
    ma_gv: str
    si_so_toi_da: int = 40
    buoi_hoc: list = field(default_factory=list)

    @classmethod
    def from_dict(cls, d):
        buoi = [BuoiHoc.from_dict(b) for b in d.get("buoi_hoc", [])]
        return cls(d["ma_lop"], d["ma_mon"], d["ma_gv"], int(d.get("si_so_toi_da", 40)), buoi)

    def trung_lich(self, khac):
        return any(b1.trung(b2) for b1 in self.buoi_hoc for b2 in khac.buoi_hoc)

    def mo_ta_lich(self):
        return "; ".join(b.mo_ta() for b in self.buoi_hoc)


@dataclass
class DangKy(_DuLieu):
    ma_sv: str
    ma_lop: str
    thoi_gian: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


@dataclass
class TaiKhoan(_DuLieu):
    ten_dn: str
    mat_khau_hash: str
    vai_tro: str
    ma_sv: str = ""

    def kiem_tra(self, mat_khau):
        if "$" not in self.mat_khau_hash:
            return hmac.compare_digest(self.mat_khau_hash, hashlib.sha256(mat_khau.encode()).hexdigest())
        salt, expected = self.mat_khau_hash.split("$", 1)
        return hmac.compare_digest(expected, digest(mat_khau, salt))
