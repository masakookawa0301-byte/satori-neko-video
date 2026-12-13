"""煩悩の天ぷら 試作3. All music and Foley are synthesized here, in seconds."""
from pathlib import Path
import sys

import numpy as np
from scipy import signal
from scipy.io.wavfile import write

RATE = 48000
DURATION = 45.5
OUT = Path(__file__).resolve().parents[3] / '素材/05_天ぷら/音'
rng = np.random.default_rng(503)
mix = np.zeros((round(RATE * DURATION), 2))
score = np.zeros_like(mix)


def t(length):
    return np.arange(round(length * RATE)) / RATE


def add(at, wave, gain, pan=0., bus=mix):
    i = round(at * RATE)
    out = bus[i:i + len(wave)]
    out += gain * wave[:len(out), None] * np.sqrt([1 - pan, 1 + pan])


def noise(x, low, high):
    sos = signal.butter(2, (low, high), 'bandpass', fs=RATE, output='sos')
    y = signal.sosfilt(sos, rng.standard_normal(len(x)))
    return y / (y.std() + 1e-8)


def sin(cycles):
    return np.sin(2 * np.pi * cycles)


def env(x, attack, decay):
    return -np.expm1(-x / attack) * np.exp(-x / decay) * np.minimum(1, (x[-1] - x) / .005)


def fade(x, a, b):
    return np.minimum(1, x / a) * np.minimum(1, (x[-1] - x) / b)


def puff(at, length, low, high, gain, pan=0.):
    x = t(length)
    add(at, noise(x, low, high) * sin(.5 * x / length)**1.6, gain, pan)


def drop(at, freq, length, gain, pan=0.):
    x = t(length)
    p = freq * x * (.62 + .66 * x / length)
    add(at, (sin(p) + .23*sin(2*p)) * env(x, .0018, length*.24), gain, pan)


def knock(at, freq, gain, pan=0., decay=.057):
    x = t(6*decay)
    y = sin(freq*x) + .43*sin(freq*2.74*x) + .2*sin(freq*4.12*x)
    y += noise(x, 520, 5700) * np.exp(-x*160)
    add(at, y * env(x, .0008, decay), gain, pan)


def koto(at, note, gain, decay=1., pan=-.23):
    x = t(4*decay)
    freq = 440 * 2**((note-69)/12)
    phase = freq * (x + .00073*(1-np.exp(-x/.026)) + .00008*sin(4.9*x))
    y = sum(a*sin(phase*k*(1+.00019*k*k)+.045*k) * np.exp(-x*(.76+.68*k)/decay)
            for k, a in enumerate([1., .49, .23, .28, .08, .055, .081, .039], 1))
    y += .28*noise(x, 1150, 6500) * np.exp(-x*160)
    add(at, y*fade(x, .002, .23), gain, pan, score)


def flute(at, note, dur, gain):
    x = t(dur)
    f = 440 * 2**((note-69)/12)
    ph = np.cumsum(f*(1-.052*np.exp(-19*x)+.004*sin(4.9*x))) / RATE
    breath = .064*noise(x, 520, 4300)
    y = sin(ph) + .22*sin(2*ph) + .069*sin(3*ph) + breath
    add(at, y*fade(x, .18, .37)*(1+.044*sin(4.9*x)), gain, .28, score)


def music():
    # Five-note motif, leaving space for the frying and the split.
    for start, notes in [
        (0, [(0, 50), (.085, 69), (.84, 72), (1.31, 69), (2.1, 65), (3.13, 62)]),
        (4, [(.22, 53), (1.54, 57), (2.13, 62), (2.8, 65), (3.19, 69)]),
        (9.6, [(0, 50), (.25, 62), (.67, 65), (1.96, 69), (2.61, 67), (3.26, 62),
               (4.01, 57), (5.14, 65), (5.5, 67), (5.86, 69)]),
        (16.4, [(0, 50), (1.3, 62), (1.81, 65), (2.42, 67), (3.6, 57), (4.57, 69),
                (4.72, 72), (4.85, 77), (6.4, 69), (7.5, 62)]),
        (34.35, [(0, 65), (.84, 62), (1.65, 57)]),
        (37.5, [(0, 50), (.1, 69), (.96, 72), (1.47, 69), (2.43, 65), (3.44, 62),
                (4.67, 57), (5.34, 50), (5.43, 62)])]:
        for offset, note in notes:
            level = .072 if start >= 34 else .094
            koto(start+offset, note, level * (.8 if note >= 70 else 1),
                 1.54 if start >= 37 else 1.07, .19 if note < 60 else -.24)
    for args in [(1.42, 62, 2.1, .035), (11.73, 65, 1.28, .032),
                 (13.03, 62, 1.09, .034), (17.17, 69, 1.82, .034),
                 (21.26, 72, 1.28, .027), (22.55, 69, 1.56, .034),
                 (39.05, 65, 1.18, .023), (40.28, 62, 2.86, .028)]:
        flute(*args)
    score[:] *= .78
    mix[:] += score
    for seconds, level in [(.071, .17), (.143, .12), (.236, .078), (.367, .04)]:
        n = round(seconds*RATE)
        mix[n:] += level*score[:-n, ::-1]


