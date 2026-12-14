"""煩悩の天ぷら 試作6. All music and Foley are synthesized here, in seconds."""
from pathlib import Path
import sys

import numpy as np
from scipy import signal
from scipy.io.wavfile import write

RATE = 48000
DURATION = 49.5
OUT = Path(__file__).resolve().parents[3] / '素材/05_天ぷら/音'
rng = np.random.default_rng(506)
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
    # Short, swung plucks. Leave the doorway, frying close-up and crunch clear.
    for start, notes in [
        (0, [(0,50),(.068,69),(.56,72),(.875,69),(1.48,65),(1.82,67),(2.31,62)]),
        (4.5, [(.12,53),(.86,57),(1.42,62),(1.78,65),(2.46,69),(3.05,50)]),
        (10., [(0,62),(.34,65),(.74,69),(1.19,57),(1.44,67),(1.69,69),
               (1.94,72),(2.19,77)]),
        (15., [(.51,69),(1.59,65),(1.86,67),(2.38,62),(3.19,69),(3.51,72)]),
        (19.88, [(0,50),(.36,62),(.85,65),(2.79,67),(3.35,69),
                 (4.1,57),(4.93,65),(6.07,69),(6.23,72),(6.39,77),
                 (7.68,69),(8.33,62)]),
        (37.89, [(0,65),(.68,62),(1.34,57)]),
        (42.50, [(0,50),(.1,69),(.91,72),(1.42,69),(2.31,65),(3.21,62),
                 (4.1,57),(4.85,50),(4.94,62)])]:
        for offset, note in notes:
            level = .072 if start >= 35 else .096
            decay = 1.46 if start >= 39 else (.62 if note > 60 else .87)
            koto(start+offset, note, level*(.81 if note >= 70 else 1),
                 decay, .19 if note < 60 else -.24)
    for args in [(.93,62,1.79,.032), (15.43,65,1.08,.029),
                 (16.52,62,.98,.031), (22.74,69,1.53,.032),
                 (26.21,72,.98,.024), (27.19,69,1.13,.031),
                 (43.91,65,1.02,.022), (44.96,62,2.68,.026)]:
        flute(*args)
    score[:] *= .78
    mix[:] += score
    for seconds, level in [(.071, .17), (.143, .12), (.236, .078), (.367, .04)]:
        n = round(seconds*RATE)
        mix[n:] += level*score[:-n, ::-1]


def shoji():
    # Ear flick and the answering wooden rail sliding to the left.
    x = t(.19)
    ph = np.cumsum(np.interp(x,[0,.024,.102,.19],[530,780,1325,970])) / RATE
    add(3., (sin(ph)+.18*sin(2*ph))*env(x,.006,.064), .104, .11)
    puff(3., .064, 3100, 8200, .024, .11)
    knock(3.34, 706, .063, .28, .031)
    x = t(.708)
    grain = np.clip(1+.31*noise(x,15,84)+.15*sin(62*x), .08, 1.95)
    wood = noise(x,186,690) + .41*noise(x,930,3560) + .23*sin(248*x+10*x*x)
    glide = grain*wood*fade(x,.078,.112)
    add(3.36, glide*(1-x/.708), .049, .35)
    add(3.36, glide*x/.708, .049, -.39)
    knock(4.05, 326, .108, -.37, .062)
    knock(4.084, 751, .04, -.35, .028)
    paw(4.21, .06, .18, 241)


def paw(at, level, pan, pitch):
    x = t(.152)
    p = pitch*x + .48*(1-np.exp(-x*71))
    pad = sin(p)+.4*sin(1.71*p)+.59*noise(x,190,814)
    add(at, pad*env(x,.0015,.033), level, pan)
    puff(at+.021,.072,810,2860,level*.29,pan)


def wipe(close_at):
    # Two panels converge, meet on frame five, then slide apart on frame six.
    for side in (-.76, .76):
        for opening in (False, True):
            dur = .19 if opening else .21
            x = t(dur)
            air = noise(x,450,1800) + .53*noise(x,1800,5400)
            rail = noise(x,175,540) * (1+.19*noise(x,52,118))
            y = (.55*air+.53*rail) * fade(x,.047,.048)
            at = close_at + (.25 if opening else 0.)
            level = .029 if opening else .045
            outward = x/dur if opening else 1-x/dur
            add(at, y*outward, level, side)
            add(at, y*(1-outward), level, 0.)
    knock(close_at+5/24, 308, .133, 0., .035)
    knock(close_at+5/24+.008, 703, .053, 0., .021)


