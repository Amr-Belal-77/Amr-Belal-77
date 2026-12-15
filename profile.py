"""Render GitHub profile graphics using gh and the Python standard library."""
from base64 import b64encode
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
    # Reuse the animated portrait in its original pixel grid, clipping the old lettering.
    gif = b64encode(Path("amr.gif").read_bytes()).decode("ascii")
    add('<defs><clipPath id="visor"><rect x="30" y="25" width="208" height="260" rx="16"/></clipPath></defs>')
    add(f'<g clip-path="url(#visor)"><image x="-8" y="5" width="990" height="279" href="data:image/gif;base64,{gif}"/></g>')
    for x,y,s,t in [(43,39,1,1),(225,39,-1,1),(43,269,1,-1),(225,269,-1,-1)]:
        add(f'<path d="M{x+17*s} {y}H{x}v{17*t}" fill="none" stroke="#46dccc" stroke-width="3"/>')
    for i in range(3):
        add(f'<path d="M{288+i*12} 69 l8 -18 h7 l-8 18Z" fill="{hot}"/>')
    label(340,67,"77   /   GIZA, EGYPT",17,dim,700)
    label(282,148,"Amr Belal",74,ink,700,"Arial,sans-serif")
    label(287,190,"Applied AI & Generative AI",26,ink,600,"Arial,sans-serif")
    label(287,222,"Engineer",26,ink,600,"Arial,sans-serif")
    label(288,265,"AGENTS   /   VISION   /   ROBOTICS",16,cool,700)
    for x in range(690,1060,19):
        for y in range(25,300,19):
            rect(x,y,2,2,ramp[1],1)
    label(713,46,"SOURCECRAFT  /  AGENT FLOW",18,dim,700)
    track = "M733 105 H964 C1048 105 1048 220 964 220 H733"
    for color,width in [(ramp[0],22),(cool,5)]:
        add(f'<path d="{track}" stroke="{color}" stroke-width="{width}" stroke-linecap="round" fill="none"/>')
    # A review can send the draft back for writing or further research.
    for path in ["M964 207 V122","M954 211 L917 163 H764 Q733 163 733 132 V122"]:
        add(f'<path d="{path}" stroke="{hot}" stroke-width="3" stroke-dasharray="5 5" fill="none"/>')
    for x in [733,964]:
        add(f'<path d="M{x} 118 l-6 10 h12Z" fill="{hot}"/>')
    label(784,151,"RETRY",15,hot,700)
    for x,y,title,dx,dy in [(733,105,"RESEARCH",-21,-21),(964,105,"WRITE",-26,-21),(964,220,"REVIEW",-31,36)]:
        add(f'<circle cx="{x}" cy="{y}" r="10" fill="{hot}" stroke="{bg}" stroke-width="4"/>')
        label(x+dx,y+dy,title,17,ink,700)
    for x,y,d in [(849,105,1),(849,220,-1)]:
        add(f'<path d="M{x} {y-8} l{12*d} 8 l{-12*d} 8Z" fill="{cool}"/>')
    for i in range(4):
        for j in range(4):
            rect(721+i*6,208+j*6,6,6,ink if (i+j)%2 else bg,0)
    label(712,256,"APPROVED",17,ink,700)
    add(f'<circle cx="0" cy="0" r="6" fill="{ink}"><animateMotion dur="5s" repeatCount="indefinite" path="{track}"/></circle>')
    save("sourcecraft",310)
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
