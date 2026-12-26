import math, random, statistics, hashlib, json, sqlite3, tempfile, pathlib, collections, time, heapq, re, itertools, hmac
from statistics import mean, median

def result(metrics, chart, points, columns, rows, note):
    return dict(metrics=metrics, chart=chart, points=points, columns=columns, rows=rows, note=note)
def pct(x): return f'{100*x:.1f}%'
def f(x): return f'{x:.3f}'
def mae(a,b): return mean(abs(x-y) for x,y in zip(a,b))
def accuracy(a,b): return mean(x==y for x,y in zip(a,b))
def sigmoid(x): return 1/(1+math.exp(-max(-30,min(30,x))))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def percentile(a,q): return sorted(a)[min(len(a)-1,max(0,math.ceil(q*len(a))-1))]

def run(s):
    r=random.Random(147); rows=[]; fixed=[]; adaptive=[]; lbase=[]; lopt=[]; misses=[0,0]; deadline_misses=[0,0]; n=4+s
    for hour in range(24):
        light=max(0,math.sin((hour-6)*math.pi/12)); minimum=math.ceil(28+62*light); tariff=.30 if 16<=hour<=21 else .13
        brightness=min(100,minimum+2*s); demand=r.randint(7,16)+s*2; cloud=24+2.8*demand; edge=7+1.35*demand
        jobs=[(j,r.randint(4,24),r.choice([1,2,3])) for j in range(demand)]
        def missed(order):
            elapsed=0;late=0
            for _,deadline,duration in order:elapsed+=duration;late+=elapsed>deadline
            return late
        fifo=missed(jobs);edf=missed(sorted(jobs,key=lambda j:j[1]));deadline_misses[0]+=fifo;deadline_misses[1]+=edf
        a=n*40*tariff; b=n*(7+33*brightness/100)*tariff; fixed.append(a); adaptive.append(b); lbase.append(cloud); lopt.append(edge); misses[0]+=cloud>50; misses[1]+=edge>50
        rows.append((f'{hour:02}:00',f'{brightness}%',f'{minimum}%',round(a,2),round(b,2),round(cloud,1),round(edge,1),fifo,edf,'PASS' if brightness>=minimum else 'FAIL'))
    assert sum(adaptive)<sum(fixed) and all(row[-1]=='PASS' for row in rows)
    return result([('Daily energy cost',f'${sum(adaptive):,.2f}','Adaptive brightness'),('Cost reduction',pct(1-sum(adaptive)/sum(fixed)),'Against fixed brightness'),('p95 scheduling delay',f'{percentile(lopt,.95):.1f} ms',f'Modeled edge vs {percentile(lbase,.95):.1f} ms cloud'),('Ad deadline misses',str(deadline_misses[1]),f'FIFO: {deadline_misses[0]}; earliest deadline first')],('Hourly modeled cost ($)','Fixed','Adaptive'),[(f'{i:02}h',a,b) for i,(a,b) in enumerate(zip(fixed,adaptive))],['Hour','Brightness','Visibility floor','Fixed $','Adaptive $','Cloud ms','Edge ms','FIFO late','EDF late','Visibility'],rows,'Constrained brightness heuristic, simulated earliest-deadline-first ad scheduling, and modeled request latency. Not actual electricity bills, real network timing or live billboard access.')