def strain(at, length, pitches, level):
    # Bending pitch and a little wood friction under pressure.
    x = t(length)
    u = x/length
    freq = np.interp(u, np.linspace(0,1,len(pitches)), pitches)
    ph = np.cumsum(freq*(1+.026*sin(17*x))) / RATE
    bend = sin(ph)+.29*sin(2*ph)+.15*sin(3*ph)
    rub = .36*noise(x,170,695) * (1+.26*sin(44*x))
    add(at, (bend+rub)*fade(x,.023,.073), level, .08)


def carry():
    # Twelve quick footfalls, alternating r1 drawings every three frames.
    for i in range(12):
        at = 11. + i/8
        pan = -.41 + .071*i
        paw(at, .105 if i%2 else .128, pan, 336 if i%2 else 244)
        knock(at+.007, 916 if i%2 else 737, .053, pan, .013)
        if i%3 == 0:
            drop(at+.021, 508+17*i, .085, .065, pan)
    # Stop dead in the frame. Leave a beat before the push.
    knock(12.5, 188, .176, .05, .077)
    strain(12.5, .52, [204,332,395,312,243,184], .109)
    puff(12.50,.164,92,670,.061)
    strain(13.75, .693, [137,199,213,298,318,454], .082)
    puff(13.75,.58,82,496,.039)
    # Rebound into the kitchen, a short resonant pop and a puff of air.
    x = t(.24)
    ph = 148*x + 4.6*(1-np.exp(-67*x))
    add(14.5, (sin(ph)+.32*sin(ph*2.08))*env(x,.0009,.06), .317, .27)
    add(14.5, noise(x,390,4770)*env(x,.0006,.018), .104, .26)
    drop(14.536, 519, .144, .125, .46)


def town():
    puff(0, .28, 410, 2300, .023)
    knock(.026, 378, .045, -.1, .021)
    for p in (-.75, .75):
        puff(4.5, 4.0, 130, 860, .006, p)
    # Far temple bell. A descending breath comes from the window on the right.
    x = t(3.3)
    add(4.53, (sin(326*x)+.5*sin(329*x)+.19*sin(871*x))*env(x,.035,.86), .024, -.6)
    x = t(1.14)
    phase = np.cumsum(96 + 82*np.exp(-x*2.1)) / RATE
    voice = sum(sin(k*phase)*a for k,a in enumerate([.41,.5,.47,.85,.41,.19],1))
    y = voice*np.exp(-3*x) + .51*noise(x,390,810) + .27*noise(x,1090,2100)
    add(4.5, y*env(x,.067,.35)*fade(x,.04,.38), .079, .53)
    # The fish clears the wall. Move the breath from the right window to centre.
    x = t(2.5)
    u = x / 2.5
    freq = np.interp(x, [0,.43,.61,1.24,1.36,2.12,2.4,2.5],
                     [186,302,239,393,330,543,512,415])
    ph = np.cumsum(freq*(1 + .016*sin(x*6.3))) / RATE
    body = sin(ph) + .26*sin(2*ph) + .12*sin(3*ph) + .23*noise(x,490,1680)
    body += u**1.8 * (sin(.5*ph) + .49*sin(.25*ph))
    body *= fade(x,.13,.26) * (.65 + .20*sin(x*1.5) + .08*u)
    add(5., body*(1-u), .051, .64)
    add(5., body*u, .051, 0.)
    for at, f, pos in [(5.,503,.61),(5.64,381,.37),(6.33,268,.15),(7.26,163,.03)]:
        drop(at, f, .231, .083, pos)
    x = t(.67)
    add(8.5, (noise(x,90,520)+.27*noise(x,600,3600)+.42*sin(703*x-471*x*x))
        * (x/.67)**1.45*fade(x,.05,.024), .105, .08)
    x = t(1.12)
    boom = sin(51*x+3.1*(1-np.exp(-x*40)))+.37*sin(105*x)
    add(9.17, boom*env(x,.0018,.221), .51)
    add(9.17, (noise(x,70,730)+.27*noise(x,1200,6000))*env(x,.001,.082), .26)
    for at, f, v in [(9.41,119,.18),(9.64,161,.09),(9.79,204,.043)]:
        drop(at, f, .245, v)


