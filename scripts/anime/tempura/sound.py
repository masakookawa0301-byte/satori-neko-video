"""煩悩の天ぷら 試作4. All music and Foley are synthesized here, in seconds."""
from pathlib import Path
import sys

import numpy as np
from scipy import signal
from scipy.io.wavfile import write

RATE = 48000
DURATION = 51.5
OUT = Path(__file__).resolve().parents[3] / '素材/05_天ぷら/音'
rng = np.random.default_rng(504)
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
        (4, [(.22, 53), (1.54, 57), (2.42, 62), (3.35, 65), (4.02, 69), (5.04, 50)]),
        (11.62, [(0, 50), (.25, 62), (.67, 65), (1.96, 69), (3.04, 67), (3.50, 62),
               (4.01, 57), (5.14, 65), (5.5, 67), (5.86, 69)]),
        (18.96, [(0, 50), (.67, 62), (1.19, 65), (3.74, 67), (4.48, 69),
                 (5.8, 57), (6.6, 65), (7.97, 69), (8.12, 72), (8.25, 77),
                 (9.76, 69), (10.87, 62)]),
        (40.35, [(0, 65), (.84, 62), (1.65, 57)]),
        (43.5, [(0, 50), (.1, 69), (.96, 72), (1.47, 69), (2.43, 65), (3.44, 62),
                (4.67, 57), (5.34, 50), (5.43, 62)])]:
        for offset, note in notes:
            level = .072 if start >= 34 else .094
            koto(start+offset, note, level * (.8 if note >= 70 else 1),
                 1.54 if start >= 43 else 1.07, .19 if note < 60 else -.24)
    for args in [(1.42, 62, 2.1, .035), (13.73, 65, 1.28, .032),
                 (15.03, 62, 1.09, .034), (23.17, 69, 1.82, .034),
                 (27.26, 72, 1.28, .027), (28.55, 69, 1.56, .034),
                 (45.05, 65, 1.18, .023), (46.28, 62, 2.86, .028)]:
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
        puff(4., 6.04, 130, 860, .006, p)
    # Far temple bell. A descending breath comes from the window on the right.
    x = t(3.3)
    add(4.03, (sin(326*x)+.5*sin(329*x)+.19*sin(871*x))*env(x,.035,.86), .024, -.6)
    x = t(1.14)
    phase = np.cumsum(96 + 82*np.exp(-x*2.1)) / RATE
    voice = sum(sin(k*phase)*a for k,a in enumerate([.41,.5,.47,.85,.41,.19],1))
    y = voice*np.exp(-3*x) + .51*noise(x,390,810) + .27*noise(x,1090,2100)
    add(4., y*env(x,.087,.46)*fade(x,.04,.38), .079, .53)
    # The fish clears the wall. Move the breath from the right window to centre.
    x = t(4.5)
    u = x / 4.5
    freq = np.interp(x, [0,.77,1.1,2.24,2.45,3.83,4.34,4.5],
                     [186,302,239,393,330,543,512,415])
    ph = np.cumsum(freq*(1 + .016*sin(x*6.3))) / RATE
    body = sin(ph) + .26*sin(2*ph) + .12*sin(3*ph) + .23*noise(x,490,1680)
    body += u**1.8 * (sin(.5*ph) + .49*sin(.25*ph))
    body *= fade(x,.13,.26) * (.65 + .20*sin(x*.84) + .08*u)
    add(5., body*(1-u), .051, .64)
    add(5., body*u, .051, 0.)
    for at, f, pos in [(5.,503,.61),(6.12,381,.37),(7.39,268,.15),(9.24,163,.03)]:
        drop(at, f, .231, .083, pos)
    x = t(.92)
    add(10., (noise(x,90,520)+.27*noise(x,600,3600)+.42*sin(725*x-344*x*x))
        * (x/.92)**1.45*fade(x,.05,.024), .105, .08)
    x = t(1.12)
    boom = sin(51*x+3.1*(1-np.exp(-x*40)))+.37*sin(105*x)
    add(10.92, boom*env(x,.0018,.221), .51)
    add(10.92, (noise(x,70,730)+.27*noise(x,1200,6000))*env(x,.001,.082), .26)
    for at, f, v in [(11.16,119,.18),(11.39,161,.09),(11.54,204,.043)]:
        drop(at, f, .245, v)


def batter():
    knock(12.66, 469, .07, -.31)
    puff(12.69, .46, 260, 1350, .04, -.35)
    x = t(1.8)
    stream = noise(x, 180, 825) + .33*noise(x, 820, 3500)
    add(13., stream*env(x,.008,.45)*(.9+.19*sin(7*x)), .112)
    drop(13., 146, .33, .215)
    for _ in range(100):
        d = rng.exponential(.32)
        drop(13.+d, rng.uniform(320,1870), rng.uniform(.036,.096),
             .046*np.exp(-d), rng.uniform(-.64,.64))
    # Chopsticks turn the round fish. The wet slap comes after the roll.
    knock(14.42, 773, .052, -.35, .034)
    x = t(.34)
    roll = sin(111*x + 14*x*x + .47*sin(3*x)) + .45*noise(x,122,510)
    add(14.5, roll*fade(x,.012,.085), .093, -.17)
    drop(14.5, 214, .23, .101, -.19)
    drop(14.64, 268, .154, .075)
    x = t(.39)
    wet = .71*noise(x,130,660) + .25*noise(x,900,3450) + sin(86*x+.94*(1-np.exp(-37*x)))
    add(14.81, wet*env(x,.003,.081), .195, .18)
    for _ in range(33):
        drop(14.81+rng.uniform(0,.17), rng.uniform(318,1480), rng.uniform(.038,.112),
             rng.uniform(.019,.051), rng.uniform(-.41,.56))
    # Thick, slowly breaking ribbons of batter.
    x = t(1.19)
    f = 329 - 203*x + 44*sin(2.65*x)
    phase = np.cumsum(f)/RATE
    y = sin(phase) + .33*sin(phase*2) + .61*noise(x, 260, 690)
    add(16., y*fade(x,.11,.34), .043, .06)
    for at, f, v, p in [(16.,253,.099,-.32),(16.54,318,.081,.21),
                        (17.11,201,.127,-.14),(17.38,436,.054,.31)]:
        drop(at, f, .22, v, p)


