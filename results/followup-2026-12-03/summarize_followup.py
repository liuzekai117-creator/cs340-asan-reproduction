"""Run with Python 3 and matplotlib. Reads the two adjacent CSVs, never changes them."""
from pathlib import Path
import csv
from statistics import mean, stdev, median
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

root = Path(__file__).resolve().parent
rounds = list(range(1, 21))
variants = ("baseline", "asan")

def load(name):
    with (root / name).open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    data = {(int(r["round"]), r["variant"]): r for r in rows}
    if len(rows) != 42 or set(data) != {(i,v) for i in range(21) for v in variants}:
        raise ValueError(f"Unexpected or duplicate pairs in {name}")
    if any(r.get("exit_status", "0") != "0" for r in rows):
        raise ValueError(f"Nonzero exit in {name}")
    return data

timing = load("timing.csv")
memory = load("measurements.csv")

def values(data, key, ids=rounds):
    return [[float(data[i,v][key]) for i in ids] for v in variants]

out = []
def record(batch, data, key, unit, ids=rounds):
    b,a = values(data,key,ids)
    delta = [y-x for x,y in zip(b,a)]
    ratio = mean(a)/mean(b)
    nums = [mean(b),stdev(b),median(b),mean(a),stdev(a),median(a),
            ratio,100*(ratio-1),mean(delta),stdev(delta),min(delta),max(delta)]
    out.append([batch,key,unit,len(ids),*[f"{n:.8f}" for n in nums]])

for key in ("gnu_s","realtime_s","monotonic_s"):
    record("timing_all",timing,key,"s")
for key in ("peak_rss_kib","vmpeak_sampled_kib","elapsed_s"):
    record("memory_all",memory,key,"s" if key.endswith("_s") else "KiB")
for key in ("gnu_s","monotonic_s"):
    record("sensitivity_without_12_18",timing,key,"s",[i for i in rounds if i not in (12,18)])
with (root/"followup-statistics.csv").open("w", newline="",encoding="utf-8") as f:
    writer=csv.writer(f,lineterminator="\n")
    writer.writerow("batch,metric,unit,pairs,baseline_mean,baseline_sample_sd,baseline_median,asan_mean,asan_sample_sd,asan_median,ratio_of_means,overhead_pct,paired_delta_mean,paired_delta_sample_sd,paired_delta_min,paired_delta_max".split(","))
    writer.writerows(out)

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"text.color":"#181818"})
fig=plt.figure(figsize=(12,8),facecolor="white")
fig.text(.085,.938,"AddressSanitizer overhead in bzip2",fontsize=22,weight="bold")
fig.text(.085,.894,"32 MiB input   /   Level 9   /   Ubuntu on WSL2   /   20 paired rounds per experiment",color=".32")
ax=fig.add_axes([.085,.535,.87,.256])
left=fig.add_axes([.085,.148,.39,.235])
right=fig.add_axes([.58,.148,.375,.235])
for a in (ax,left,right):
    a.spines[["top","right","left"]].set_visible(False)
    a.grid(axis="y",color=".87",lw=.7)
    a.tick_params(length=0,pad=6,labelsize=10)
    a.set_axisbelow(True)
def title(a,s):
    a.set_title(s,loc="left",fontweight="bold",fontsize=13,pad=14)
b,m=values(timing,"monotonic_s")
g=values(timing,"gnu_s")[1]
title(ax,"A   Elapsed time by round (s)")
ax.plot(rounds,g,"o-",color=".55",ms=6,mfc="white",label="ASan · GNU time")
ax.plot(rounds,m,".-",color="black",ms=7,label="ASan · monotonic")
ax.plot(rounds,b,"s--",color=".25",ms=3,label="Baseline · monotonic")
ax.legend(frameon=False,ncol=3,loc="lower right",bbox_to_anchor=(1.02,1.03),fontsize=9.5)
ax.set(xticks=rounds,xlim=(.65,20.5),ylim=(1,10.6),yticks=[2,4,6,8,10])
for i in (12,18):
    ax.annotate(f"{g[i-1]:.2f} s",(i,g[i-1]),xytext=(9,1),textcoords="offset points",weight="bold")
title(left,"B   Extra time per pair (s)")
diff=[y-x for x,y in zip(b,m)]
left.scatter(rounds,diff,s=24,color="black")
left.axhline(mean(diff),ls="--",lw=1,color=".4")
left.set(xlim=(0,21),xticks=[1,5,10,15,20],ylim=(1.12,1.305),yticks=[1.14,1.18,1.22,1.26,1.30])
left.text(.02,.89,f"Mean  +{mean(diff):.3f} s",transform=left.transAxes,fontsize=10)
title(right,"C   Mean peak RSS (KiB)")
rss=[mean(x) for x in values(memory,"peak_rss_kib")]
bars=right.bar([0,1],rss,width=.54,color=[".78",".18"])
right.set(xticks=[0,1],xticklabels=["Baseline","ASan"],ylim=(0,18000),yticks=[0,5000,10000,15000])
right.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
right.bar_label(bars,labels=[f"{v:,.1f}" for v in rss],padding=4,weight="bold")
fig.text(.085,.061,"A–B use timing.csv. Panel B subtracts baseline from ASan on the monotonic clock. C uses the separate memory batch.",fontsize=10)
fig.text(.085,.032,"Round 0 was a warmup. All measured rounds are shown or included in the means.",fontsize=10,color=".35")
fig.savefig(root/"followup-analysis.png",dpi=200)
