#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
1.x 繁體介面用語修正（2026-12-15，2026-12-16 修正版）
無名 koko95 -> koko104（正式版 s31.json）
小紙 kopi68 -> kopi71（內測版 picob.json）/ kopi72（正式版 pico.json）
（koko103/kopi69/kopi70 已發布但實機校驗失敗，勿用：
  新表放 DROM 尾端使 DROM 變長，後面 IROM 的檔案偏移與載入位址
  64KB 對齊不一致，ESP 映像校驗不過。修正版新表改放 IROM 尾端，
  DROM 大小不變。）

作法：
- 繁體轉換表（phrase table）複製一份到 IROM 尾端追加區：
  原 89 條中 8 條從未在介面字串出現的詞組改作新對應，
  另追加 6 條，共 95 條；程式改指向新表、條數 89->95。
- 轉換閘門 byte>223 改 byte>31，讓 TF / U / USB / 空格開頭的詞組也能對應
  （「 TF 卡」連空格一起吃掉，避免「正在準備 記憶卡」；
   只影響繁體模式；簡體原文、英文目錄都不動）。
- USB 頁準備說明兩行：攔截該頁訊息繪製呼叫，文字含 \\n 時分兩行畫。
- 無名版號三位數會蓋到版號欄尾的「準/資」單字字串，搬到追加區並改指標。
"""
import hashlib
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FW = HERE.parent

# 新對應：改作原表第幾條（該詞組在兩台 DROM 都只出現於轉換表本身）
REPURPOSE = {
    4:  ("正在卸載本機 TF 卡並啟動 USB…",
         "正在卸載本機記憶卡，\n正在啟動 USB 連線電腦傳輸模式"),
    5:  ("安全彈出 SD_CARD，再結束讀卡",
         "請先從電腦安全退出 SD_CARD，再結束 USB 連線"),
    11: ("在電腦上等待複製完成",
         "請等待電腦完成檔案複製"),
    15: ("結束 USB 讀卡",
         "結束電腦傳輸模式"),
    35: ("数据线",
         "傳輸線"),
    # 以下三條順序不可換：「 / TF 卡」須先於「 TF 卡」對應
    72: (" / TF 卡",
         " / 記憶卡"),
    83: (" TF 卡",
         "記憶卡"),
    86: (" TF卡",
         "記憶卡"),
}
APPEND = [
    ("TF 卡", "記憶卡"),
    ("TF卡", "記憶卡"),
    ("U 盘模式", "電腦傳輸模式"),
    ("USB 读卡", "USB 傳輸"),
    ("USB 讀卡", "USB 傳輸"),
    ("USB读卡", "USB傳輸"),
]
NEW_COUNT = 89 + len(APPEND)  # 95


def parse_image(d):
    assert d[0] == 0xE9
    n = d[1]
    off = 24
    segs = []
    for _ in range(n):
        a, l = struct.unpack_from("<II", d, off)
        segs.append([a, bytearray(d[off + 8:off + 8 + l])])
        off += 8 + l
    return bytearray(d[:24]), segs


def build_image(hdr, segs):
    out = bytearray(hdr)
    out[1] = len(segs)
    cs = 0xEF
    for a, data in segs:
        out += struct.pack("<II", a, len(data)) + data
        for b in data:
            cs ^= b
    pad = 15 - (len(out) % 16)
    out += b"\0" * pad + bytes([cs])
    if hdr[23] == 1:
        out += hashlib.sha256(out).digest()
    return bytes(out)


def seg_by_load(segs, load):
    for a, data in segs:
        if a == load:
            return data
    raise KeyError(hex(load))


def read_cstr(data, off):
    end = data.index(b"\x00", off)
    return data[off:end].decode("utf-8")


class SegmentAppender:
    """在 segment 尾端追加字串與新轉換表，回傳 VA。
    只可用於 IROM：DROM 變長會推移後面 IROM 的檔案偏移，
    破壞 mmap segment 的 64KB 對齊（koko103/kopi69 校驗失敗原因）。"""

    def __init__(self, drom_load, drom_data):
        self.load = drom_load
        self.data = drom_data
        self.base_len = len(drom_data)
        self.str_va = {}

    def va_of(self, off):
        return self.load + off

    def add_string(self, s):
        if s in self.str_va:
            return self.str_va[s]
        off = len(self.data)
        self.data += s.encode("utf-8") + b"\x00"
        va = self.va_of(off)
        self.str_va[s] = va
        return va

    def align4(self):
        while len(self.data) % 4:
            self.data += b"\x00"

    def add_table(self, entries):
        """entries: list of (src_va, dst_va)"""
        self.align4()
        off = len(self.data)
        for s, t in entries:
            self.data += struct.pack("<II", s, t)
        return self.va_of(off)


def build_new_table(drom_load, drom_data, table_file_off_in_drom, appender):
    """讀原 89 條，產出新表 entries（VA 對）。"""
    entries = []
    for i in range(89):
        s_va, t_va = struct.unpack_from(
            "<II", drom_data, table_file_off_in_drom + i * 8)
        if i in REPURPOSE:
            src, dst = REPURPOSE[i]
            entries.append((appender.add_string(src),
                            appender.add_string(dst)))
        else:
            entries.append((s_va, t_va))
    for src, dst in APPEND:
        entries.append((appender.add_string(src),
                        appender.add_string(dst)))
    assert len(entries) == NEW_COUNT
    return entries


# ---------------- RISC-V (S31) ----------------

def rv_i(op, rd, f3, rs1, imm):
    assert -2048 <= imm < 2048
    return op | (rd << 7) | (f3 << 12) | (rs1 << 15) | ((imm & 0xFFF) << 20)


def rv_s(f3, rs1, rs2, imm):
    assert -2048 <= imm < 2048
    imm &= 0xFFF
    return 0x23 | ((imm & 31) << 7) | (f3 << 12) | (rs1 << 15) | \
        (rs2 << 20) | ((imm >> 5) << 25)


def rv_b(f3, rs1, rs2, off):
    assert -4096 <= off < 4096 and off % 2 == 0
    o = off & 0x1FFF
    return 0x63 | (((o >> 11) & 1) << 7) | (((o >> 1) & 15) << 8) | \
        (f3 << 12) | (rs1 << 15) | (rs2 << 20) | \
        (((o >> 5) & 63) << 25) | (((o >> 12) & 1) << 31)


def rv_hilo(v):
    lo = v & 0xFFF
    if lo >= 0x800:
        lo -= 0x1000
    hi = (v - lo) & 0xFFFFF000
    return hi, lo


RV = {n: i for i, n in enumerate(
    ["zero", "ra", "sp", "gp", "tp", "t0", "t1", "t2", "s0", "s1",
     "a0", "a1", "a2", "a3", "a4", "a5", "a6", "a7",
     "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10", "s11",
     "t3", "t4", "t5", "t6"])}


def rv_hook(base_va, draw_va):
    """USB 頁訊息繪製攔截。
    入口：a2=y a3=px a4=text a5=2 a6=0，ra=返回，sp=呼叫端 sp。
    原呼叫點的 lw a0,4(sp) / addi a1,64 在此補做。"""
    items = []   # (word or ('label',name) or ('b',f3,rs1,rs2,label) ...)
    labels = {}

    def pc():
        return base_va + 4 * len([i for i in items if i[0] != "label"])

    def L(name):
        items.append(("label", name))

    def W(word):
        items.append(("w", word))

    def addi(rd, rs1, imm):
        W(rv_i(0x13, RV[rd], 0, RV[rs1], imm))

    def lw(rd, imm, rs1):
        W(rv_i(0x03, RV[rd], 2, RV[rs1], imm))

    def lbu(rd, imm, rs1):
        W(rv_i(0x03, RV[rd], 4, RV[rs1], imm))

    def sw(rs2, imm, rs1):
        W(rv_s(2, RV[rs1], RV[rs2], imm))

    def sb(rs2, imm, rs1):
        W(rv_s(0, RV[rs1], RV[rs2], imm))

    def add(rd, rs1, rs2):
        W(0x33 | (RV[rd] << 7) | (RV[rs1] << 15) | (RV[rs2] << 20))

    def branch(name, rs1, rs2, label):
        f3 = {"beq": 0, "bne": 1}[name]
        items.append(("b", f3, RV[rs1], RV[rs2], label))

    def call(target):
        # auipc ra,hi ; jalr ra,lo(ra)  -- pc 在組裝時算
        items.append(("call", target))

    def tail(target):
        items.append(("tail", target))

    # scan for '\n'
    addi("t0", "a4", 0)                 # t0 = text
    branch("beq", "t0", "zero", "none")
    L("scan")
    lbu("t1", 0, "t0")
    branch("beq", "t1", "zero", "none")
    addi("t2", "zero", 10)
    branch("beq", "t1", "t2", "found")
    addi("t0", "t0", 1)
    branch("beq", "zero", "zero", "scan")
    L("none")
    lw("a0", 4, "sp")
    addi("a1", "zero", 64)
    tail(draw_va)
    L("found")
    addi("sp", "sp", -48)
    sw("ra", 44, "sp")
    sw("a2", 40, "sp")
    sw("a3", 36, "sp")
    sw("a5", 28, "sp")
    sw("a6", 24, "sp")
    sw("t0", 20, "sp")                  # newline ptr
    sb("zero", 0, "t0")                 # line1 結尾
    lw("a0", 52, "sp")                  # 原 4(sp)
    addi("a1", "zero", 64)
    call(draw_va)                       # a2..a6 已就緒，a4=line1
    lw("t0", 20, "sp")
    addi("t1", "zero", 10)
    sb("t1", 0, "t0")                   # 還原 '\n'
    lw("a2", 40, "sp")
    lw("a3", 36, "sp")
    lw("a5", 28, "sp")
    lw("a6", 24, "sp")
    add("a2", "a2", "a3")               # y += px
    addi("a2", "a2", 8)                 # y += 8
    addi("a4", "t0", 1)                 # line2
    lw("a0", 52, "sp")
    addi("a1", "zero", 64)
    call(draw_va)
    lw("ra", 44, "sp")
    addi("sp", "sp", 48)
    W(rv_i(0x67, 0, 0, RV["ra"], 0))    # ret

    # 組裝（call/tail 各 2 word）
    sizes = {"w": 1, "b": 1, "call": 2, "tail": 2, "label": 0}
    addr = base_va
    lay = []
    for it in items:
        if it[0] == "label":
            labels[it[1]] = addr
        lay.append(addr)
        addr += 4 * sizes[it[0]]
    out = bytearray()
    for it, p in zip(items, lay):
        if it[0] == "label":
            continue
        if it[0] == "w":
            out += struct.pack("<I", it[1])
        elif it[0] == "b":
            _, f3, rs1, rs2, label = it
            out += struct.pack("<I", rv_b(f3, rs1, rs2, labels[label] - p))
        elif it[0] in ("call", "tail"):
            target = it[1]
            hi, lo = rv_hilo((target - p) & 0xFFFFFFFF)
            if it[0] == "call":
                out += struct.pack("<I", 0x17 | (1 << 7) | hi)       # auipc ra
                out += struct.pack("<I", rv_i(0x67, 1, 0, 1, lo))    # jalr ra
            else:
                out += struct.pack("<I", 0x17 | (6 << 7) | hi)       # auipc t1
                out += struct.pack("<I", rv_i(0x67, 0, 0, 6, lo))    # jalr zero
    return bytes(out)


def patch_s31(base_path, out_path, new_version):
    d = Path(base_path).read_bytes()
    hdr, segs = parse_image(d)
    drom = seg_by_load(segs, 0x402D0020)
    irom = seg_by_load(segs, 0x40000020)
    assert len(drom) == 0x201E38 and len(irom) == 0x2C68F0

    def irom_off(va):
        return va - 0x40000020

    def drom_off(va):
        return va - 0x402D0020

    # --- IROM 追加 hook，之後接字串 + 新表 + 準/資 ---
    hook_va = 0x40000020 + len(irom)
    hook = rv_hook(hook_va, 0x4003575E)
    irom += hook
    app = SegmentAppender(0x40000020, irom)
    # 原表在 DROM 內 offset：file 0x17a37c - 0x20
    entries = build_new_table(0x402D0020, drom, 0x17A37C - 0x20, app)
    zhun_va = app.add_string("準")
    zi_va = app.add_string("資")
    table_va = app.add_table(entries)

    # 準/資 指標改指向追加區（file 0x4b4e0 / 0x4b4e8）
    for file_off, va in ((0x4B4E0, zhun_va), (0x4B4E8, zi_va)):
        off = file_off - 0x20
        old = struct.unpack_from("<I", drom, off)[0]
        assert old in (0x402D0043, 0x402D0047), hex(old)
        struct.pack_into("<I", drom, off, va)

    # 版號（DROM offset 0x10 起 32 bytes）
    ver = ("0.3.3-rc118-" + new_version).encode()
    assert drom[0x10:0x10 + 18] == b"0.3.3-rc118-koko95"
    drom[0x10:0x30] = ver + b"\x00" * (32 - len(ver))

    # --- 程式 patch ---
    # 閘門 223 -> 31
    off = irom_off(0x40108E26)
    assert struct.unpack_from("<I", irom, off)[0] == \
        rv_i(0x13, RV["a5"], 0, 0, 223)
    struct.pack_into("<I", irom, off, rv_i(0x13, RV["a5"], 0, 0, 31))
    # 表基址 lui/addi/addi
    hi, lo = rv_hilo(table_va)
    off = irom_off(0x40108EC2)
    assert struct.unpack_from("<I", irom, off)[0] == 0x4044A000 | (15 << 7) | 0x37
    struct.pack_into("<I", irom, off, hi | (15 << 7) | 0x37)          # lui a5
    struct.pack_into("<I", irom, irom_off(0x40108EC6),
                     rv_i(0x13, RV["s9"], 0, RV["a5"], lo))
    struct.pack_into("<I", irom, irom_off(0x40108ECA),
                     rv_i(0x13, RV["s0"], 0, RV["a5"], lo))
    # 條數 89 -> 95
    off = irom_off(0x40108ED2)
    assert struct.unpack_from("<I", irom, off)[0] == \
        rv_i(0x13, RV["s8"], 0, 0, 89)
    struct.pack_into("<I", irom, off, rv_i(0x13, RV["s8"], 0, 0, NEW_COUNT))
    # USB 頁訊息繪製呼叫點 0x400814c6..0x400814d0 (10 bytes)
    off = irom_off(0x400814C6)
    assert irom[off:off + 10].hex() == "124593050004ef402ba9", \
        irom[off:off + 10].hex()
    hi, lo = rv_hilo((hook_va - 0x400814C6) & 0xFFFFFFFF)
    irom[off:off + 4] = struct.pack("<I", 0x17 | (6 << 7) | hi)       # auipc t1
    irom[off + 4:off + 8] = struct.pack(
        "<I", rv_i(0x67, 1, 0, 6, lo))                                # jalr ra,lo(t1)
    irom[off + 8:off + 10] = b"\x01\x00"                              # c.nop

    out = build_image(hdr, segs)
    Path(out_path).write_bytes(out)
    return out, {"table_va": table_va, "hook_va": hook_va,
                 "hook_len": len(hook)}


# ---------------- Xtensa (Pico) ----------------

def xt3(x):
    return struct.pack("<I", x)[:3]


def xt_movi(rd, imm):
    assert -2048 <= imm < 2048
    return xt3(2 | (rd << 4) | (((imm >> 8) & 15) << 8) |
               (10 << 12) | ((imm & 255) << 16))


def xt_movi_n(rd, imm):
    # movi.n: imm -32..95
    assert -32 <= imm <= 95
    v = imm & 0x7F
    return struct.pack("<H", 12 | ((v >> 4) << 4) | (rd << 8) |
                       ((v & 15) << 12))


def xt_addi(rd, rs, imm):
    assert -128 <= imm < 128
    return xt3(2 | (rd << 4) | (rs << 8) | (12 << 12) |
               ((imm & 255) << 16))


def xt_addmi(rd, rs, imm):
    assert imm % 256 == 0 and -32768 <= imm <= 32512
    return xt3(2 | (rd << 4) | (rs << 8) | (13 << 12) |
               (((imm // 256) & 255) << 16))


def xt_l32r(rd, pc, lit_addr):
    off = (lit_addr - ((pc + 3) & ~3)) >> 2
    assert -65536 <= off < 0, (hex(pc), hex(lit_addr))
    return xt3(1 | (rd << 4) | ((off & 0xFFFF) << 8))


def xt_callx8(rs):
    return xt3(0xE0 | (rs << 8))


def xt_mov_n(rd, rs):
    return struct.pack("<H", 13 | (rd << 4) | (rs << 8))


def xt_add_n(rd, rs, rt):
    return struct.pack("<H", 10 | (rt << 4) | (rs << 8) | (rd << 12))


def xt_l8ui(rt, rs, imm):
    assert 0 <= imm < 256
    return xt3(2 | (rt << 4) | (rs << 8) | (0 << 12) | (imm << 16))


def xt_s8i(rt, rs, imm):
    assert 0 <= imm < 256
    return xt3(2 | (rt << 4) | (rs << 8) | (4 << 12) | (imm << 16))


def xt_l32i_n(rt, rs, imm):
    assert imm % 4 == 0 and imm // 4 < 16
    return struct.pack("<H", 8 | (rt << 4) | (rs << 8) |
                       ((imm // 4) << 12))


def xt_s32i_n(rt, rs, imm):
    assert imm % 4 == 0 and imm // 4 < 16
    return struct.pack("<H", 9 | (rt << 4) | (rs << 8) |
                       ((imm // 4) << 12))


def xt_beqz_n(rs, pc, target):
    off = target - (pc + 4)
    assert 0 <= off < 64
    return struct.pack("<H", 12 | 0x80 | (rs << 8) |
                       (((off >> 4) & 3) << 4) | ((off & 15) << 12))


def xt_bnez_n(rs, pc, target):
    off = target - (pc + 4)
    assert 0 <= off < 64
    return struct.pack("<H", 12 | 0xC0 | (rs << 8) |
                       (((off >> 4) & 3) << 4) | ((off & 15) << 12))


def xt_beqi(rs, imm4const, pc, target):
    # beqi rs, B4CONST[idx], target ; imm8 offset
    consts = [-1, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 32, 64, 128, 256]
    idx = consts.index(imm4const)
    off = target - (pc + 4)
    assert -128 <= off < 128
    return xt3(6 | (2 << 4) | (0 << 6) | (rs << 8) | (idx << 12) |
               ((off & 255) << 16))


def xt_j(pc, target):
    off = target - (pc + 4)
    assert -(1 << 17) <= off < (1 << 17)
    return xt3(6 | ((off & 0x3FFFF) << 6))


def xt_entry(rs, imm):
    return xt3(0x36 | (rs << 8) | ((imm // 8) << 12))


def xt_hook(base_va, lit_ui_text, lit_next_label):
    """USB 頁訊息繪製攔截（Xtensa windowed）。
    呼叫端已設 a10=fb a12=y a13=px a14=text a15=2，[a1+0]=inverted(0)。
    entry 後：a2=fb a4=y a5=px a6=text a7=2，inverted 在 [a1+48]。
    返回前須補被覆寫的 a14=檔案存放位置字串、a15=2（即本函式 a6/a7）。"""
    items = []  # (bytes or ('label',name) or ('branch',kind,...))

    def L(name):
        items.append(("label", name))

    def B(b):
        items.append(("bytes", b))

    def BR(kind, *args):
        items.append(("branch", kind, args))

    B(xt_entry(1, 48))
    # scan a6 text for '\n'，a8=ptr a9=byte
    B(xt_mov_n(8, 6))
    L("scan")
    B(xt_l8ui(9, 8, 0))
    BR("beqz_n", 9, "none")
    BR("beqi", 9, 10, "found")
    B(xt_addi(8, 8, 1))
    BR("j", "scan")
    L("none")
    # call ui_text(fb,64,y,px,text,2,inverted)
    B(xt_mov_n(10, 2))
    B(xt_movi_n(11, 64))
    B(xt_mov_n(12, 4))
    B(xt_mov_n(13, 5))
    B(xt_mov_n(14, 6))
    B(xt_mov_n(15, 7))
    B(xt_l32i_n(9, 1, 48))          # inverted（a9 暫存）
    # s32i.n a9,a1,0 -- imm 0
    B(xt_s32i_n(9, 1, 0))
    BR("l32r_call", 8, lit_ui_text)
    BR("l32r_mov", 6, lit_next_label)   # a6 = 檔案存放位置（呼叫端 a14）
    B(xt_movi_n(7, 2))                  # 呼叫端 a15=2
    B(bytes([0x1D, 0xF0]))              # retw.n
    L("found")
    # 保存：a1+16 fb, +20 y, +24 px, +28 text, +32 align, +36 inverted, +40 nl ptr
    B(xt_s32i_n(2, 1, 16))
    B(xt_s32i_n(4, 1, 20))
    B(xt_s32i_n(5, 1, 24))
    B(xt_s32i_n(6, 1, 28))
    B(xt_s32i_n(7, 1, 32))
    B(xt_l32i_n(9, 1, 48))
    B(xt_s32i_n(9, 1, 36))
    B(xt_s32i_n(8, 1, 40))
    B(xt_movi_n(9, 0))
    B(xt_s8i(9, 8, 0))                  # line1 結尾
    # draw line1
    B(xt_mov_n(10, 2))
    B(xt_movi_n(11, 64))
    B(xt_mov_n(12, 4))
    B(xt_mov_n(13, 5))
    B(xt_mov_n(14, 6))
    B(xt_mov_n(15, 7))
    B(xt_l32i_n(9, 1, 36))
    B(xt_s32i_n(9, 1, 0))
    BR("l32r_call", 8, lit_ui_text)
    # 還原 '\n'，line2
    B(xt_l32i_n(8, 1, 40))
    B(xt_movi_n(9, 10))
    B(xt_s8i(9, 8, 0))
    B(xt_l32i_n(10, 1, 16))             # fb
    B(xt_movi_n(11, 64))
    B(xt_l32i_n(12, 1, 20))             # y
    B(xt_l32i_n(13, 1, 24))             # px
    B(xt_add_n(12, 12, 13))             # y += px
    B(xt_addi(12, 12, 8))               # y += 8
    B(xt_addi(14, 8, 1))                # line2
    B(xt_l32i_n(15, 1, 32))             # align
    B(xt_l32i_n(9, 1, 36))
    B(xt_s32i_n(9, 1, 0))
    BR("l32r_call", 8, lit_ui_text)
    BR("l32r_mov", 6, lit_next_label)
    B(xt_movi_n(7, 2))
    B(bytes([0x1D, 0xF0]))

    # 組裝
    def size(it):
        if it[0] == "label":
            return 0
        if it[0] == "bytes":
            return len(it[1])
        kind = it[1]
        return {"beqz_n": 2, "bnez_n": 2, "beqi": 3, "j": 3,
                "l32r_call": 6, "l32r_mov": 3}[kind]

    labels = {}
    addr = base_va
    lay = []
    for it in items:
        if it[0] == "label":
            labels[it[1]] = addr
        lay.append(addr)
        addr += size(it)
    out = bytearray()
    for it, pc in zip(items, lay):
        if it[0] == "label":
            continue
        if it[0] == "bytes":
            out += it[1]
            continue
        kind, args = it[1], it[2]
        if kind == "beqz_n":
            out += xt_beqz_n(args[0], pc, labels[args[1]])
        elif kind == "bnez_n":
            out += xt_bnez_n(args[0], pc, labels[args[1]])
        elif kind == "beqi":
            out += xt_beqi(args[0], args[1], pc, labels[args[2]])
        elif kind == "j":
            out += xt_j(pc, labels[args[0]])
        elif kind == "l32r_call":
            out += xt_l32r(args[0], pc, args[1])
            out += xt_callx8(args[0])
        elif kind == "l32r_mov":
            out += xt_l32r(args[0], pc, args[1])
    return bytes(out)


def patch_pico(base_path, out_path, new_version, manifest_name):
    d = Path(base_path).read_bytes()
    hdr, segs = parse_image(d)
    drom = seg_by_load(segs, 0x3C200020)
    irom = seg_by_load(segs, 0x42000020)
    assert len(drom) == 0x1E3DE0 and len(irom) == 0x1F85C4

    def irom_off(va):
        return va - 0x42000020

    # 版號
    ver = ("0.3.3-rc110-" + new_version).encode()
    assert drom[0x10:0x10 + 18] == b"0.3.3-rc110-kopi68"
    drom[0x10:0x10 + len(ver)] = ver
    drom[0x10 + len(ver)] = 0

    # manifest URL
    url_old = b"https://huangbilibili0000-sketch.github.io/kota/pico.json"
    idx = bytes(drom).index(url_old)
    url_new = ("https://huangbilibili0000-sketch.github.io/kota/" +
               manifest_name).encode()
    assert len(url_new) <= len(url_old) + 2  # 後面有 2 個 padding 0
    drom[idx:idx + len(url_new)] = url_new
    drom[idx + len(url_new)] = 0

    # --- IROM 追加 hook（literal 放在 pad 區）---
    irom_end_va = 0x42000020 + len(irom)          # 0x421f85e4
    hook_va = 0x421F8604
    assert hook_va > irom_end_va
    lit_ui_text = irom_end_va                     # 0x421f85e4
    lit_next = irom_end_va + 4                    # 0x421f85e8
    pad = bytearray(hook_va - irom_end_va)
    struct.pack_into("<I", pad, 0, 0x42024B44)    # ui_text
    struct.pack_into("<I", pad, 4, 0x3C221E21)    # 檔案存放位置
    hook = xt_hook(hook_va, lit_ui_text, lit_next)
    irom += pad + hook

    # --- IROM 追加：字串 + 新表（DROM 大小不可變，見 SegmentAppender）---
    app = SegmentAppender(0x42000020, irom)
    entries = build_new_table(0x3C200020, drom, 0x178AE4 - 0x20, app)
    table_va = app.add_table(entries)

    # --- 程式 patch ---
    # 閘門 movi a8,223 -> 31
    off = irom_off(0x420DDC19)
    assert irom[off:off + 3] == xt_movi(8, 223), irom[off:off + 3].hex()
    irom[off:off + 3] = xt_movi(8, 31)
    # 條數 movi.n a9,89 -> 95
    off = irom_off(0x420DDC4C)
    assert irom[off:off + 2] == xt_movi_n(9, 89), irom[off:off + 2].hex()
    irom[off:off + 2] = xt_movi_n(9, NEW_COUNT)
    # 表基址 literal
    lit_off = irom_off(0x420C069C)
    assert struct.unpack_from("<I", irom, lit_off)[0] == 0x3C378AE4
    struct.pack_into("<I", irom, lit_off, table_va)
    # USB 頁訊息繪製呼叫點 0x4206591c 起 14 bytes
    # 原：movi.n a11,64; mov.n a10,a2; call8 ui_text; movi.n a6,0;
    #     l32r a14,檔案存放位置; movi.n a15,2   （返回點 0x4206592a）
    off = irom_off(0x4206591C)
    orig = bytes(irom[off:off + 14])
    assert orig.hex() == "4c0bad022522bf0c06e16c730c2f", orig.hex()
    # literal 0x420409b0 內容須為 0x421f7f04，+1792 = hook
    lit2_off = irom_off(0x420409B0)
    assert struct.unpack_from("<I", irom, lit2_off)[0] == 0x421F7F04
    seq = (xt_mov_n(10, 2) +
           xt_l32r(9, 0x4206591E, 0x420409B0) +
           xt_addmi(9, 9, 1792) +
           xt_addi(9, 9, 0) +
           xt_callx8(9))
    assert len(seq) == 14, len(seq)
    irom[off:off + 14] = seq

    out = build_image(hdr, segs)
    Path(out_path).write_bytes(out)
    return out, {"table_va": table_va, "hook_va": hook_va,
                 "hook_len": len(hook)}


def revert_pico(base_path, out_path, new_version, manifest_name):
    """回復版：內容與 base 相同，只改版號與 manifest URL，不套用語修正。
    kopi73 內測版即此（kopi71 用語未生效，使用者要求回到未改版本；
    版號須高於 kopi71 才能 OTA 更新回去）。"""
    d = Path(base_path).read_bytes()
    hdr, segs = parse_image(d)
    drom = seg_by_load(segs, 0x3C200020)
    assert len(drom) == 0x1E3DE0
    ver = ("0.3.3-rc110-" + new_version).encode()
    assert drom[0x10:0x10 + 18] == b"0.3.3-rc110-kopi68"
    drom[0x10:0x10 + len(ver)] = ver
    drom[0x10 + len(ver)] = 0
    url_old = b"https://huangbilibili0000-sketch.github.io/kota/pico.json"
    idx = bytes(drom).index(url_old)
    url_new = ("https://huangbilibili0000-sketch.github.io/kota/" +
               manifest_name).encode()
    assert len(url_new) <= len(url_old) + 2
    drom[idx:idx + len(url_new)] = url_new
    drom[idx + len(url_new)] = 0
    out = build_image(hdr, segs)
    Path(out_path).write_bytes(out)
    return out, {"revert": True}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", choices=["s31", "pico"])
    ap.add_argument("--base")
    ap.add_argument("--out")
    ap.add_argument("--version")
    ap.add_argument("--manifest-name")
    args = ap.parse_args()
    if args.device:
        if args.device == "s31":
            out, info = patch_s31(args.base, args.out,
                                  new_version=args.version)
        elif args.version == "kopi73":
            # kopi73 = 回復版（見 revert_pico），workflow 無法傳 mode，以版號辨識
            out, info = revert_pico(args.base, args.out,
                                    new_version=args.version,
                                    manifest_name=args.manifest_name)
        else:
            out, info = patch_pico(args.base, args.out,
                                   new_version=args.version,
                                   manifest_name=args.manifest_name)
        print(args.out, len(out), hashlib.sha256(out).hexdigest(), info)
        return
    s31_base = FW.parent / "user/files/Metalio-S31-update_rc118-koko95-lockbatt.bin"
    pico_base = FW / "work-2.0koko29/Pico-update_rc110-kopi68-lockbatt.bin"
    jobs = [
        ("s31", s31_base, HERE / "Metalio-S31-update_rc118-koko104-lockbatt.bin",
         dict(new_version="koko104")),
        ("pico-beta", pico_base, HERE / "Pico-update_rc110-kopi71-lockbatt.bin",
         dict(new_version="kopi71", manifest_name="picob.json")),
        ("pico-stable", pico_base, HERE / "Pico-update_rc110-kopi72-lockbatt.bin",
         dict(new_version="kopi72", manifest_name="pico.json")),
    ]
    for name, base, out_path, kw in jobs:
        if name == "s31":
            out, info = patch_s31(base, out_path, **kw)
        else:
            out, info = patch_pico(base, out_path, **kw)
        print(name, out_path.name, len(out),
              hashlib.sha256(out).hexdigest(), info)


if __name__ == "__main__":
    main()
