import color_race as cr
for s in range(1, 60):
    cr.SEED = s
    ev, total, marks, score, champ = cr.run(render=False)
    if max(score) == 2 and 30 <= total <= 42:
        print(s, round(total,1), [round(m[1],1) for m in marks], score, cr.COLORS[champ][0])
