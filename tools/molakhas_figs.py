# -*- coding: utf-8 -*-
"""SVG figures for the term-1 summaries (Latin labels only, no parallel arrows, right-angle marks kept)."""
def svg(w, h, body): return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="Arial,sans-serif" font-size="13" stroke-linecap="round">{body}</svg>'
def L(x1, y1, x2, y2, c='#1d2433', w=1.6, d=''): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{d}"' if d else '') + '/>'
def T(x, y, t, c='#1d2433', a='middle', s=13, b=False): return f'<text x="{x}" y="{y}" fill="{c}" text-anchor="{a}" font-size="{s}"' + (' font-weight="700"' if b else '') + f'>{t}</text>'
def P(x, y, r=2.6, c='#1d2433'): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def RA(x, y, dx, dy, s=9):  # right-angle mark at (x,y), along unit dirs dx, dy
    a = (x + dx[0]*s, y + dx[1]*s); b = (a[0] + dy[0]*s, a[1] + dy[1]*s); c = (x + dy[0]*s, y + dy[1]*s)
    return f'<path d="M{a[0]},{a[1]} L{b[0]},{b[1]} L{c[0]},{c[1]}" fill="none" stroke="#1d2433" stroke-width="1.2"/>'
def tick(x, y, ang=0, n=1):
    import math
    out = ''; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for k in range(n):
        ox = (k - (n-1)/2) * 4 * ca; oy = (k - (n-1)/2) * 4 * sa
        out += L(x + ox - 5*sa, y + oy + 5*ca, x + ox + 5*sa, y + oy - 5*ca, w=1.4)
    return out
BLUE, RED, GRN = '#1d4ed8', '#b91c1c', '#15803d'

def lines_kinds():
    b = L(10, 25, 230, 25) + P(80, 25) + P(160, 25) + T(80, 15, 'A') + T(160, 15, 'B') + T(245, 30, '(AB)', BLUE)
    b += L(80, 70, 230, 70) + P(80, 70) + P(160, 70) + T(80, 60, 'A') + T(160, 60, 'B') + T(245, 75, '[AB)', BLUE)
    b += L(80, 115, 160, 115, w=2.2) + P(80, 115) + P(160, 115) + T(80, 105, 'A') + T(160, 105, 'B') + T(245, 120, '[AB]', BLUE)
    return svg(280, 130, b)
def perp_par():
    b = L(60, 10, 60, 150) + L(150, 10, 150, 150) + L(15, 110, 200, 110, BLUE)
    b += RA(60, 110, (1, 0), (0, -1)) + RA(150, 110, (1, 0), (0, -1))
    b += T(60, 168, '(d1)') + T(150, 168, '(d2)') + T(215, 114, '(Δ)', BLUE, 'start')
    return svg(250, 175, b)
def mediatrice():
    b = L(30, 120, 210, 120, w=2) + P(30, 120) + P(210, 120) + P(120, 120) + T(22, 138, 'A') + T(218, 138, 'B') + T(128, 138, 'I', a='start')
    b += L(120, 15, 120, 160, BLUE) + RA(120, 120, (1, 0), (0, -1)) + tick(75, 120, 0) + tick(165, 120, 0)
    b += P(120, 40, c=RED) + T(130, 38, 'M', RED, 'start') + L(120, 40, 30, 120, RED, 1.2, '4 3') + L(120, 40, 210, 120, RED, 1.2, '4 3')
    b += T(105, 20, '(Δ)', BLUE, 'end')
    return svg(240, 170, b)
def circle():
    b = '<circle cx="110" cy="95" r="70" fill="none" stroke="#1d2433" stroke-width="1.6"/>' + P(110, 95) + T(102, 112, 'O')
    b += L(40, 95, 180, 95, BLUE, 2) + P(40, 95) + P(180, 95) + T(30, 99, 'B', a='end') + T(190, 99, 'C', a='start')
    b += L(110, 95, 159.5, 45.5, RED, 2) + P(159.5, 45.5) + T(168, 42, 'A', RED, 'start')
    b += L(62, 44, 62, 146, GRN, 2) + P(62, 44) + P(62, 146) + T(55, 38, 'D', GRN, 'end') + T(55, 160, 'E', GRN, 'end')
    return svg(230, 185, b)
def rect_dist():
    b = '<rect x="20" y="20" width="60" height="70" fill="#dbeafe" stroke="#1d2433"/><rect x="80" y="20" width="150" height="70" fill="#fef3c7" stroke="#1d2433"/>'
    b += T(12, 60, '7', a='end') + T(50, 110, '13') + T(155, 110, '87') + T(50, 60, '7 × 13', s=12) + T(155, 60, '7 × 87', s=12)
    return svg(250, 120, b)
