"""Turns route.cpp's result into tracks.json, which the board script reads: route_save.py <tracks.txt> <the .gnd file route_input.py wrote>. Run it in the folder of the board"""
import sys, json
H = int(open(sys.argv[2][:-4]).readline().split()[1]); G = 100000; out = []; back = 0
for line in open(sys.argv[1]):
    name, big, n, *p = line.split(); name = name.replace("~", " "); p = [(int(s)//2//H, int(s)//2 % H, int(s) % 2) for s in p]; w = 400000 if big == "1" else 200000; i = 0
    while i < len(p)-1:
        a, b = p[i], p[i+1]
        if a[:2] == b[:2]: out.append([name, a[0]*G, a[1]*G, 600000, 300000]); i += 1; continue
        d = (b[0]-a[0], b[1]-a[1]); j = i+1
        while j+1 < len(p) and p[j+1][2] == a[2] and (p[j+1][0]-p[j][0], p[j+1][1]-p[j][1]) == d: j += 1
        out.append([name, a[0]*G, a[1]*G, p[j][0]*G, p[j][1]*G, w, a[2]]); back += a[2]*max(abs(p[j][0]-a[0]), abs(p[j][1]-a[1]))/10; i = j
out += json.load(open(sys.argv[2])); json.dump(out, open("tracks.json", "w")); print(len(out), "pieces,", round(back), "mm on the back")