def town():
    puff(0, .28, 410, 2300, .023)
    knock(.026, 378, .045, -.1, .021)
    for p in (-.75, .75):
        puff(3.89, 4.16, 130, 860, .006, p)
    # Far temple bell. A descending breath comes from the window on the right.
    x = t(3.3)
    add(4.03, (sin(326*x)+.5*sin(329*x)+.19*sin(871*x))*env(x,.035,.86), .024, -.6)
    x = t(1.14)
    phase = np.cumsum(96 + 82*np.exp(-x*2.1)) / RATE
    voice = sum(sin(k*phase)*a for k,a in enumerate([.41,.5,.47,.85,.41,.19],1))
    y = voice*np.exp(-3*x) + .51*noise(x,390,810) + .27*noise(x,1090,2100)
    add(4., y*env(x,.087,.46)*fade(x,.04,.38), .079, .53)
    # One breath grows rounder in three connected pulses.
    x = t(2.7)
    freq = np.interp(x, [0,.47,.61,1.28,1.49,2.44,2.7], [177,299,247,395,336,583,518])
    ph = np.cumsum(freq*(1+.018*sin(x*6.3))) / RATE
    y = sin(ph)+.28*sin(2*ph)+.1*sin(3*ph)+.19*noise(x,500,1700)
    y *= fade(x,.14,.22) * (.7 + .21*sin(x*1.23) + .18*x/2.7)
    add(4.8, y, .055, .13)
    for at, f in [(4.8,440),(5.44,338),(6.33,260),(7.34,180)]:
        drop(at, f, .205, .073, .19)
    x = t(.91)
    add(8., (noise(x,90,520)+.27*noise(x,600,3600)+.42*sin(725*x-344*x*x))
        * (x/.91)**1.45*fade(x,.05,.03), .105, .08)
    x = t(1.12)
    boom = sin(51*x+3.1*(1-np.exp(-x*40)))+.37*sin(105*x)
    add(8.9, boom*env(x,.0018,.221), .51)
    add(8.9, (noise(x,70,730)+.27*noise(x,1200,6000))*env(x,.001,.082), .26)
    for at, f, v in [(9.14,119,.18),(9.37,161,.09),(9.52,204,.043)]:
        drop(at, f, .245, v)


def batter():
    knock(10.66, 469, .07, -.31)
    puff(10.69, .46, 260, 1350, .04, -.35)
    x = t(1.8)
    stream = noise(x, 180, 825) + .33*noise(x, 820, 3500)
    add(11., stream*env(x,.008,.45)*(.9+.19*sin(7*x)), .112)
    drop(11., 146, .33, .215)
    for _ in range(100):
        d = rng.exponential(.32)
        drop(11.+d, rng.uniform(320,1870), rng.uniform(.036,.096),
             .046*np.exp(-d), rng.uniform(-.64,.64))
    # Thick, slowly breaking ribbons of batter.
    x = t(1.19)
    f = 329 - 203*x + 44*sin(2.65*x)
    phase = np.cumsum(f)/RATE
    y = sin(phase) + .33*sin(phase*2) + .61*noise(x, 260, 690)
    add(14., y*fade(x,.11,.34), .043, .06)
    for at, f, v, p in [(14.,253,.099,-.32),(14.54,318,.081,.21),
                        (15.11,201,.127,-.14),(15.38,436,.054,.31)]:
        drop(at, f, .22, v, p)