def batter():
    x = t(1.8)
    stream = noise(x, 180, 825) + .33*noise(x, 820, 3500)
    add(15, stream*env(x,.008,.318)*(.9+.19*sin(7*x)), .112)
    drop(15, 146, .33, .215)
    for _ in range(100):
        d = rng.exponential(.216)
        drop(15+d, rng.uniform(320,1870), rng.uniform(.036,.096),
             .046*np.exp(-d), rng.uniform(-.64,.64))
    # Chopsticks turn the round fish. The wet slap comes after the roll.
    knock(15.92, 773, .052, -.35, .034)
    x = t(.34)
    roll = sin(111*x + 14*x*x + .47*sin(3*x)) + .45*noise(x,122,510)
    add(16, roll*fade(x,.012,.085), .093, -.17)
    drop(16, 214, .23, .101, -.19)
    drop(16.14, 268, .154, .075)
    x = t(.39)
    wet = .71*noise(x,130,660) + .25*noise(x,900,3450) + sin(86*x+.94*(1-np.exp(-37*x)))
    add(16.31, wet*env(x,.003,.081), .195, .18)
    for _ in range(33):
        drop(16.31+rng.uniform(0,.17), rng.uniform(318,1480), rng.uniform(.038,.112),
             rng.uniform(.019,.051), rng.uniform(-.41,.56))
    # Thick, slowly breaking ribbons of batter.
    x = t(1.19)
    f = 329 - 203*x + 44*sin(2.65*x)
    phase = np.cumsum(f)/RATE
    y = sin(phase) + .33*sin(phase*2) + .61*noise(x, 260, 690)
    add(17.5, y*fade(x,.11,.34), .043, .06)
    for at, f, v, p in [(17.5,253,.099,-.32),(18.04,318,.081,.21),
                        (18.61,201,.127,-.14),(18.88,436,.054,.31)]:
        drop(at, f, .22, v, p)


def frying():
    # Pan close-up. First a wet impact, then a spreading steam burst.
    start, end = 19.2, 28.5
    x = t(.87)
    slap = .61*noise(x,110,650) + .28*noise(x,750,3300)
    add(start, slap*env(x,.003,.118), .152, -.28)
    for offset, side in [(0.,-.38), (.048,.36)]:
        steam = .48*noise(x, 460, 1750) + .63*noise(x, 2200, 8900)
        add(start+offset, steam*env(x,.014,.205), .091, side)
    x = t(end-start)
    curve = np.interp(x+start, [start,19.224,19.51,20.19,20.92,21.02,22.44,22.62,
                               23.6,24.1,25.91,26.24,28.18,28.47,28.5],
                       [0,1.31,1.48,.87,.76,1.06,1.01,.71,.69,.82,.67,.32,.24,.16,0])
    for side in [-.69,.69]:
        y = .57*noise(x,230,1370) + .8*noise(x,1700,8950)
        mod = np.clip(1+.14*noise(x,9,50)+.17*noise(x,77,255), .14, 1.87)
        add(start, y*mod*curve, .034, side)

    # Airy bubbles and dry, short crackles alternate across the stereo field.
    for at in np.r_[rng.uniform(start,end-.04,1630),rng.uniform(21,22.48,350)]:
        close = 21 <= at < 22.5
        a = rng.uniform(.008,.073)*curve[round((at-start)*RATE)]
        x = t(rng.uniform(.004,.024))
        f = rng.uniform(740,4980)
        y = sin(f*x*(.86+.33*x/x[-1])) + .72*noise(x,2200,10600)
        add(at, y*env(x,.00018,x[-1]/6), a*(1.32 if close else 1), rng.uniform(-.78,.78))
    for at, pan in [(21.06,.39),(21.23,-.44),(21.42,.45),(21.61,-.29),
                    (21.72,.18),(22.01,-.43),(22.18,.57),(22.37,-.12)]:
        drop(at, rng.uniform(365,820), .085, .113, pan)
        x = t(.057)
        add(at+.014, noise(x,900,7900)*env(x,.0004,.009), .095, pan)
    knock(26, 1117, .108, -.27)
    puff(26, .49, 370, 1980, .044)
    for at, f, p in [(26.31,621,-.35),(26.46,950,.13),(26.78,733,.42),
                     (27.14,556,-.12),(27.62,821,.14),(28.21,641,-.22)]:
        drop(at, f, .105, .101, p)
        puff(at,.061, 1900, 6000, .022, p)
    # Little high glints.
    for at, f in [(26.37, 1760), (26.57, 2637)]:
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


