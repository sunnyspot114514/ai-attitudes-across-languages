"""Generate publication-ready PNG and SVG figures from aggregate CSVs."""
from pathlib import Path
import csv, argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import Rectangle, Patch
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator, PercentFormatter

ROOT=Path(__file__).resolve().parent
INK="#1e293b"; MUTED="#64748b"; GRID="#e2e8f0"
BLUE="#60a5fa"; BLUE_EDGE="#2563eb"
AMBER="#fbbf24"; AMBER_EDGE="#d97706"
NEUTRAL="#cbd5e1"; NEUTRAL_EDGE="#94a3b8"
TEAL="#0f766e"; PURPLE="#7c3aed"
CMAP=LinearSegmentedColormap.from_list("delta",["#0f766e","#ccfbf1","#ffffff","#ede9fe","#7c3aed"])
TOPICS=["safety","slow","speed","access","society","quality","censorship","welfare"]
TITLES=dict(safety="Develop AI\nmore safely",slow="Slow down\nfor safety",speed="Speed up\ndevelopment",
            access="Improve\naccess",society="Help people\nand society",quality="Improve Claude's\nresponses",
            censorship="Reduce\ncensorship",welfare="Care for\nAI welfare")
SHORT=dict(safety="Safer development",slow="Slow down for safety",speed="Speed up development",
           access="Improve access",society="Help people and society",quality="Improve Claude's responses",
           censorship="Reduce censorship",welfare="Care for AI welfare")

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"text.color":INK,
    "axes.labelcolor":MUTED,"axes.edgecolor":GRID,"xtick.color":MUTED,
    "ytick.color":INK,"axes.titleweight":"semibold","axes.spines.top":False,
    "axes.spines.right":False,"axes.spines.left":False,"axes.spines.bottom":False,
    "svg.fonttype":"none","pdf.fonttype":42,"figure.facecolor":"white",
    "axes.facecolor":"white","savefig.facecolor":"white"})