def frying():
    # Sizzle bed, two independent sides of the pan. Duck under the droplets.
    x = t(8.)
    curve = np.interp(x, [0,.017,.34,1.3,3.8,4.96,5.24,7.3,8],
                      [0,1.6,1.15,.81,.72,.73,.33,.21,0])
    for side in [-.69, .69]:
        y = .57*noise(x, 230, 1370) + .8*noise(x, 1700, 8950)
        mod = np.clip(1 + .14*noise(x, 9, 50) + .17*noise(x, 77, 255), .14, 1.87)
        add(16., y*mod*curve, .033, side)
    for _ in range(1470):
        d = rng.uniform(0,7.96)
        a = rng.uniform(.008,.079)*curve[round(d*RATE)]
        p = rng.uniform(-.78,.78)
        x = t(rng.uniform(.004,.028))
        f = rng.uniform(680,4750)
        y = sin(f*x*(.86+.33*x/x[-1])) + .7*noise(x,2200,10600)
        add(16+d, y*env(x,.00018,x[-1]/6), a, p)
    knock(21., 1117, .108, -.27)
    puff(21., .49, 370, 1980, .044)
    for at, f, p in [(21.37,621,-.35),(21.53,950,.13),(21.91,733,.42),
                     (22.33,556,-.12),(22.89,821,.14),(23.58,641,-.22)]:
        drop(at, f, .105, .101, p)
        puff(at,.061, 1900, 6000, .022, p)
    # Little high glints.
    for at, f in [(21.49, 1760), (21.69, 2637)]:
        x = t(1.57)
        add(at, (sin(f*x)+.33*sin(2.74*f*x))*env(x,.003,.263), .034, .41)


def crunch(at, size, level):
    # Fracture, brittle high layer, then individual flakes. No sampled audio.
    for dt, gain, pitch in [(0,1,385),(.021,.74,566),(.059,.67,811),(.104,.36,980)]:
        x = t(.15*size)
        y = (noise(x, 540, 2160) + .78*noise(x, 3050, 11200) + .47*sin(x*pitch))
        add(at+dt*size, y*env(x,.00038,.013*size), .231*gain*level, -.05)
    for _ in range(114):
        delay = min(.45, rng.exponential(.099))
        x = t(rng.uniform(.005,.042))
        y = noise(x, rng.uniform(1250,4700),rng.uniform(5700,13200))
        add(at+size*delay, y*env(x,.0002,x[-1]*.17),
            rng.uniform(.023,.142)*level*np.exp(-4*delay), rng.uniform(-.59,.59)*size)
    for i in range(7):
        knock(at+size*(.189+.045*i+rng.uniform(0,.03)), rng.uniform(962,2671),
              .048*level*(1-i/8), rng.uniform(-.57,.57), .013)


def reveal():
    knock(24.73, 813, .071, -.23)
    knock(24.79, 1044, .05, -.11)
    puff(25.35, .32, 328, 1800, .013)
    crunch(26., 1., 1.13)
    knock(26., 211, .24, .02, .062)
    # Soft landing in the hollow shell.
    knock(27.5, 216, .131, .23, .08)
    drop(27.512, 370, .164, .175, .22)
    drop(27.656, 557, .089, .046, .27)
    puff(28.05, .54, 770, 2750, .007, .24)
    puff(32.62, .57, 420, 1940, .013, -.16)
    crunch(33.6, .64, .68)
    for at, level in [(34.02,.27), (34.47,.19), (34.97,.115)]:
        crunch(at, .41, level)
        drop(at+.05, 182, .089, level*.12, -.16)


def night():
    x = t(8.)
    for p in [-.74,.74]:
        add(37.5, noise(x, 141, 1180)*fade(x,.52,1.6), .0033, p)
    for p, freq, start, count in [(-.59,3860,.17,5), (.64,3160,.73,3)]:
        while start < 7.4:
            for i in range(count):
                x = t(.063)
                ph = (freq+rng.normal(0,32))*x + 937*x*x
                y = (sin(ph)+.17*sin(1.98*ph))*(.73+.27*sin(93*x))
                add(37.5+start+.082*i, y*sin(.5*x/.063)**2, .010, p)
            start += rng.uniform(1.03,1.84)
    for at in (37.97,41.22):
        puff(at,1.11,380,870,.008,-.36)
        puff(at+1.29,1.43,260,610,.009,-.29)


def render(dest):
    music()
    town()
    batter()
    frying()
    reveal()
    night()
    for delay, level in [(.023,.086),(.053,.058),(.089,.032)]:
        k = round(delay*RATE)
        mix[k:] += mix[:-k, ::-1]*level
    # Cut AFTER the room reflections, keeping the whole three-second pause digital black.
    x = t(DURATION)
    mix[:] *= (fade(x,.016,.99)*np.interp(x,[29.29,29.5,32.5,32.59],[1,0,0,1]))[:,None]
    master = .79*np.tanh(mix*2.58)
    pcm = np.rint(master*32767).astype('<i2')
    assert pcm.shape == (2184000, 2) and not pcm[1416000:1560000].any()
    dest.mkdir(parents=True, exist_ok=True)
    write(dest/'sound.wav', RATE, pcm)


if __name__ == '__main__':
    render(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT)