def frac_bars():
    b = ''
    for i in range(4): b += f'<rect x="{20+i*50}" y="15" width="50" height="28" fill="{"#93c5fd" if i < 3 else "#fff"}" stroke="#1d2433"/>'
    for i in range(8): b += f'<rect x="{20+i*25}" y="60" width="25" height="28" fill="{"#fcd34d" if i < 6 else "#fff"}" stroke="#1d2433"/>'
    b += T(235, 35, '3/4', a='start') + T(235, 80, '6/8', a='start')
    return svg(270, 100, b)
def symmetry():
    b = L(30, 120, 210, 30, w=1.2, d='4 3') + P(30, 120) + P(120, 75) + P(210, 30) + T(22, 136, 'A') + T(120, 95, 'O') + T(218, 26, "A'", a='start')
    b += tick(75, 97.5, 63) + tick(165, 52.5, 63)
    return svg(240, 145, b)
def parallelogram():
    b = '<path d="M30,120 L170,120 L210,40 L70,40 Z" fill="#f1f5f9" stroke="#1d2433" stroke-width="1.6"/>'
    b += L(30, 120, 210, 40, BLUE, 1.2, '4 3') + L(170, 120, 70, 40, BLUE, 1.2, '4 3') + P(120, 80, c=RED) + T(120, 100, 'O', RED)
    b += T(24, 136, 'A') + T(176, 136, 'B') + T(216, 36, 'C', a='start') + T(64, 36, 'D', a='end')
    return svg(240, 145, b)
def angles():
    # opposite at vertex
    b = L(20, 130, 200, 20) + L(20, 30, 200, 120) + P(110, 75) + T(110, 98, 'O')
    b += '<path d="M128,64 A21,21 0 0 1 129,84" fill="none" stroke="#b91c1c" stroke-width="2"/><path d="M92,86 A21,21 0 0 1 91,66" fill="none" stroke="#b91c1c" stroke-width="2"/>'
    b += T(20, 148, 'A') + T(200, 16, 'B') + T(20, 24, 'C') + T(204, 136, 'D')
    return svg(230, 155, b)
def adjacent():
    b = L(30, 130, 220, 130) + L(30, 130, 200, 40) + L(30, 130, 120, 20) + P(30, 130) + T(22, 146, 'O')
    b += T(228, 134, 'A', a='start') + T(207, 38, 'B', a='start') + T(124, 16, 'C', a='start')
    b += '<path d="M90,130 A60,60 0 0 0 83,102" fill="none" stroke="#1d4ed8" stroke-width="2.2"/><path d="M76,106 A52,52 0 0 0 63,90" fill="none" stroke="#b91c1c" stroke-width="2.2"/>'
    return svg(250, 155, b)
def midline():
    A, B, C = (120, 20), (30, 150), (220, 150); I = ((A[0]+B[0])/2, (A[1]+B[1])/2); J = ((A[0]+C[0])/2, (A[1]+C[1])/2)
    b = f'<path d="M{A[0]},{A[1]} L{B[0]},{B[1]} L{C[0]},{C[1]} Z" fill="none" stroke="#1d2433" stroke-width="1.6"/>' + L(*I, *J, BLUE, 2)
    b += P(*I) + P(*J) + T(A[0], A[1]-6, 'A') + T(B[0]-8, B[1]+12, 'B') + T(C[0]+8, C[1]+12, 'C') + T(I[0]-10, I[1], 'I', a='end') + T(J[0]+10, J[1], 'J', a='start')
    b += tick((A[0]+I[0])/2, (A[1]+I[1])/2, -55) + tick((I[0]+B[0])/2, (I[1]+B[1])/2, -55) + tick((A[0]+J[0])/2, (A[1]+J[1])/2, 55, 2) + tick((J[0]+C[0])/2, (J[1]+C[1])/2, 55, 2)
    return svg(250, 170, b)
def thales():
    A, B, C = (120, 20), (30, 160), (230, 160); t = .4; M = (A[0]+(B[0]-A[0])*t, A[1]+(B[1]-A[1])*t); N = (A[0]+(C[0]-A[0])*t, A[1]+(C[1]-A[1])*t)
    b = f'<path d="M{A[0]},{A[1]} L{B[0]},{B[1]} L{C[0]},{C[1]} Z" fill="none" stroke="#1d2433" stroke-width="1.6"/>' + L(M[0]-25, M[1], N[0]+25, N[1], BLUE, 2)
    b += P(*M) + P(*N) + T(A[0], A[1]-6, 'A') + T(B[0]-8, B[1]+12, 'B') + T(C[0]+8, C[1]+12, 'C') + T(M[0]-12, M[1]+4, 'M', a='end') + T(N[0]+12, N[1]+4, 'N', a='start')
    return svg(260, 180, b)