def frying():
    # Pan close-up. First a wet impact, then a spreading steam burst.
    start, end = 18.2, 30.
    x = t(.87)
    slap = .61*noise(x,110,650) + .28*noise(x,750,3300)
    add(start, slap*env(x,.003,.118), .152, -.28)
    for offset, side in [(0.,-.38), (.048,.36)]:
        steam = .48*noise(x, 460, 1750) + .63*noise(x, 2200, 8900)
        add(start+offset, steam*env(x,.014,.205), .091, side)
    x = t(end-start)
    curve = np.interp(x+start, [start,18.224,18.51,19.33,20.41,20.52,22.42,22.62,
                               23.6,25.1,26.91,27.27,29.64,29.97,30.],
                       [0,1.31,1.48,.87,.76,1.06,1.01,.71,.69,.82,.67,.32,.24,.16,0])
    for side in [-.69,.69]:
        y = .57*noise(x,230,1370) + .8*noise(x,1700,8950)
        mod = np.clip(1+.14*noise(x,9,50)+.17*noise(x,77,255), .14, 1.87)
        add(start, y*mod*curve, .034, side)

    # Airy bubbles and dry, short crackles alternate across the stereo field.
    for at in np.r_[rng.uniform(start,end-.04,2040),rng.uniform(20.5,22.48,440)]:
        close = 20.5 <= at < 22.5
        a = rng.uniform(.008,.073)*curve[round((at-start)*RATE)]
        x = t(rng.uniform(.004,.024))
        f = rng.uniform(740,4980)
        y = sin(f*x*(.86+.33*x/x[-1])) + .72*noise(x,2200,10600)
        add(at, y*env(x,.00018,x[-1]/6), a*(1.32 if close else 1), rng.uniform(-.78,.78))
    for at, pan in [(20.57,.39),(20.79,-.44),(21.08,.45),(21.32,-.29),
                    (21.48,.18),(21.89,-.43),(22.1,.57),(22.36,-.12)]:
        drop(at, rng.uniform(365,820), .085, .113, pan)
        x = t(.057)
        add(at+.014, noise(x,900,7900)*env(x,.0004,.009), .095, pan)
    knock(27., 1117, .108, -.27)
    puff(27., .49, 370, 1980, .044)
    for at, f, p in [(27.37,621,-.35),(27.53,950,.13),(27.91,733,.42),
                     (28.33,556,-.12),(28.89,821,.14),(29.58,641,-.22)]:
        drop(at, f, .105, .101, p)
        puff(at,.061, 1900, 6000, .022, p)
    # Little high glints.
    for at, f in [(27.49, 1760), (27.69, 2637)]:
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
    knock(30.73, 813, .071, -.23)
    knock(30.79, 1044, .05, -.11)
    puff(31.35, .32, 328, 1800, .013)
    crunch(32., 1., 1.18)
    knock(32., 211, .24, .02, .062)
    # Soft landing in the hollow shell.
    knock(33.5, 216, .131, .23, .08)
    drop(33.512, 370, .164, .175, .22)
    drop(33.656, 557, .089, .046, .27)
    puff(34.05, .54, 770, 2750, .007, .24)
    puff(38.62, .57, 420, 1940, .013, -.16)
    crunch(39.6, .64, .68)
    for at, level in [(40.02,.27), (40.47,.19), (40.97,.115)]:
        crunch(at, .41, level)
        drop(at+.05, 182, .089, level*.12, -.16)


def night():
    x = t(8.)
    for p in [-.74,.74]:
        add(43.5, noise(x, 141, 1180)*fade(x,.52,1.6), .0033, p)
    for p, freq, start, count in [(-.59,3860,.17,5), (.64,3160,.73,3)]:
        while start < 7.4:
            for i in range(count):
                x = t(.063)
                ph = (freq+rng.normal(0,32))*x + 937*x*x
                y = (sin(ph)+.17*sin(1.98*ph))*(.73+.27*sin(93*x))
                add(43.5+start+.082*i, y*sin(.5*x/.063)**2, .010, p)
            start += rng.uniform(1.03,1.84)
    for at in (43.97,47.22):
        puff(at,1.11,380,870,.008,-.36)
        puff(at+1.29,1.43,260,610,.009,-.29)


def render(dest):
    music()
    town()
    batter()
    reveal()
    night()
    for delay, level in [(.023,.086),(.053,.058),(.089,.032)]:
        k = round(delay*RATE)
        mix[k:] += mix[:-k, ::-1]*level
    # Mix the pan dry so the last spark dies at 30.0 without a room tail.
    frying()
    # Cut AFTER the room reflections, keeping the whole three-second pause digital black.
    x = t(DURATION)
    mix[:] *= (fade(x,.016,.99)*np.interp(x,[35.29,35.5,38.5,38.59],[1,0,0,1]))[:,None]
    master = .79*np.tanh(mix*2.58)
    pcm = np.rint(master*32767).astype('<i2')
    assert pcm.shape == (2472000, 2) and not pcm[1704000:1848000].any()
    dest.mkdir(parents=True, exist_ok=True)
    write(dest/'sound4.wav', RATE, pcm)


if __name__ == '__main__':
    render(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT)