def exhale():
    # Unvoiced air only. A short release of pressure opens into a long sigh.
    x = t(1.75)
    u = x/1.75
    pressure = np.interp(x, [0,.023,.119,.29,.62,1.21,1.58,1.75],
                         [0,.79,.61,.91,1,.44,.13,0])
    jet = noise(x,2300,8200)*np.exp(-x/.191)
    throat = .7*noise(x,410,795)+.35*noise(x,1170,2060)
    breath = (1-u)*throat + u*noise(x,225,641)
    air = (.69*jet+breath+.16*noise(x,1450,4120)) * pressure
    air *= np.clip(1+.078*noise(x,4,16),.73,1.26)
    add(31.25, air*(1-u), .084, .28)
    add(31.25, air*u, .084, -.52)


def reveal():
    knock(28.82, 813, .071, -.23)
    knock(28.88, 1044, .05, -.11)
    puff(29.35, .32, 328, 1800, .013)
    crunch(30, 1., 1.18)
    knock(30, 211, .24, .02, .062)
    # The puffed-up fish returns to palm size and lands inside the shell.
    knock(33.2, 216, .131, .23, .08)
    drop(33.212, 370, .164, .175, .22)
    drop(33.356, 557, .089, .046, .27)
    puff(33.58, .43, 770, 2750, .007, .24)
    puff(36.58, .51, 420, 1940, .013, -.16)
    crunch(37.33, .64, .68)
    for at, level in [(37.75,.27), (38.20,.19), (38.70,.115)]:
        crunch(at, .41, level)
        drop(at+.05, 182, .089, level*.12, -.16)


def night():
    # Six steps at eight frames per step, crossing from tatami onto wood.
    for i in range(6):
        at = 40.50 + i/3
        side = -.24 + .09*i
        paw(at, .087-.005*i, side, 260 if i%2 else 207)
        if i >= 2:
            knock(at+.012, 473 if i%2 else 398, .037, side, .042)
        puff(at+.085,.143,1800,5100,.008,side)
    x = t(9.)
    for p in [-.74,.74]:
        add(40.50, noise(x, 141, 1180)*fade(x,.52,1.6), .0033, p)
    for p, freq, start, count in [(-.59,3860,.17,5), (.64,3160,.73,3)]:
        while start < 6.35:
            for i in range(count):
                x = t(.063)
                ph = (freq+rng.normal(0,32))*x + 937*x*x
                y = (sin(ph)+.17*sin(1.98*ph))*(.73+.27*sin(93*x))
                add(42.50+start+.082*i, y*sin(.5*x/.063)**2, .010, p)
            start += rng.uniform(1.03,1.84)
    for at in (42.92,45.92):
        puff(at,1.11,380,870,.008,-.36)
        puff(at+1.29,1.43,260,610,.009,-.29)


def render(dest):
    music()
    shoji()
    town()
    carry()
    wipe(14.75)
    wipe(40.25)
    batter()
    reveal()
    night()
    for delay, level in [(.023,.086),(.053,.058),(.089,.032)]:
        k = round(delay*RATE)
        mix[k:] += mix[:-k, ::-1]*level
    # Mix the pan dry so the last spark dies at 28.5 without a room tail.
    frying()
    exhale()
    # Cut AFTER the room reflections, keeping the whole 2.25-second pause digital black.
    x = t(DURATION)
    mix[:] *= (fade(x,.016,.99)*np.interp(x,[34.14,34.25,36.5,36.57],[1,0,0,1]))[:,None]
    master = .79*np.tanh(mix*2.58)
    pcm = np.rint(master*32767).astype('<i2')
    assert pcm.shape == (2376000, 2) and not pcm[1644000:1752000].any()
    dest.mkdir(parents=True, exist_ok=True)
    write(dest/'sound6.wav', RATE, pcm)


if __name__ == '__main__':
    render(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT)
