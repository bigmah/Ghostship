from m64lib import *
# Demo: 8-bar jaunty tune, G major, banks 22 (grass: brass/organ/bass/drums) + 25 (credits: harmonica, piano, flute) + 0E (strings)
s = Song(tempo=124, banks=["22", "25", "0E"], volume=75)
s.instrument("bass",  6, bank=0, vol=105, pan=64, reverb=5,  prio=6)
s.instrument("piano", 4, bank=1, vol=90,  pan=48, reverb=15, prio=4)
s.instrument("lead",  0, bank=1, vol=105, pan=72, reverb=25, prio=8, vib=(40, 12, 20))
s.instrument("str",   0, bank=2, vol=62,  pan=64, reverb=40, prio=3)
s.instrument("hat",  10, bank=0, vol=80,  pan=84, prio=3)
s.instrument("drums", bank=0, vol=112, prio=7, ch=9, drums={"kick": 15, "snare": 19, "tamb": 33, "tom": 22})
i = s.section("intro", 2); a = s.section("A", 8)
i["drums"].grid("kick", "x... .... x... .... x... .... x.x. x...").grid("snare", ".... x... .... x... .... x... .... x.xx", voice=1)
i["bass"].play("G2/4 r/8 D2/8 G2/4 D2 | G2/4 r/8 D2/8 G2/8 A2 B2 D3 |")
ch = [("G", "B3 D4 G4"), ("Em", "B3 E4 G4"), ("C", "C4 E4 G4"), ("D", "A3 D4 F#4")] * 2
root = {"G": "G2", "Em": "E2", "C": "C2", "D": "D2"}
for k, (c, v) in enumerate(ch):
    n = midi(root[c]); vs = v.split()
    a["bass"].note(n, "4.", 100, .85).note(n + 7, "8", 88, .7).note(n + 12, "4", 96, .7).note(n + 7, "4", 90, .7)
    for b in range(4): a["piano"].rest("8").chord(vs, "8", 80, .55)
    a["str"].chord(vs, "1", 70)
a["lead"].play("v100 g92 G4/8 A4 B4/4 D5 B4/8 A4 | G4/4. E4/8 G4/2 | E4/8 G4 C5/4 B4/8 A4 G4/4 | A4/2. r/4 | G4/8 A4 B4/4 D5 G5/8 F#5 | E5/4. D5/8 B4/2 | C5/8 B4 A4/4 G4/8 A4 F#4/4 | G4/2. r/4 |")
a["hat"].grid("F#2", "x.x.x.x.x.x.x.x." * 8)
a["drums"].grid("kick", "x.....x.x......." * 8).grid("snare", "....x.......x..o" * 8, voice=1)
a["str"].ramp("vol", 0, 8, 40, 75)
s.play("intro", "A", "A", loop="A")
if __name__ == "__main__":
    d = s.build(); open(HERE + "/demo.m64", "wb").write(d); print(len(d), "bytes", s.seconds(), "s")
    print(verify(d, "demo", quiet=True)); a_ = s.render(HERE + "/wav/demo.wav", seconds=50); print(Engine.last); print(stats(a_))
    open(HERE + "/demo_seq.inc.c", "w").write(s.to_c("gSeqDemo"))