def butterfly():
    A = (120, 85); B = (40, 25); C = (40, 145); t = 1.3; M = (A[0]+(A[0]-B[0])*t, A[1]+(A[1]-B[1])*t); N = (A[0]+(A[0]-C[0])*t, A[1]+(A[1]-C[1])*t)
    b = L(*B, *M) + L(*C, *N) + L(*B, *C, BLUE, 2) + L(*M, *N, BLUE, 2) + P(*A) + P(*B) + P(*C) + P(*M) + P(*N)
    b += T(A[0], A[1]-10, 'A') + T(B[0]-8, B[1], 'B', a='end') + T(C[0]-8, C[1]+4, 'C', a='end') + T(M[0]+8, M[1]+4, 'M', a='start') + T(N[0]+8, N[1], 'N', a='start')
    return svg(260, 175, b)
def right_tri():
    A, B, C = (40, 140), (220, 140), (40, 30)
    b = f'<path d="M{A[0]},{A[1]} L{B[0]},{B[1]} L{C[0]},{C[1]} Z" fill="none" stroke="#1d2433" stroke-width="1.6"/>' + RA(40, 140, (1, 0), (0, -1), 11)
    b += '<path d="M190,140 A30,30 0 0 0 194,124" fill="none" stroke="#b91c1c" stroke-width="2"/>'
    b += T(32, 156, 'A') + T(228, 156, 'B') + T(32, 26, 'C') + T(130, 158, 'AB', GRN, s=12) + T(30, 90, 'AC', BLUE, 'end', 12) + T(138, 78, 'BC', RED, s=12)
    return svg(250, 170, b)
def square_id():
    b = '<rect x="20" y="20" width="100" height="100" fill="#dbeafe" stroke="#1d2433"/><rect x="120" y="20" width="50" height="100" fill="#fef3c7" stroke="#1d2433"/>'
    b += '<rect x="20" y="120" width="100" height="50" fill="#fef3c7" stroke="#1d2433"/><rect x="120" y="120" width="50" height="50" fill="#dcfce7" stroke="#1d2433"/>'
    b += T(70, 75, 'a²', s=15, b=True) + T(145, 75, 'ab', s=14) + T(70, 150, 'ab', s=14) + T(145, 150, 'b²', s=14, b=True)
    b += T(70, 14, 'a') + T(145, 14, 'b') + T(12, 75, 'a', a='end') + T(12, 150, 'b', a='end')
    return svg(190, 180, b)
def congr():
    b = '<path d="M20,120 L120,120 L60,30 Z" fill="#f1f5f9" stroke="#1d2433" stroke-width="1.6"/><path d="M150,120 L250,120 L190,30 Z" fill="#f1f5f9" stroke="#1d2433" stroke-width="1.6"/>'
    b += tick(70, 120, 0) + tick(200, 120, 0) + tick(40, 75, -56, 2) + tick(170, 75, -56, 2) + tick(90, 75, 56, 3) + tick(220, 75, 56, 3)
    b += T(14, 136, 'A') + T(126, 136, 'B') + T(60, 24, 'C') + T(144, 136, "A'") + T(256, 136, "B'") + T(190, 24, "C'")
    return svg(270, 145, b)
def medians():
    A, B, C = (120, 20), (25, 155), (225, 155)
    mids = [((B[0]+C[0])/2, (B[1]+C[1])/2), ((A[0]+C[0])/2, (A[1]+C[1])/2), ((A[0]+B[0])/2, (A[1]+B[1])/2)]
    G = ((A[0]+B[0]+C[0])/3, (A[1]+B[1]+C[1])/3)
    b = f'<path d="M{A[0]},{A[1]} L{B[0]},{B[1]} L{C[0]},{C[1]} Z" fill="none" stroke="#1d2433" stroke-width="1.6"/>'
    for V, Mm in zip((A, B, C), mids): b += L(*V, *Mm, BLUE, 1.3) + P(*Mm)
    b += P(*G, 3.2, RED) + T(G[0]+8, G[1]-6, 'G', RED, 'start') + T(A[0], A[1]-6, 'A') + T(B[0]-8, B[1]+12, 'B') + T(C[0]+8, C[1]+12, 'C')
    return svg(250, 175, b)
def rectangle_sym():
    b = '<path d="M40,120 L200,120 L200,40 L40,40 Z" fill="#f1f5f9" stroke="#1d2433" stroke-width="1.6"/>' + RA(40, 120, (1, 0), (0, -1)) + RA(200, 40, (-1, 0), (0, 1))
    b += L(40, 120, 200, 40, BLUE, 1.2, '4 3') + L(200, 120, 40, 40, BLUE, 1.2, '4 3') + P(120, 80, c=RED) + T(120, 100, 'O', RED)
    b += T(32, 136, 'A') + T(208, 136, 'B') + T(208, 36, 'C') + T(32, 36, 'D')
    return svg(240, 145, b)
