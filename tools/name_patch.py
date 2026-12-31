"""Build the Vita3K code patch for the Latin name keyboard.

The compiled scripts live in an encrypted module, so nothing in it is edited or shipped. This tool
writes a cheat file with ARM writes for the loaded module, each group guarded by an untouched word
from the same routine. Offsets are relative to segment 0 of MonoAssembliesPSP2 and SHA-independent
of the English data. Without the file the game keeps its original four-letter entry.
"""
import argparse
import struct
from scenario import BUILD, QA, WORK, check
from name_entry import GRID, TAIL

BASE = 0x82F00000
NAME = "PCSG01042.psv"
CONDITIONS = {"":14,"eq":0,"ne":1,"cs":2,"cc":3,"ge":10,"lt":11,"gt":12,"le":13}

# Routines in the compiled assembly
SUBSTRING, CONCAT, EQUALS, SET_ACTIVE = 0x1AD8F0, 0x1AD900, 0x1AD570, 0x1AD7B0
NAME_UPDATE, SET_TEXT = 0x74284, 0x74500
GET, SET = 0x174, 0x170


class Code:
    """Emit instructions at an address. Branch targets may be labels defined later."""

    def __init__(self, start, limit):
        self.start = self.at = start
        self.limit = limit
        self.words = []
        self.labels = {}
        self.fixes = []

    def raw(self, word):
        self.words.append(word)
        self.at += 4
        check(self.at<=self.limit,f"Code overflow at {self.start:#x}")

    def label(self, name):
        self.labels[name] = self.at

    def data(self, op, rd, rn, value, s=0, cond="", reg=False):
        if not reg:
            for turn in range(0,32,2):
                part = ((value<<turn)|(value>>(32-turn)))&0xffffffff if turn else value
                if part<256:
                    value = (turn//2)<<8|part
                    break
            else:
                raise SystemExit(f"Unencodable immediate {value:#x}")
        self.raw(CONDITIONS[cond]<<28|(0 if reg else 1)<<25|op<<21|s<<20|rn<<16|rd<<12|value)

    def mov(self, rd, value, cond=""): self.data(13,rd,0,value,cond=cond)
    def movr(self, rd, rm, cond=""): self.data(13,rd,0,rm,cond=cond,reg=True)
    def add(self, rd, rn, value): self.data(4,rd,rn,value)
    def addr(self, rd, rn, rm): self.data(4,rd,rn,rm,reg=True)
    def sub(self, rd, rn, value, s=0): self.data(2,rd,rn,value,s=s)
    def cmp(self, rn, value): self.data(10,0,rn,value,s=1)
    def cmpr(self, rn, rm): self.data(10,0,rn,rm,s=1,reg=True)

    def move(self, load, size, rt, rn, offset, cond=""):
        up = offset>=0
        offset = abs(offset)
        check(offset<4096,"Offset out of range")
        self.raw(CONDITIONS[cond]<<28|0x05000000|up<<23|(size==1)<<22|load<<20|rn<<16|rt<<12|offset)

    def ldr(self, rt, rn, offset=0, cond=""): self.move(1,4,rt,rn,offset,cond)
    def str(self, rt, rn, offset=0, cond=""): self.move(0,4,rt,rn,offset,cond)
    def strb(self, rt, rn, offset=0): self.move(0,1,rt,rn,offset)
    def ldrh(self, rt, rn, offset=0): self.raw(0xE1D000B0|rn<<16|rt<<12|(offset>>4)<<8|offset&15)
    def strh(self, rt, rn, offset=0): self.raw(0xE1C000B0|rn<<16|rt<<12|(offset>>4)<<8|offset&15)
    def movw(self, rd, value): self.raw(0xE3000000|(value>>12)<<16|rd<<12|value&0xfff)
    def movt(self, rd, value): self.raw(0xE3400000|(value>>12)<<16|rd<<12|value&0xfff)
    def ret(self, cond=""): self.raw(CONDITIONS[cond]<<28|0x012FFF1E)
    def nop(self): self.raw(0xE1A00000)

    def literal(self, rt, address, cond=""):
        """Load an address word that the original code already holds."""
        self.ldr(rt,15,address-(self.at+8),cond)

    def branch(self, target, cond="", link=False):
        self.fixes.append((len(self.words),self.at,target,cond,link))
        self.raw(0)

    def call(self, target): self.branch(target,link=True)

    def virtual(self, slot):
        """Call a virtual method on r0 through its table."""
        scratch = 2
        self.ldr(scratch,0)
        self.movr(14,15)
        self.ldr(15,scratch,slot)

    def finish(self):
        for index,at,target,cond,link in self.fixes:
            target = self.labels[target] if isinstance(target,str) else target
            distance = (target-at-8)>>2
            check(-(1<<23)<=distance<1<<23,"Branch out of range")
            self.words[index] = CONDITIONS[cond]<<28|(0xB if link else 0xA)<<24|distance&0xffffff
        return {self.start+4*i:w for i,w in enumerate(self.words)}


def start():
    """NameInput.Start: read the keyboard from the scene, then open it for good."""
    c = Code(0x72284,0x7252C)
    c.ldr(0,7,0x30)
    c.virtual(GET)
    c.str(0,7,0x58)
    c.movr(4,0)
    def piece(at, length, *fields):
        c.movr(0,4)
        c.mov(1,at)
        c.mov(2,length)
        c.call(SUBSTRING)
        for field in fields:
            c.str(0,7,field)
    # 0x34 plain letters, 0x38 and 0x18 English default, 0x3c original default, 0x40 cursor,
    # 0x44 and 0x48 the prompt around the name
    default = len(GRID)
    original = default+7
    piece(default,6,0x38,0x18)
    piece(original,3,0x3C)
    piece(original+4,1,0x40)
    piece(original+6,5,0x44)
    piece(original+12,15,0x48)
    piece(0,default,0x34)
    c.add(1,0,12)
    c.mov(2,default)
    c.label("next")
    c.ldrh(3,1)
    c.mov(12,0xFF00)
    c.cmpr(3,12)
    c.branch("plain","lt")
    c.sub(3,3,0xFE00)
    c.sub(3,3,0xE0)
    c.strh(3,1)
    c.label("plain")
    c.add(1,1,2)
    c.sub(2,2,1,s=1)
    c.branch("next","ne")
    c.mov(3,0x20)
    c.add(1,0,12+2*GRID.index("SP"))
    c.strh(3,1)
    # Keep a name typed earlier in this run, or show the English default
    c.literal(5,0x7254C)
    c.ldr(5,5)
    c.ldr(0,5)
    c.ldr(1,0,8)
    c.cmp(1,0)
    c.branch("default","eq")
    c.ldrh(1,0,12)
    c.cmp(1,0x3000)
    c.branch("keep","lt")
    c.label("default")
    c.ldr(0,7,0x38)
    c.str(0,5)
    c.label("keep")
    c.mov(0,1)
    c.strb(0,7,0x6C)
    c.ldr(0,7,0x28)
    c.mov(1,1)
    c.call(SET_ACTIVE)
    c.ldr(0,7,0x2C)
    c.mov(1,0)
    c.strb(1,0,0x4C)
    c.movr(0,7)
    c.call(SET_TEXT)
    c.movr(0,7)
    c.call(NAME_UPDATE)
    c.branch(0x726EC)
    return c.finish()


def update():
    """NameUpDate: print the whole name in one piece and hide the four slots."""
    c = Code(0x74298,0x7432C)
    c.literal(6,0x7432C)
    c.ldr(6,6)
    c.ldr(6,6)
    c.ldr(0,6,8)
    c.cmp(0,12)
    c.branch("full","ge")
    c.movr(0,6)
    c.ldr(1,7,0x40)
    c.call(CONCAT)
    c.movr(6,0)
    c.label("full")
    c.ldr(0,7,0x1C)
    c.ldr(0,0,0x10)
    c.movr(1,6)
    c.virtual(SET)
    c.branch(0x7440C)
    out = c.finish()
    skip = Code(0x74458,0x7445C)
    skip.branch(0x744C8)
    return out|skip.finish()


def main_loop():
    """NameInput.Main: 14 columns, 12 letters and a keyboard that stays open."""
    out = {}
    def patch(at, *build):
        c = Code(at,at+4*len(build))
        for step in build:
            step(c)
        out.update(c.finish())
    patch(0x72DF4,lambda c:c.mov(2,15))
    patch(0x73D90,lambda c:c.mov(2,15))
    # The SP key is two letters wide
    patch(0x72E00,lambda c:c.mov(5,1),lambda c:c.cmp(4,GRID.index("SP")),lambda c:c.mov(5,2,"eq"),
          lambda c:c.nop(),lambda c:c.nop())
    patch(0x72E74,lambda c:c.movr(2,5))
    patch(0x72EA4,lambda c:c.movr(2,5))
    patch(0x72F40,lambda c:c.cmp(0,12))
    patch(0x73DE4,lambda c:c.branch(0x728B4))
    patch(0x73E1C,lambda c:c.ldr(3,7,0x34))
    patch(0x73E60,lambda c:c.branch(0x741F0))
    patch(0x73F24,lambda c:c.nop())
    patch(0x74150,lambda c:c.nop())
    # A name cannot begin with a space. This is unused grid code.
    c = Code(0x728B4,0x728E8)
    c.ldr(1,11,0x88)
    c.cmp(1,GRID.index("SP"))
    c.branch("accept","ne")
    c.literal(0,0x72F30)
    c.ldr(0,0)
    c.ldr(0,0)
    c.ldr(0,0,8)
    c.cmp(0,0)
    c.branch(0x72F48,"eq")
    c.label("accept")
    c.ldr(2,7,12)
    c.branch(0x73DE8)
    return out|c.finish()


def cursor():
    """Column 14 exists on the lower three rows. The hidden kana cursor stays still."""
    out = Code(0x74768,0x7476C)
    out.ret()
    out = out.finish()
    c = Code(0x75598,0x7559C)
    c.branch(0x75648)
    out.update(c.finish())
    c = Code(0x755F4,0x75608)
    c.ldr(0,7,0x20)
    c.ldr(1,7,0x24)
    c.data(3,1,1,1,s=1)          # rsbs: carry on the upper two rows
    c.data(6,0,0,12,s=1)         # sbcs: zero in the last column of this row
    c.nop()
    out.update(c.finish())
    c = Code(0x7578C,0x75790)
    c.branch(0x72900)
    out.update(c.finish())
    c = Code(0x72900,0x72940)
    c.ldr(0,7,0x24)
    c.cmp(0,2)
    c.branch("move","ne")
    c.ldr(0,7,0x20)
    c.cmp(0,13)
    c.branch(0x757CC,"eq")
    c.label("move")
    c.ldr(2,7,12)
    c.branch(0x75790)
    out.update(c.finish())
    c = Code(0x757D4,0x757F8)
    c.ldr(1,7,0x10)
    c.ldr(2,7,0x20)
    c.ldr(1,1,0x10)
    c.mov(3,44)
    c.raw(0xE0030392)            # mul r3, r2, r3
    c.addr(1,1,3)
    for _ in range(3):
        c.nop()
    out.update(c.finish())
    return out


def confirm():
    """Store the original default for Hinako, so voiced lines and older saves still match."""
    c = Code(0x160FB4,0x160FB8)
    c.branch(0x72944)
    out = c.finish()
    # Take both parts of the prompt from the form
    for at,register,rn,offset in [(0x160F0C,0,7,12),(0x160F18,0,0,0x44),(0x160F30,2,7,12),(0x160F3C,2,2,0x48)]:
        c = Code(at,at+4)
        c.ldr(register,rn,offset)
        out.update(c.finish())
    c = Code(0x72944,0x72984)
    c.str(1,0)
    c.movr(8,0)
    c.movr(0,1)
    c.ldr(1,7,12)
    c.ldr(1,1,0x38)
    c.call(EQUALS)
    c.cmp(0,0)
    c.ldr(0,7,12)
    c.ldr(1,0,0x3C,"ne")
    c.str(1,8,0,"ne")
    c.branch(0x160FB8)
    out.update(c.finish())
    return out


def saves():
    """Save list: English default name, family name for short names and the time of day in words."""
    texts = 0x166394             # Hinako, Morning, Evening and the family name in order
    out = {}
    for at,word,offset in [(0x165FB0,texts,4),(0x165FC8,0x165E60,0),(0x165FE0,texts,8),(0x165FF8,0x165E8C,0)]:
        c = Code(at,at+4)
        c.literal(0,word)
        out.update(c.finish())
        c = Code(at+12,at+16)
        c.ldr(0,0,offset)
        out.update(c.finish())
    c = Code(0x16638C,0x166390)
    c.branch(0x166424)           # Skip the developer log
    out.update(c.finish())
    c = Code(0x166398,0x166424)
    c.ldr(3,7,0x10)
    c.ldr(3,3,8)
    c.ldr(3,3,8)
    c.cmp(3,6)
    c.ldr(2,2,0,"gt")
    c.literal(2,texts,"le")
    c.ldr(2,2,12,"le")
    c.ret()
    c.label("given")
    c.ldr(2,1,8)
    c.ldr(3,2,8)
    c.cmp(3,3)
    c.ret("ne")
    default = TAIL[7:10]
    c.ldr(3,2,12)
    c.movw(12,ord(default[0]))
    c.movt(12,ord(default[1]))
    c.cmpr(3,12)
    c.ret("ne")
    c.ldrh(3,2,16)
    c.movw(12,ord(default[2]))
    c.cmpr(3,12)
    c.ret("ne")
    c.literal(2,texts)
    c.ldr(2,2)
    c.ret()
    given = c.labels["given"]
    out.update(c.finish())
    for at,target in [(0x166068,0x166398),(0x166228,0x166398),(0x166084,given),(0x166244,given)]:
        c = Code(at,at+4)
        c.call(target)
        out.update(c.finish())
    return out


# Name, writes, untouched word that must hold before the group applies
GROUPS = [("Start",start,0x72258+4,0xE92D59F0),("Name",update,0x74288,0xE92D59E0),
          ("Main",main_loop,0x72878,0xE92D59F0),("Cursor",cursor,0x7513C,0xE92D5980),
          ("Confirm",confirm,0x160E38,0xE92D5980),("Saves",saves,0x165770,0xE92D59F0)]


def words(snapshot=None):
    """All groups as (name, guard address, guard word, writes)."""
    rows = []
    seen = set()
    for name,build,guard,value in GROUPS:
        writes = build()
        check(not seen&writes.keys() and guard not in writes,"Overlapping patch")
        seen |= writes.keys()
        if snapshot:
            value = struct.unpack_from("<I",snapshot,guard)[0]
        rows.append((name,guard,value,writes))
    check(not any(g in seen for _,g,_,_ in rows),"Guard is patched")
    return rows


def render():
    lines = [f"# PCSG01042 Kenka Bancho Otome - My Perfect Honey, English name entry {BUILD}","",
             "_V1 English name entry"]
    for name,guard,value,writes in words():
        check(value is not None,"Missing guard for "+name)
        items = sorted(writes.items())
        for i in range(0,len(items),64):
            part = items[i:i+64]
            # 32-bit equality guard for the next codes
            lines.append(f"$D2{len(part):02X} {BASE+guard:08X} {value:08X}")
            lines += [f"$A200 {BASE+at:08X} {word:08X}" for at,word in part]
    return "\r\n".join(lines)+"\r\n"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    text = render()
    print(NAME,text.count("$A200"),"instructions",text.count("$D2"),"guards")
    if args.write:
        path = QA/"vita3k"/NAME
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(text.encode("ascii"))


if __name__=="__main__":
    main()
