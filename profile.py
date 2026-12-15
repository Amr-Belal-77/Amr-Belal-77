"""Render GitHub profile graphics using gh and the Python standard library."""
import json
import subprocess
from collections import Counter
from html import escape
from pathlib import Path

OWNER = "Amr-Belal-77"
QUERY = """
query($owner:String!, $after:String) {
  user(login:$owner) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date weekday contributionCount contributionLevel } }
      }
    }
    repositories(first:100,after:$after,privacy:PUBLIC,isFork:false,ownerAffiliations:OWNER) {
      nodes { stargazerCount primaryLanguage { name } }
      pageInfo { hasNextPage endCursor }
    }
  }
}
"""


def fetch():
    args = ["gh", "api", "graphql", "-f", "query="+QUERY, "-f", "owner="+OWNER]
    repos = []
    while True:
        user = json.loads(subprocess.check_output(args))["data"]["user"]
        page = user["repositories"]
        repos.extend(page["nodes"])
        if not page["pageInfo"]["hasNextPage"]:
            break
        args = args[:7] + ["-f", "after="+page["pageInfo"]["endCursor"]]
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    if not repos or len(weeks) < 52:
        raise ValueError("Incomplete GitHub response")
    return weeks, repos


def render(mode, weeks, repos):
    if mode == "dark":
        bg, ink, dim, hot, cool = "#0b1320", "#f3f7fc", "#a1b4c9", "#ff6953", "#46dccc"
        ramp = ["#202f42", "#225854", "#268b82", "#42ccba", "#a0f8db"]
    else:
        bg, ink, dim, hot, cool = "#f4f7fb", "#101c30", "#465a73", "#bb321c", "#007569"
        ramp = ["#dfe6ed", "#a0dfce", "#52bba8", "#148875", "#005347"]
    out = []
    add = out.append

    def label(x, y, value, size=16, color=dim, weight=400, face="monospace"):
        add(f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(value))}</text>')

    def rect(x, y, w, h, fill, r=3):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')

    def save(name, height):
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 {height}" width="1080" height="{height}">\n'
        Path(f"assets/{name}-{mode}.svg").write_text(svg+"\n".join(out)+"\n</svg>\n", encoding="utf8")
        out.clear()

    rect(0, 0, 1080, 310, bg, 20)
    for i in range(3):
        add(f'<path d="M{42+i*13} 61 l9 -19 h8 l-9 19Z" fill="{hot}"/>')
    label(102,59,"77  /  GIZA, EGYPT",18,dim,700)
    label(36,145,"Amr Belal",82,ink,700,"Arial,sans-serif")
    label(42,193,"Applied AI & Generative AI Engineer",26,ink,600,"Arial,sans-serif")
    label(43,260,"AGENTS   /   VISION   /   ROBOTICS",18,cool,700)
    for x in range(540,1060,19):
        for y in range(25,300,19):
            rect(x,y,2,2,ramp[1],1)

    start = "M615 86 H905"
    review = " C1055 86 1055 228 905 228"
    rewrite = " C800 228 800 86 905 86"
    research = " C830 228 846 168 760 168 H615 C531 168 531 86 615 86"
    finish = " H615"
    routes = [(start+review+finish,cool,"none"),
                              ("M905 228"+rewrite,hot,"7 6"),
                              ("M905 228"+research,hot,"7 6")]
    for path, _, _ in routes:
        add(f'<path d="{path}" stroke="{ramp[0]}" stroke-width="30" stroke-linecap="round" fill="none"/>')
    for path, color, dash in routes:
        add(f'<path d="{path}" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}" fill="none"/>')
    for x,y,title,dx,dy in [(615,86,"RESEARCH",-45,-30),(905,86,"WRITE",-27,-30),(905,228,"REVIEW",-33,43)]:
        add(f'<circle cx="{x}" cy="{y}" r="9" fill="{cool}" stroke="{bg}" stroke-width="4"/>')
        label(x+dx,y+dy,title,19,ink,700)
    label(627,137,"SELF-CORRECTION",17,hot,700)
    for x,y,a,c in [(750,86,0,cool),(750,228,180,cool),(694,168,180,hot),(826,154,-90,hot)]:
        add(f'<path transform="translate({x} {y}) rotate({a})" d="M-6 -7 L6 0 L-6 7Z" fill="{c}"/>')
    for i in range(4):
        for j in range(6):
            rect(605+i*5,213+j*5,5,5,ink if (i+j)%2 else bg,0)
    label(570,271,"APPROVED",19,ink,700)

    # Arc lengths in SVG units (getTotalLength), durations in seconds.
    # An unchanged distance for one second holds the car at every review.
    write_leg = (" H905", 290, 2)
    to_review = (review, 294.349, 2)
    decide = ("", 0, 1)
    legs = []
    for correction in ("", "write", "", "research"):
        legs.extend([("M615 86", 0, 0), write_leg, to_review, decide])
        if correction:
            if correction == "research":
                legs.extend([(research, 473.522, 3), write_leg])
            else:
                legs.append((rewrite, 237.598, 1.7))
            legs.extend([to_review, decide])
        legs.append((finish, 290, 1.6))

    motion = "".join(path for path, _, _ in legs)
    times, distances, curves = [0], [0], []
    for _, length, seconds in legs:
        if seconds:
            times.append(times[-1] + seconds)
            distances.append(distances[-1] + length)
            curves.append(".42 0 .58 1" if length else "0 0 1 1")

    def fractions(values):
        return ";".join(f"{v / values[-1]:.9f}" for v in values)

    add('<g>')
    add(f'<animateMotion dur="{times[-1]:g}s" rotate="auto" repeatCount="indefinite" '
        f'path="{motion}" calcMode="spline" keyTimes="{fractions(times)}" '
        f'keyPoints="{fractions(distances)}" keySplines="{";".join(curves)}"/>')
    # Top-down open-wheel sprite, nose pointing along the path tangent.
    sprite = [
        "....kkkk..........kkk..",
        "rr..kssk..........ksk.r",
        "rr..kkkk..rrr.....kkk.r",
        "rr....ksrrrrrrr....s..r",
        "rrrwwrrrrrkkwrrrrrrrwwr",
        "rrrrrrrrrkcckwwwwwwrrrr",
        "rrrwwrrrrrkkwrrrrrrrwwr",
        "rr....ksrrrrrrr....s..r",
        "rr..kkkk..rrr.....kkk.r",
        "rr..kssk..........ksk.r",
        "....kkkk..........kkk..",
    ]
    palette = dict(k="#080d19",s="#63748d",r="#ff382b",w="#ffffff",c="#36ffda")
    for row, line in enumerate(sprite):
        for col, pixel in enumerate(line):
            if pixel != ".":
                rect(2*col-23,2*row-11,2.05,2.05,palette[pixel],0)
    add('</g>')
    save("agent-race",310)
    days = [day for week in weeks for day in week["contributionDays"]]
    counts = [d["contributionCount"] for d in days]
    rect(0,0,1080,426,bg,20)
    label(40,43,"GITHUB  /  ACTIVITY",20,ink,700)
    label(770,43,days[0]["date"]+" — "+days[-1]["date"],18)
    metrics = [("Contributions",sum(counts)),("Active days",sum(c>0 for c in counts)),
               ("Public originals",len(repos)),("Stars",sum(r["stargazerCount"] for r in repos))]
    for i,(name,value) in enumerate(metrics):
        x = 40+i*260
        label(x,108,value,46,hot if not i else ink,700)
        label(x,137,name,19)
    levels = "NONE FIRST_QUARTILE SECOND_QUARTILE THIRD_QUARTILE FOURTH_QUARTILE".split()
    for i,week in enumerate(weeks):
        for d in week["contributionDays"]:
            rect(40+19*i,167+19*d["weekday"],16,16,ramp[levels.index(d["contributionLevel"])])
    label(40,334,"PRIMARY LANGUAGES  /  PUBLIC NON-FORK REPOS",16,dim,700)
    languages = Counter((r["primaryLanguage"] or {}).get("name","Unknown") for r in repos)
    top = sorted(languages.items(), key=lambda p:(-p[1],p[0]))[:3]
    top.append(("Other",len(repos)-sum(n for _,n in top)))
    x = 40
    for i,(lang,n) in enumerate(top):
        width = round(1000*n/len(repos))
        color = [cool,hot,dim,ramp[2]][i]
        if width > 3:
            rect(x,354,width-3,9,color)
        x += width
        rect(40+i*260,386,12,12,color)
        label(61+i*260,398,f"{lang.replace('Jupyter Notebook','Jupyter')[:16]}  {n}",18,ink)
    save("activity",426)


if __name__ == "__main__":
    data = fetch()
    for theme in ("light","dark"):
        render(theme,*data)