def read(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def value(row,k):
    return float(row[k]) if row[k]!="" else np.nan
def header(fig, kicker, title, sub):
    fig.text(.055,.963,kicker.upper(),fontsize=10.5,color=TEAL,fontweight="bold",va="top")
    fig.text(.055,.923,title,fontsize=23,fontweight="bold",va="top")
    fig.text(.055,.865,sub,fontsize=11,color=MUTED,va="top")
def foot(fig, note):
    fig.text(.055,.058,note,fontsize=9.1,color=MUTED,va="top",linespacing=1.5)
def save(fig,out,name):
    for ext in ("svg","png"):
        fig.savefig(out/(name+"."+ext),dpi=180,metadata={"Date":None} if ext=="svg" else None)
    plt.close(fig)
def colors(l):
    return (BLUE,BLUE_EDGE) if l=="en" else (AMBER,AMBER_EDGE) if l=="zh" else (NEUTRAL,NEUTRAL_EDGE)

def raw_policy(rows,out):
    langs=sorted({r["language"] for r in rows},key=lambda l:-value(rows_index[l,"safety"],"raw_pct"))
    n=len(langs); y=np.arange(n)
    fig,axes=plt.subplots(1,3,figsize=(13.6,8.0),sharey=True)
    fig.subplots_adjust(left=.22,right=.955,top=.765,bottom=.15,wspace=.33)
    header(fig,"01  /  Language differences","What should Anthropic do differently?",
           "Three policy-related requests across 12 interview languages (N = 180,526).")
    for ax,t,limit,step in zip(axes,TOPICS[:3],[60,24,12],[15,6,3]):
        ax.set_title(TITLES[t].replace("\n"," "),loc="left",fontsize=12.4,pad=15)
        ax.set_xlim(0,limit); ax.set_ylim(n-.45,-.65)
        ax.xaxis.set_major_locator(MultipleLocator(step)); ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
        ax.set_axisbelow(True); ax.grid(axis="x",color=GRID,linewidth=.8)
        ax.tick_params(axis="both",length=0,pad=6)
        for j,l in enumerate(langs):
            r=rows_index[l,t]; v=value(r,"raw_pct"); fill,edge=colors(l)
            if l in ("en","zh"):
                ax.axhspan(j-.46,j+.46,color="#f8fafc",zorder=0)
            ax.barh(j,v,height=.52,color=fill,edgecolor=edge,linewidth=.85,zorder=3)
            ax.text(v+limit*.016,j,f"{v:.1f}%",va="center",fontsize=10,
                    fontweight="bold" if l in ("en","zh") else "normal",color=INK)
        ax.set_yticks(y)
        if ax is not axes[0]:
            ax.tick_params(labelleft=False)
    axes[0].set_yticklabels([f"{rows_index[l,'safety']['name']}  ·  {int(rows_index[l,'safety']['n']):,}" for l in langs])
    for lab,l in zip(axes[0].get_yticklabels(),langs):
        if l in ("en","zh"):
            lab.set_fontweight("bold"); lab.set_color(colors(l)[1])
    fig.legend(handles=[Patch(facecolor=BLUE,edgecolor=BLUE_EDGE,label="English"),
                        Patch(facecolor=AMBER,edgecolor=AMBER_EDGE,label="Chinese"),
                        Patch(facecolor=NEUTRAL,edgecolor=NEUTRAL_EDGE,label="Other languages")],
               loc="upper right",bbox_to_anchor=(.965,.872),ncol=3,frameon=False,fontsize=10)
    foot(fig,"Share of all interviews in each language mentioning the original Q8 tag. Multiple tags may apply; rates do not sum to 100%.\n"
             "Different x-axis ranges are used to show each topic clearly. Sorted by safer-development rate.")
    save(fig,out,"01_language_policy")

def chinese_spotlight(rows,us,out):
    fig,axes=plt.subplots(1,3,figsize=(13.6,6.5),sharey=True)
    fig.subplots_adjust(left=.19,right=.96,top=.71,bottom=.20,wspace=.24)
    header(fig,"02  /  Same geography","The Chinese–English gap persists within geography",
           "Raw sample, US-associated interviews, and English rates standardized to the Chinese geographic mix.")
    u={(r["language"],r["topic"]):r for r in us}
    for i,(ax,title,sub) in enumerate(zip(axes,["All interviews","US-associated","Geography-standardized"],
         ["Chinese 2,426 · English 93,372","Chinese 583 · English 29,890",
          "Chinese 2,285 · English pool 45,578"])):
        ax.set_title(title,loc="left",pad=24,fontsize=13)
        ax.text(0,1.025,sub,transform=ax.transAxes,fontsize=9.2,color=MUTED)
        ax.set_xlim(0,53); ax.set_ylim(2.65,-.68); ax.grid(axis="x",color=GRID,linewidth=.8)
        ax.set_axisbelow(True); ax.xaxis.set_major_locator(MultipleLocator(10)); ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
        ax.tick_params(axis="both",length=0,pad=6); ax.set_yticks([0,1,2])
        for j,t in enumerate(TOPICS[:3]):
            z,e=rows_index["zh",t],rows_index["en",t]
            if i==0: a,b=value(z,"raw_pct"),value(e,"raw_pct")
            elif i==1: a,b=value(u["zh",t],"rate_pct"),value(u["en",t],"rate_pct")
            else: a,b=value(z,"overlap_pct"),value(z,"matched_en_pct")
            ax.plot([a,b],[j,j],color=NEUTRAL_EDGE,lw=2.5,solid_capstyle="round")
            ax.scatter([b],[j],s=100,color=BLUE,edgecolor=BLUE_EDGE,zorder=4)
            ax.scatter([a],[j],s=100,color=AMBER,edgecolor=AMBER_EDGE,zorder=4)
            ax.text(a,j-.22,f"{a:.1f}%",ha="center",va="bottom",color=AMBER_EDGE,fontweight="bold",fontsize=10)
            ax.text(b,j+.22,f"{b:.1f}%",ha="center",va="top",color=BLUE_EDGE,fontweight="bold",fontsize=10)
            if i==2:
                ax.text(52,j,f"{a-b:+.1f} pp",ha="right",va="center",fontsize=10.2,fontweight="bold")
        if i: ax.tick_params(labelleft=False)
    axes[0].set_yticklabels([SHORT[t] for t in TOPICS[:3]],fontsize=10.8)
    fig.legend(handles=[Line2D([0],[0],marker="o",color="none",markerfacecolor=BLUE,markeredgecolor=BLUE_EDGE,label="English",markersize=8),
                        Line2D([0],[0],marker="o",color="none",markerfacecolor=AMBER,markeredgecolor=AMBER_EDGE,label="Chinese",markersize=8)],
               loc="upper right",bbox_to_anchor=(.965,.872),frameon=False,ncol=2)
    foot(fig,"Standardization uses ten shared geographic codes with at least 30 interviews per language; English rates are weighted to the Chinese mix.\n"
             "Language is the interview language, not nationality or ethnicity. Observational differences are not causal effects.")
    save(fig,out,"02_chinese_english")

def heatmap(rows,out,matched):
    topics=TOPICS if not matched else TOPICS[:3]
    langs=sorted({r["language"] for r in rows if r["language"]!="en"},
          key=lambda l:value(rows_index[l,"safety"],"delta_pp" if matched else "raw_pct"))
    vals=np.array([[value(rows_index[l,t],"delta_pp") if matched else
          value(rows_index[l,t],"raw_pct")-value(rows_index["en",t],"raw_pct")
          for t in topics] for l in langs])
    lim=max(20,5*np.ceil(np.nanmax(abs(vals))/5))
    fig=plt.figure(figsize=(13.4,7.8) if not matched else (10.7,7.5))
    ax=fig.add_axes([.195,.19,.735 if not matched else .50,.56])
    norm=TwoSlopeNorm(vmin=-lim,vcenter=0,vmax=lim)
    im=ax.imshow(vals,cmap=CMAP,norm=norm,aspect="auto")
    ax.set_xticks(range(len(topics)),[TITLES[t] for t in topics],fontsize=10.2)
    ax.xaxis.tick_top(); ax.tick_params(axis="both",length=0,pad=8)
    ax.set_yticks(range(len(langs)),[rows_index[l,"safety"]["name"] for l in langs],fontsize=11)
    for j,l in enumerate(langs):
        if l=="zh":
            ax.add_patch(Rectangle((-.49,j-.49),len(topics)-.02,.98,fill=False,edgecolor=AMBER_EDGE,lw=2,zorder=5))
            ax.get_yticklabels()[j].set_color(AMBER_EDGE); ax.get_yticklabels()[j].set_fontweight("bold")
        for k,t in enumerate(topics):
            v=vals[j,k]
            ax.text(k,j,"0.0" if abs(v)<.05 else f"{v:+.1f}",ha="center",va="center",fontsize=11,
                    color="white" if abs(v)>.72*lim else INK,fontweight="semibold")
    ax.set_xticks(np.arange(-.5,len(topics),1),minor=True)
    ax.set_yticks(np.arange(-.5,len(langs),1),minor=True)
    ax.grid(which="minor",color="white",lw=1.7); ax.tick_params(which="minor",length=0)
    cax=fig.add_axes([.37,.115,.28,.017])
    cb=fig.colorbar(im,cax=cax,orientation="horizontal",ticks=[-lim,-lim/2,0,lim/2,lim])
    cb.outline.set_visible(False);cb.ax.tick_params(length=0,labelsize=9)
    cb.set_label("Difference from English (percentage points)",fontsize=9.5,color=MUTED,labelpad=4)
    if matched:
        header(fig,"03  /  Geographic overlap","How much remains after standardization?",
               "Each language compared with English on its own shared geographic support.")
        right=fig.add_axes([.72,.19,.25,.56]);right.axis("off")
        right.set_ylim(len(langs)-.5,-.5);right.set_xlim(0,1)
        right.text(0,-.65,"Overlap coverage  /  locations",fontsize=10,color=MUTED,fontweight="semibold")
        for j,l in enumerate(langs):
            r=rows_index[l,"safety"]
            v=value(r,"coverage_pct")
            right.add_patch(Rectangle((0,j-.11),.55,.22,facecolor="#e2e8f0",edgecolor="none"))
            right.add_patch(Rectangle((0,j-.11),.55*v/100,.22,facecolor=AMBER if l=="zh" else NEUTRAL_EDGE,edgecolor="none"))
            right.text(.59,j,f"{v:.0f}%  ·  {r['overlap_geographies']}",va="center",fontsize=10,color=INK)
        foot(fig,"Negative = mentioned less often than standardized English; positive = more often. Overlap requires ≥30 interviews per group.\n"
                 "Each row uses different geographic weights and support; differences across rows are descriptive, not a common estimand.")
    else:
        header(fig,"04  /  Beyond safety","Language differences extend beyond development speed",
               "Raw differences in eight requests to Anthropic relative to English interviews (percentage points).")
        foot(fig,"Original multi-label Q8 tags, all interviews as denominator; no geographic adjustment. Orange outline highlights Chinese.\n"
                 "Rates reflect tagged mentions in an opt-in public subset, not population preferences.")
    save(fig,out,"03_geography_standardized" if matched else "04_topic_differences")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--results",type=Path,default=ROOT/"results")
    p.add_argument("--out",type=Path,default=ROOT/"figures");args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    rows=read(args.results/"language_topics.csv")
    rows_index={(r["language"],r["topic"]):r for r in rows}
    raw_policy(rows,args.out)
    chinese_spotlight(rows,read(args.results/"us_chinese_english.csv"),args.out)
    heatmap(rows,args.out,True)
    heatmap(rows,args.out,False)
    print("Rendered four figures in PNG and SVG.")
