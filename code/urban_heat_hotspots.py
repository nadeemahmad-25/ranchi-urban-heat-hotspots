"""Ranchi Project 2: pre-monsoon surface hotspot persistence, 2013–2025."""
from pathlib import Path
import argparse, csv, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm, TwoSlopeNorm, Normalize
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from pyproj import Transformer
try:
    import rasterio
except ImportError:
    rasterio=None
    from osgeo import gdal, osr
    gdal.UseExceptions()

BATCHES=["2013_2016","2017_2019","2020_2022","2023_2025"]
CALENDAR=list(range(2013,2026))
NAVY="#152d40"; MUTED="#526472"; INSUFF="#adb4b9"; EXCLUDED="#e1e9e9"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"text.color":NAVY,"axes.labelcolor":MUTED,
 "axes.edgecolor":"#c9d2d6","xtick.color":MUTED,"ytick.color":MUTED,"savefig.facecolor":"white"})
ANOM=plt.get_cmap("RdBu_r"); PERSIST=ListedColormap(["#eee9dd","#f7d897","#e99a42","#a52a25"])
TRANS=ListedColormap(["#e8e7e0","#447fba","#df862c","#a52a25"])
WARD=ListedColormap(["#f5e9d6","#f5c27c","#de823b","#c54c32","#822039"])
def read(path):
    if rasterio:
        with rasterio.open(path) as ds:
            a=ds.read().astype("float64"); a[a==ds.nodata]=np.nan
            return dict(zip(ds.descriptions,a)),ds.transform.to_gdal(),ds.crs.to_wkt(),ds.crs.to_epsg()
    ds=gdal.Open(str(path)); a=ds.ReadAsArray().astype("float64")
    if a.ndim==2: a=a[None,:,:]
    names=[]
    for i in range(ds.RasterCount):
        bd=ds.GetRasterBand(i+1); names.append(bd.GetDescription());a[i][a[i]==bd.GetNoDataValue()]=np.nan
    s=osr.SpatialReference(ds.GetProjection());s.AutoIdentifyEPSG()
    return dict(zip(names,a)),ds.GetGeoTransform(),ds.GetProjection(),int(s.GetAuthorityCode(None))
def write_raster(path,arrays,gt,wkt):
    a=np.stack(list(arrays.values())).astype("float32");a[~np.isfinite(a)]=-9999
    if rasterio:
        from rasterio.transform import Affine
        with rasterio.open(path,"w",driver="GTiff",width=a.shape[2],height=a.shape[1],count=len(a),dtype="float32",
              crs=wkt,transform=Affine.from_gdal(*gt),nodata=-9999,compress="deflate",predictor=3) as d:
            d.write(a)
            for j,n in enumerate(arrays,1):d.set_band_description(j,n)
    else:
        d=gdal.GetDriverByName("GTiff").Create(str(path),a.shape[2],a.shape[1],len(a),gdal.GDT_Float32,["COMPRESS=DEFLATE","PREDICTOR=3"])
        d.SetGeoTransform(gt);d.SetProjection(wkt)
        for j,(n,b) in enumerate(zip(arrays,a),1):
            bd=d.GetRasterBand(j);bd.SetDescription(n);bd.SetNoDataValue(-9999);bd.WriteArray(b)
        d.FlushCache();d=None
def csvread(p):
    with p.open(newline="",encoding="utf-8-sig") as f:return list(csv.DictReader(f))
def csvwrite(p,rs):
    with p.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def finite(x,m):return x[m&np.isfinite(x)]
def pct(n,d):return float(100*n/d) if d else np.nan
def med(x,m):
    a=finite(x,m);return float(np.median(a)) if a.size else np.nan
def ys_from(b):return range(int(b[:4]),int(b[-4:])+1)
def load(root):
    root=Path(root)
    required=[f"{stem}_{b}.{ext}" for b in BATCHES for stem,ext in [
      ("Ranchi_P2_Audit_Dates","csv"),("Ranchi_P2_Audit_Years","csv"),
      ("Ranchi_P2_Observation_Support_v2","tif"),("Ranchi_P2_Production_Dates","csv"),
      ("Ranchi_P2_Production_Years","csv"),("Ranchi_P2_Annual_Thermal","tif")]]
    required+=["Ranchi_P2_Static_Covariates.tif","Ranchi_P2_Map_Context.tif","Ranchi_P2_Map_Boundaries.geojson"]
    missing=[f for f in required if not (root/f).is_file()]
    if missing: raise FileNotFoundError(f"Missing inputs: {missing}")
    s,gt,wkt,epsg=read(root/"Ranchi_P2_Static_Covariates.tif")
    eligible=s["municipal_mask"]==1
    assert epsg==32645 and gt==(321400.,100.,0.,2591800.,0.,-100.) and eligible.shape==(204,155)
    assert eligible.sum()==17256 and set(np.unique(s["ward_id"][eligible]))==set(range(1,54))
    for a in s.values(): assert np.isfinite(a[eligible]).all()
    ctx,cgt,_,ce=read(root/"Ranchi_P2_Map_Context.tif")
    assert ce==epsg and cgt==gt and ctx["full_municipal_mask"].shape==eligible.shape
    fullcity=ctx["full_municipal_mask"]==1
    assert fullcity.sum()==17483 and np.all(~eligible|fullcity)
    data={};checks=[];dates=[];audit=[]
    def num(r,k): return float(r[k])
    def flag(r,k): return int(float(r[k]))
    for b in BATCHES:
        d,g,_,e=read(root/f"Ranchi_P2_Annual_Thermal_{b}.tif")
        o,og,_,oe=read(root/f"Ranchi_P2_Observation_Support_v2_{b}.tif")
        assert g==og==gt and e==oe==epsg
        for ras in (d,o):
            assert np.array_equal(ras["municipal_mask"],s["municipal_mask"],equal_nan=True)
            assert all(v.shape==eligible.shape for v in ras.values())
        aa=csvread(root/f"Ranchi_P2_Audit_Years_{b}.csv");pp=csvread(root/f"Ranchi_P2_Production_Years_{b}.csv")
        a={int(x["year"]):x for x in aa};p={int(x["year"]):x for x in pp}
        assert len(aa)==len(a)==len(pp)==len(p) and set(a)==set(p)==set(ys_from(b))
        da=csvread(root/f"Ranchi_P2_Audit_Dates_{b}.csv");dp=csvread(root/f"Ranchi_P2_Production_Dates_{b}.csv")
        d0={x["date"]:x for x in da};d1={x["date"]:x for x in dp}
        assert len(da)==len(d0)==len(dp)==len(d1) and set(d0)==set(d1)
        for k,r in sorted(d1.items()):
            old=d0[k]
            assert int(r["year"]) in a and r["date"][:4]==r["year"] and int(r["month"]) in (4,5) and r["season"]=="Pre"
            for col in ["year","month","scenes","p2_pass"]: assert num(r,col)==num(old,col)
            for col in ["sensors","product_ids"]: assert sorted(r[col].split("|"))==sorted(old[col].split("|"))
            assert 0<=num(r,"municipal")<=1 and abs(num(old,"municipal")-num(r,"municipal"))<1e-8
            assert flag(r,"p2_pass")==int(num(r,"municipal")>=.60)
            audit.append(dict(date=k,year=int(r["year"]),scenes=int(r["scenes"]),sensors=r["sensors"],product_ids=r["product_ids"],
                       municipal_coverage_pct=100*num(r,"municipal"),p2_pass=flag(r,"p2_pass")))
            if flag(r,"p2_pass"): dates.append(dict(date=k,year=int(r["year"]),scenes=int(r["scenes"]),sensors=r["sensors"],product_ids=r["product_ids"],municipal_coverage_pct=100*num(r,"municipal")))
        for y in ys_from(b):
            q={k:d[f"{k}_{y}"] for k in ["lst","anomaly","ndvi","ndmi","obs","joint_obs","valid"]}
            for k in ["obs","valid"]: assert np.array_equal(q[k],o[f"{k}_{y}"],equal_nan=True)
            for k in ["p2_pre_dates","p2_passing_year","p2_repeat_fraction","candidate_dates"]: assert abs(num(a[y],k)-num(p[y],k))<1e-8
            n=flag(p[y],"p2_pre_dates"); pass_year=flag(p[y],"p2_passing_year")
            assert n==sum(r["year"]==y for r in dates)
            assert flag(p[y],"candidate_dates")==sum(r["year"]==y for r in audit)
            for k in ("obs","joint_obs","valid"):
                assert np.isfinite(q[k][eligible]).all() and np.all(q[k][eligible]==np.floor(q[k][eligible]))
                assert np.all(~np.isfinite(q[k][~eligible]))
            assert np.all((q["obs"][eligible]>=0)&(q["obs"][eligible]<=n))
            assert np.all((q["joint_obs"][eligible]>=0)&(q["joint_obs"][eligible]<=q["obs"][eligible]))
            repeat=eligible&(q["obs"]>=2);rep=repeat.sum()/eligible.sum()
            assert abs(rep-num(p[y],"p2_repeat_fraction"))<1e-8
            assert pass_year==int(n>=2 and rep>=.70)
            valid=repeat&bool(pass_year)
            assert np.array_equal(valid,q["valid"]==1)
            for k in ["lst","anomaly"]: assert np.array_equal(valid,np.isfinite(q[k]))
            for k in ["ndvi","ndmi"]: assert np.array_equal(valid&(q["joint_obs"]>=2),np.isfinite(q[k]))
            data[y]=q
            checks.append(dict(year=y,candidate_dates=flag(p[y],"candidate_dates"),qualified_pre_dates=n,passing_year=pass_year,
              repeat_cells=int(repeat.sum()),repeat_coverage_pct=pct(repeat.sum(),eligible.sum()),valid_thermal_cells=int(valid.sum()),
              joint_valid_cells=int(np.isfinite(q["ndvi"]).sum()),independent_audit_match=1))
    assert sorted(data)==CALENDAR
    boundaries=json.loads((root/"Ranchi_P2_Map_Boundaries.geojson").read_text())
    assert len(boundaries["features"])==53 and {int(f["properties"]["ward_id"]) for f in boundaries["features"]}==set(range(1,54))
    return s,eligible,fullcity,gt,wkt,data,checks,dates,audit,boundaries

def calculate(s,eligible,fullcity,data,checks):
    years=[r["year"] for r in checks if r["passing_year"]]
    N=len(years); assert N>=3
    min_persist=int(np.ceil(.75*N))
    a=np.stack([data[y]["anomaly"] for y in years]);nvalid=np.isfinite(a).sum(axis=0)
    common=eligible&(nvalid==N);possible=eligible&(nvalid>=min_persist);k=int(common.sum())
    assert k>0
    thresholds=np.percentile(a[:,common],80,axis=1)
    hot=np.isfinite(a)&(a>=thresholds[:,None,None])
    count=hot.sum(0);persist=common&(count>=min_persist)
    apersist=possible&(count>=np.ceil(.75*nvalid))
    # Primary true ten-year midpoint contrast; secondary original-period comparison.
    transition_maps={};transition_rows=[]
    for comparison,early_yrs,recent_yrs in [
        ("2013–2015 vs 2023–2025",[2013,2014,2015],[2023,2024,2025]),
        ("2017–2019 vs 2023–2025",[2017,2018,2019],[2023,2024,2025])]:
        if not set(early_yrs+recent_yrs).issubset(years): continue
        early=hot[[years.index(y) for y in early_yrs]].sum(0)>=2
        recent=hot[[years.index(y) for y in recent_yrs]].sum(0)>=2
        trans=np.where(common,early.astype(int)+2*recent.astype(int),np.nan)
        transition_maps[comparison]=trans
        for i,label in enumerate(["Neither period recurrent","Early recurrent only","Recent recurrent only","Recurrent in both periods"]):
            n=int((trans==i).sum());transition_rows.append(dict(comparison=comparison,category=label,cells=n,area_km2=n*.01,share_pct=pct(n,k)))
    assert transition_maps, "No supported complete comparison periods"
    primary=next(iter(transition_maps))
    annual=[]
    for i,y in enumerate(years):
        annual.append(dict(year=y,qualified_dates=next(r["qualified_pre_dates"] for r in checks if r["year"]==y),common_cells=k,
          p80_anomaly_C=float(thresholds[i]),hotspot_cells=int((hot[i]&common).sum()),hotspot_area_km2=.01*int((hot[i]&common).sum()),
          common_median_LST_C=med(data[y]["lst"],common),common_median_anomaly_C=med(a[i],common)))
    def jacc(x,y):
        den=(x|y).sum()
        return float((x&y).sum()/den) if den else float("nan")
    sensitivity=[]
    for label,quant,t in [("Q75",75,None),("Q80_primary",80,None),("Q90",90,None),("fixed_1C",None,1),("fixed_1p5C",None,1.5),("fixed_2C",None,2)]:
        th=np.percentile(a[:,common],quant,axis=1) if quant else np.repeat(t,N)
        p=common&((a>=th[:,None,None]).sum(0)>=min_persist)
        sensitivity.append(dict(scenario=label,domain_cells=k,persistent_cells=int(p.sum()),persistent_area_km2=.01*int(p.sum()),
          persistent_share_pct=pct(p.sum(),k),jaccard_with_primary_on_common_grid=jacc(p,persist)))
    sensitivity.append(dict(scenario=f"Q80_available_at_least_{min_persist}_years",domain_cells=int(possible.sum()),persistent_cells=int(apersist.sum()),
      persistent_area_km2=.01*int(apersist.sum()),persistent_share_pct=pct(apersist.sum(),possible.sum()),
      jaccard_with_primary_on_common_grid=jacc(apersist&common,persist)))
    wards=[]
    for w in range(1,54):
        z=eligible&(s["ward_id"]==w);cv=z&common;av=z&possible
        wc=int(z.sum());cc=int(cv.sum());ac=int(av.sum());pc=int((persist&z).sum());acp=int((apersist&z).sum())
        cov=pct(cc,wc);acov=pct(ac,wc);score=pct(pc,cc);ascore=pct(acp,ac)
        wards.append(dict(ward_id=w,eligible_cells=wc,eligible_area_km2=wc*.01,common_cells=cc,common_coverage_pct=cov,
          adequate_common_coverage=int(cov>=80),persistent_cells=pc,persistent_area_km2=pc*.01,
          persistent_share_supported_pct=score,rankable_persistent_share_pct=score if cov>=80 else np.nan,
          available_year_support_pct=acov,available_year_persistent_area_km2=acp*.01,
          available_year_persistent_share_pct=ascore if acov>=80 else np.nan))
    # Joint support must exist for all years for a period-median spectral comparison.
    support_joint=common&np.isfinite(np.stack([data[y]["ndvi"] for y in years])).all(0)&np.isfinite(np.stack([data[y]["ndmi"] for y in years])).all(0)
    covs={"NDVI":np.median(np.stack([data[y]["ndvi"] for y in years]),axis=0),
          "NDMI":np.median(np.stack([data[y]["ndmi"] for y in years]),axis=0),
          "built_fraction_2021":s["built_fraction"],"tree_fraction_2021":s["tree_fraction"],
          "crop_fraction_2021":s["crop_fraction"],"elevation_m":s["elevation"],
          "slope_deg":s["slope"],"water_distance_m":s["water_distance_m"]}
    spectral=[]
    for name,z in covs.items():
        domain=support_joint if name in ("NDVI","NDMI") else common
        for label,m in [("persistent",persist&domain),("other",~persist&domain)]:
            zz=finite(z,m)
            assert zz.size>0
            spectral.append(dict(variable=name,group=label,n_cells=len(zz),median=float(np.median(zz)),
               p25=float(np.percentile(zz,25)),p75=float(np.percentile(zz,75))))
    index_associations=[]
    for i,y in enumerate(years):
        for b in ["ndvi","ndmi"]:
            z=data[y][b];dom=common&np.isfinite(z);low,high=np.percentile(z[dom],[25,75])
            index_associations.append(dict(year=y,index=b.upper(),joint_cells=int(dom.sum()),lower_quartile_threshold=float(low),
               upper_quartile_threshold=float(high),median_anomaly_low_index_C=med(a[i],dom&(z<=low)),median_anomaly_high_index_C=med(a[i],dom&(z>=high)),
               high_minus_low_C=med(a[i],dom&(z>=high))-med(a[i],dom&(z<=low))))
    category=np.digitize(count/N,[.25,.50,.75])
    labels=[]
    for i,(low,high) in enumerate([(0,.25),(.25,.50),(.50,.75),(.75,1.0000001)]):
        nums=[n for n in range(N+1) if low<=n/N<high]
        labels.append(f"{min(nums)}–{max(nums)} years" if nums else "No possible count")
    freq=[dict(classification=lab,count_range=labels[i],cells=int((common&(category==i)).sum()),
          area_km2=.01*int((common&(category==i)).sum()),share_pct=pct((common&(category==i)).sum(),k))
          for i,lab in enumerate(["Rare","Occasional","Frequent","Persistent"])]
    return dict(years=years,checks=checks,min_persist=min_persist,a=a,nvalid=nvalid,common=common,possible=possible,thresholds=thresholds,hot=hot,count=count,persist=persist,apersist=apersist,
      transition=transition_maps[primary],transition_maps=transition_maps,primary_comparison=primary,annual=annual,sensitivity=sensitivity,wards=wards,transition_rows=transition_rows,
      spectral=spectral,index_associations=index_associations,support_joint=support_joint,category=category,labels=labels,frequency=freq)

def polygon_rings(g):
    t=g["type"]
    if t=="Polygon":return g["coordinates"]
    if t=="MultiPolygon":return [r for p in g["coordinates"] for r in p]
    if t=="GeometryCollection":return [r for a in g["geometries"] for r in polygon_rings(a)]
    return []
class Map:
    def __init__(self,gt,fullcity,boundary):
        self.ext=(gt[0]/1000,(gt[0]+155*100)/1000,(gt[3]-204*100)/1000,gt[3]/1000)
        self.fullcity=fullcity
        self.tr=Transformer.from_crs(4326,32645,always_xy=True);self.inv=Transformer.from_crs(32645,4326,always_xy=True)
        self.wards=[]
        for f in boundary["features"]:
            if f["properties"]["zone"]=="ward":
                for r in polygon_rings(f["geometry"]):
                    xy=np.array(r);x,y=self.tr.transform(xy[:,0],xy[:,1]);self.wards.append(np.c_[x,y]/1000)
        self.x=np.linspace(self.ext[0]+.05,self.ext[1]-.05,155);self.y=np.linspace(self.ext[3]-.05,self.ext[2]+.05,204)
    def draw(self,ax,z,cmap,norm,eligible,support,labels=True,ward=True):
        ex=self.ext; ax.set_extent(ex) if hasattr(ax,"set_extent") else None
        ax.set_xlim(ex[0]-1,ex[1]+1);ax.set_ylim(ex[2]-1,ex[3]+1);ax.set_aspect("equal");ax.set_facecolor("#f8faf9")
        background=np.where(self.fullcity,0,np.nan);background[eligible]=1
        ax.imshow(background,extent=ex,cmap=ListedColormap([EXCLUDED,INSUFF]),vmin=0,vmax=1,interpolation="nearest")
        im=ax.imshow(np.where(support,z,np.nan),extent=ex,cmap=cmap,norm=norm,interpolation="nearest")
        if ward:ax.add_collection(LineCollection(self.wards,color="#445967",linewidth=.31,alpha=.7,zorder=3))
        ax.contour(self.x,self.y,self.fullcity.astype(float),levels=[.5],colors=[NAVY],linewidths=.75,zorder=4)
        if labels:
            # Longitude/latitude labels at the reference axes, using projected graticules.
            xmin,xmax=ax.get_xlim();ymin,ymax=ax.get_ylim()
            los,las=self.inv.transform([xmin*1000,xmax*1000],[ymin*1000,ymax*1000])
            for lo in np.arange(np.ceil(min(los)/.05)*.05,max(los),.05):
                yy=np.linspace(min(las)-.03,max(las)+.03,100);xx,nn=self.tr.transform(np.full_like(yy,lo),yy)
                ax.plot(np.array(xx)/1000,np.array(nn)/1000,color="#dde1e1",ls=":",lw=.55,zorder=0)
            xt=np.arange(np.ceil(min(los)/.05)*.05,max(los),.05)
            tx,_=self.tr.transform(xt,np.full_like(xt,min(las)));ax.set_xticks(np.array(tx)/1000,[f"{v:.2f}°E" for v in xt],fontsize=7)
            yt=np.arange(np.ceil(min(las)/.05)*.05,max(las),.05)
            _,ty=self.tr.transform(np.full_like(yt,min(los)),yt);ax.set_yticks(np.array(ty)/1000,[f"{v:.2f}°N" for v in yt],fontsize=7)
            self.adorn(ax)
        else:ax.set_xticks([]);ax.set_yticks([])
        return im
    def adorn(self,ax):
        xmin,xmax=ax.get_xlim();ymin,ymax=ax.get_ylim()
        x=xmin+1;y=ymin+1;ax.plot([x,x+3],[y,y],color=NAVY,lw=2.3,zorder=8);ax.text(x,y-.28,"0",va="top",fontsize=7);ax.text(x+3,y-.28,"3 km",ha="right",va="top",fontsize=7)
        x=xmax-1;y=ymax-3;ax.annotate("",xy=(x,y+1.65),xytext=(x,y),arrowprops={"arrowstyle":"-|>","color":NAVY,"lw":1.1});ax.text(x,y+1.83,"N",ha="center",fontsize=8,weight="bold")
def header(fig,title,subtitle):
    fig.text(.045,.965,title,fontsize=22,weight="bold",va="top")
    fig.text(.045,.918,subtitle,fontsize=10.5,color=MUTED,va="top")
    fig.add_artist(Line2D([.045,.955],[.888,.888],lw=.7,color="#d4dddf",transform=fig.transFigure))
def foot(fig,text):
    fig.add_artist(Line2D([.045,.955],[.055,.055],lw=.7,color="#d4dddf",transform=fig.transFigure))
    fig.text(.045,.037,text,fontsize=9,color=MUTED,va="center")
def legend(fig,handles,y=.09,ncol=3):
    fig.legend(handles=handles,loc="center",bbox_to_anchor=(.5,y),ncol=ncol,frameon=False,fontsize=9)
def baselegend():
    return [Line2D([0],[0],color=NAVY,label="Municipal / ward outline"),Patch(facecolor=EXCLUDED,label="Non-eligible municipal surface"),Patch(facecolor=INSUFF,label="Insufficient analytical support")]
def save(fig,p):
    fig.savefig(p,dpi=220,bbox_inches=None);plt.close(fig)

def figures(mp,s,eligible,fullcity,data,r,out):
    common=r["common"];a=r["a"];h=r["hot"];p=r["persist"];n=r["count"];k=common.sum()
    # Figure 1: central 2024 anomaly and q80 map.
    i=r["years"].index(2024);fig=plt.figure(figsize=(13,8.4));header(fig,"Identifying annual surface heat hotspots","Ranchi, Jharkhand  |  April–May 2024  ·  Within-city anomaly and relative hotspot definition")
    ax=fig.add_axes([.08,.22,.39,.59]);im=mp.draw(ax,a[i],ANOM,TwoSlopeNorm(vmin=-5,vcenter=0,vmax=5),eligible,common)
    ax.set_title("Pre-monsoon LST anomaly (°C)",loc="left",weight="bold",pad=12)
    ax=fig.add_axes([.55,.22,.39,.59]);im2=mp.draw(ax,h[i].astype(float),ListedColormap(["#e9e2d3","#b33128"]),BoundaryNorm([-.5,.5,1.5],2),eligible,common)
    ax.set_title("Hottest fifth of the common domain",loc="left",weight="bold",pad=12)
    c=fig.colorbar(im,cax=fig.add_axes([.125,.16,.30,.022]),orientation="horizontal",extend="both",ticks=[-5,-2.5,0,2.5,5]);c.set_label("Departure from same-date city median (°C)")
    fig.text(.745,.174,f"2024 cutoff: +{r['thresholds'][i]:.2f}°C",ha="center",weight="bold",fontsize=11)
    fig.text(.745,.132,f"{(h[i]&common).sum()*.01:.2f} km² in top quintile",ha="center",color=MUTED,fontsize=10)
    legend(fig,baselegend()+[Patch(fc="#b33128",label="Annual hotspot"),Patch(fc="#e9e2d3",label="Other common land")],.088,5)
    foot(fig,"Annual rank-based hotspots describe relative warm surfaces, not statistically significant clusters or air-temperature exposure.")
    save(fig,out/"01_Annual_Hotspot_2024.png")
    # Figure 2: all annual threshold maps; no interpolated unsupported year.
    years=r["years"];N=len(years)
    fig=plt.figure(figsize=(14,14));header(fig,"Annual pre-monsoon hotspot atlas",f"2013–2025  |  {N} supported years; unsupported years omitted  ·  Identical {k*.01:.2f} km² common land")
    nrows=int(np.ceil(N/4)); ht=.72/nrows
    for i,y in enumerate(years):
        row,col=divmod(i,4);ax=fig.add_axes([.045+col*.234,.85-(row+1)*ht+.02,.223,ht-.035])
        mp.draw(ax,h[i].astype(float),ListedColormap(["#e9e2d3","#b33128"]),BoundaryNorm([-.5,.5,1.5],2),eligible,common,labels=False)
        ax.set_title(f"{y}   |   ≥ {r['thresholds'][i]:+.2f}°C",fontsize=10,weight="bold",pad=4)
    legend(fig,[Patch(fc="#b33128",label="Top 20% annual anomaly"),Patch(fc="#e9e2d3",label="Other common land")]+baselegend(),.095,3)
    foot(fig,"Thresholds are recalculated by year from the same common cells. These are relative ranks, not a warming trend.")
    save(fig,out/"02_Annual_Hotspot_Atlas.png")
    category=r["category"]; labels=r["labels"]
    fig=plt.figure(figsize=(13,8.5));header(fig,"Persistent surface heat hotspots",f"Ranchi, Jharkhand  |  Pre-monsoon recurrence across {N} supported years (2013–2025)")
    ax=fig.add_axes([.075,.17,.52,.65]);mp.draw(ax,category,PERSIST,BoundaryNorm(np.arange(-.5,4.5),4),eligible,common)
    ax2=fig.add_axes([.63,.27,.32,.42]);ns=[int((common&(category==i)).sum()) for i in range(4)]
    for i,(label,v) in enumerate(zip(labels,ns)):
        ax2.barh(3-i,v/k*100,color=PERSIST(i),height=.6);ax2.text(v/k*100+.9,3-i,f"{v/k*100:.1f}%  |  {v*.01:.2f} km²",va="center",fontsize=9)
    ax2.set_yticks(range(4),labels[::-1]);ax2.set_xlim(0,max(ns)/k*100+27);ax2.set_xlabel("Share of common eligible land (%)");ax2.grid(axis="x",color="#e2e5e5",lw=.55);ax2.set_axisbelow(True);ax2.spines[["top","right","left"]].set_visible(False)
    fig.text(.63,.795,f"{p.sum()*.01:.2f} km²",fontsize=27,weight="bold",color="#a52a25")
    fig.text(.63,.75,f"{pct(p.sum(),k):.1f}% of common land is persistent",fontsize=12)
    fig.text(.63,.18,f"{(common&(n==N)).sum()*.01:.2f} km² occurred in all {N} years.",fontsize=11,weight="bold")
    legend(fig,[Patch(fc=PERSIST(i),label=lab) for i,lab in enumerate(labels[:3]+[labels[3]+" (persistent)"])]+baselegend(),.09,4)
    foot(fig,f"Annual hotspots = top quintile; persistence = ≥{r['min_persist']}/{N} years. Common coverage: {pct(k,eligible.sum()):.2f}% of eligible municipal land.")
    save(fig,out/"03_Hotspot_Persistence.png")
    # Figure 4: ward screening, flag insufficient common coverage rather than assign zero.
    wardgrid=np.full(common.shape,np.nan)
    for w in r["wards"]:
        if w["adequate_common_coverage"]:wardgrid[eligible&(s["ward_id"]==w["ward_id"])]=w["rankable_persistent_share_pct"]
    fig=plt.figure(figsize=(13,8.5));header(fig,"Ward-level persistent hotspot screening","Persistent area as a percentage of supported eligible terrestrial land  |  Minimum 80% ward common coverage")
    ax=fig.add_axes([.07,.215,.52,.595]);im=mp.draw(ax,wardgrid,WARD,BoundaryNorm([0,5,10,20,35,100],5),eligible,np.isfinite(wardgrid))
    # Label top wards only and insufficient ward clusters with plot-specific text in table.
    ww=sorted([w for w in r["wards"] if w["adequate_common_coverage"]],key=lambda x:x["rankable_persistent_share_pct"],reverse=True)[:8]
    for w in ww[:5]:
        rr,cc=np.where(eligible&(s["ward_id"]==w["ward_id"]));ax.text(mp.x[int(np.median(cc))],mp.y[int(np.median(rr))],str(w["ward_id"]),ha="center",va="center",weight="bold",fontsize=8,color=NAVY,bbox={"boxstyle":"round,pad=.15","facecolor":"white","edgecolor":"none","alpha":.9},zorder=9)
    c=fig.colorbar(im,cax=fig.add_axes([.13,.158,.37,.018]),orientation="horizontal",ticks=[0,5,10,20,35,100]);c.set_label("Persistent share of common ward land (%)")
    ax2=fig.add_axes([.66,.25,.27,.48]);v=[w["rankable_persistent_share_pct"] for w in ww][::-1]
    ax2.barh(range(len(v)),v,color="#bc5131",height=.55);ax2.set_yticks(range(len(v)),[f"Ward {w['ward_id']}" for w in ww][::-1])
    for i,(q,w) in enumerate(zip(v,ww[::-1])):ax2.text(q+.8,i,f"{q:.1f}%  ({w['persistent_area_km2']:.2f} km²)",va="center",fontsize=8)
    ax2.set_xlim(0,max(v)+24);ax2.set_xlabel("Persistent hotspot share (%)");ax2.grid(axis="x",color="#e2e5e5",lw=.55);ax2.set_axisbelow(True);ax2.spines[["top","right","left"]].set_visible(False)
    fig.text(.65,.78,"Highest supported hotspot shares",weight="bold",fontsize=11)
    bad=[str(w["ward_id"]) for w in r["wards"] if not w["adequate_common_coverage"]]
    fig.text(.61,.178,f"{len(bad)} wards unranked (<80% support)",fontsize=10,weight="bold")
    fig.text(.61,.142,"Grey wards: insufficient common coverage.\nThey are not classified as low-heat wards.",fontsize=9,color=MUTED)
    legend(fig,[Line2D([0],[0],color=NAVY,label="Municipal / ward outline"),Patch(fc=EXCLUDED,label="Non-eligible surface"),Patch(fc=INSUFF,label="Unranked ward")],.08,3)
    foot(fig,"Ward colors represent aggregated shares, not cell-level classification or population exposure.")
    save(fig,out/"04_Ward_Hotspot_Screening.png")
    # Figure 5: descriptive early-recent recurrence.
    fig=plt.figure(figsize=(13,8.5));header(fig,"Early-to-recent hotspot recurrence",r["primary_comparison"]+"  |  Recurrent = hotspot in at least two of three selected years")
    ax=fig.add_axes([.075,.17,.52,.65]);mp.draw(ax,r["transition"],TRANS,BoundaryNorm(np.arange(-.5,4.5),4),eligible,common)
    ax2=fig.add_axes([.65,.32,.29,.39]);rs=[w for w in r["transition_rows"] if w["comparison"]==r["primary_comparison"]]
    for i,w in enumerate(rs):ax2.barh(3-i,w["share_pct"],color=TRANS(i),height=.62);ax2.text(w["share_pct"]+1,3-i,f"{w['area_km2']:.2f} km²",fontsize=9,va="center")
    ax2.set_yticks(range(4),["Both","Recent only","Early only","Neither"]);ax2.set_xlim(0,94);ax2.set_xlabel("Share of common land (%)");ax2.grid(axis="x",color="#e1e5e5",lw=.55);ax2.spines[["top","right","left"]].set_visible(False);ax2.set_axisbelow(True)
    fig.text(.65,.77,"Recurrent hotspots in both periods",weight="bold",fontsize=11);fig.text(.65,.72,f"{rs[3]['area_km2']:.2f} km²",fontsize=24,color="#a52a25",weight="bold")
    fig.text(.64,.2,"Changes in relative recurrence are not\nabsolute temperature trends.",fontsize=11,color=MUTED)
    legend(fig,[Patch(fc=TRANS(i),label=w["category"]) for i,w in enumerate(rs)]+baselegend(),.09,4)
    foot(fig,"Both periods use three annual maps, the same spatial support and ranks relative to each year.")
    save(fig,out/"05_Recurrence_Transition.png")
    # Figure 6: vegetation/moisture and fixed 2021 land cover contrasts.
    fig=plt.figure(figsize=(14.5,8.6));header(fig,"Surface characteristics of recurring hotspots","Same common grid  |  Medians and interquartile ranges of persistent versus other cells")
    keys=["NDVI","NDMI","built_fraction_2021","tree_fraction_2021","crop_fraction_2021","elevation_m","slope_deg","water_distance_m"]
    labels=["NDVI","NDMI","Built fraction (2021)","Tree fraction (2021)","Cropland fraction (2021)","Elevation (m)","Slope (°)","Distance to water (m)"]
    for i,(key,lab) in enumerate(zip(keys,labels)):
        row,col=divmod(i,4);ax=fig.add_axes([.065+col*.238,.54-row*.34,.18,.25])
        rr=[x for x in r["spectral"] if x["variable"]==key]
        for j,w in enumerate(rr):
            c="#ae392a" if j==0 else "#4d8398";v=w["median"];ax.errorbar(v,1-j,xerr=[[v-w["p25"]],[w["p75"]-v]],fmt="o",ms=7,color=c,capsize=4,lw=1.8)
        ax.set_yticks([0,1],["Other","Persistent"],fontsize=8);ax.set_ylim(-.5,1.5);ax.set_title(lab,loc="left",weight="bold",fontsize=10)
        ax.grid(axis="x",color="#e1e5e5",lw=.6);ax.spines[["top","right","left"]].set_visible(False)
    legend(fig,[Line2D([0],[0],color="#ae392a",marker="o",label="Persistent hotspot"),Line2D([0],[0],color="#4d8398",marker="o",label="Other common cell")],.089,2)
    foot(fig,"Static 2021 fractions do not reconstruct historical land cover; these are descriptive associations, not causal effects.")
    save(fig,out/"06_Surface_Characteristics.png")

    # Figure 7: coverage and Q80 threshold. Unsupported year remains visible.
    fig=plt.figure(figsize=(13,8));header(fig,"Annual observation support and hotspot thresholds","April–May 2013–2025  |  Date qualification and repeat spatial support determine usable years")
    xs=np.arange(len(CALENDAR)); ck=r["checks"]
    ax=fig.add_axes([.085,.57,.85,.25])
    ax.bar(xs-.16,[z["candidate_dates"] for z in ck],width=.3,color="#9db3bf",label="Candidate dates")
    ax.bar(xs+.16,[z["qualified_pre_dates"] for z in ck],width=.3,color="#267f80",label="Qualified dates")
    ax.set_ylabel("Acquisition dates");ax.set_xticks(xs,[]);ax.legend(frameon=False,ncol=2,loc="upper left")
    ax.grid(axis="y",alpha=.22);ax.set_axisbelow(True)
    ax2=fig.add_axes([.085,.32,.85,.18])
    ax2.plot(xs,[z["repeat_coverage_pct"] for z in ck],".-",color="#267f80",lw=1.8)
    ax2.axhline(70,color="#916e4d",ls="--",lw=1);ax2.text(.1,73,"70% requirement",fontsize=8,color="#916e4d")
    ax2.set_ylim(-5,113);ax2.set_ylabel("Repeat support (%)");ax2.set_xticks(xs,[])
    ax3=fig.add_axes([.085,.115,.85,.15])
    q={d["year"]:d["p80_anomaly_C"] for d in r["annual"]}; yy=[q.get(y,np.nan) for y in CALENDAR]
    ax3.plot(xs,yy,"o-",color="#b84530",lw=1.8,ms=4);ax3.set_ylabel("Q80 anomaly (°C)")
    ax3.set_xticks(xs,[str(y) for y in CALENDAR],fontsize=9);ax3.set_xlabel("Year")
    for z in [ax,ax2,ax3]:
        for i,d in enumerate(ck):
            if not d["passing_year"]:z.axvspan(i-.42,i+.42,color="#b3b9bc",alpha=.24,zorder=0)
        z.set_xlim(-.6,len(xs)-.4);z.spines[["top","right"]].set_visible(False)
    ax2.annotate("2021: only one qualified date",xy=(CALENDAR.index(2021),0),xytext=(CALENDAR.index(2021)-3,30),arrowprops={"arrowstyle":"->","color":MUTED},fontsize=9)
    foot(fig,"At least two qualifying dates and ≥70% of eligible cells with two valid observations; missing years are not interpolated.")
    save(fig,out/"07_Annual_Coverage_and_Thresholds.png")

    # Figure 8: sensitivity, with separate available-year result.
    sens=r["sensitivity"][:6]; labs=["Top 25%","Top 20% (primary)","Top 10%","Anomaly ≥1°C","Anomaly ≥1.5°C","Anomaly ≥2°C"]
    fig=plt.figure(figsize=(13,7.5));header(fig,"Sensitivity of persistent hotspot definition",f"Same {k*.01:.2f} km² common grid  |  Persistent = at least {r['min_persist']} supported years")
    left=fig.add_axes([.19,.24,.39,.54]);right=fig.add_axes([.64,.24,.29,.54])
    vals=[v["persistent_area_km2"] for v in sens];jac=[v["jaccard_with_primary_on_common_grid"] for v in sens]
    for j,(v,jv) in enumerate(zip(vals,jac)):
        cc="#b84530" if j==1 else "#5a8798"
        left.barh(5-j,v,color=cc,height=.62);left.text(v+.35,5-j,f"{v:.2f}",va="center",fontsize=9)
        right.barh(5-j,jv,color=cc,height=.62);right.text(jv+.02,5-j,f"{jv:.2f}",va="center",fontsize=9)
    left.set_yticks(range(6),labs[::-1]);right.set_yticks(range(6),[])
    left.set_xlim(0,max(vals)*1.25);right.set_xlim(0,1.16)
    left.set_xlabel("Persistent area (km²)");right.set_xlabel("Jaccard overlap with primary")
    for z in [left,right]:z.grid(axis="x",color="#e2e5e5");z.set_axisbelow(True);z.spines[["top","right","left"]].set_visible(False)
    av=r["sensitivity"][-1]
    fig.text(.12,.145,f"Available-year check: ≥{r['min_persist']} valid years; ≥75% of those years hot  |  {av['domain_cells']*.01:.2f} km² domain  |  {av['persistent_area_km2']:.2f} km² persistent",fontsize=11,weight="bold")
    foot(fig,"Alternative annual thresholds affect the persistent extent. Available-year analysis uses the primary thresholds and a different domain.")
    save(fig,out/"08_Hotspot_Definition_Sensitivity.png")

    # Figure 9: annual spectral quartile contrast (same-date joint index support).
    fig=plt.figure(figsize=(13,7.2));header(fig,"Annual vegetation and moisture-related thermal contrasts","Median anomaly in upper minus lower quartile of annual NDVI or NDMI on common land")
    ax=fig.add_axes([.085,.23,.86,.55])
    for name,col in [("NDVI","#278d72"),("NDMI","#397eaf")]:
        z={a["year"]:a["high_minus_low_C"] for a in r["index_associations"] if a["index"]==name}
        yy=[z.get(y,np.nan) for y in CALENDAR]
        ax.plot(xs,yy,"o-",color=col,lw=2.2,label=name)
    ax.axhline(0,color=NAVY,lw=.8);ax.set_xticks(xs,[str(y) for y in CALENDAR],fontsize=9);ax.set_ylabel("High-minus-low index anomaly (°C)");ax.set_xlabel("Year")
    ax.axvspan(CALENDAR.index(2021)-.4,CALENDAR.index(2021)+.4,color="#b3b9bc",alpha=.24)
    ax.legend(frameon=False,ncol=2,loc="upper center",bbox_to_anchor=(.5,1.10));ax.grid(axis="y",alpha=.3);ax.spines[["top","right"]].set_visible(False)
    fig.text(.085,.145,"Negative values indicate cooler surfaces in the higher index quartile; 2021 has no seasonal estimate.",fontsize=11,weight="bold")
    foot(fig,"Descriptive contrasts of annual composites, not measured causal cooling or independent pixel-level estimates.")
    save(fig,out/"09_Annual_Index_Thermal_Contrast.png")

def run(input_dir,output_dir):
    out=Path(output_dir);fig=out/"figures";tab=out/"tables";ras=out/"rasters"
    for p in (fig,tab,ras):p.mkdir(parents=True,exist_ok=True)
    s,eligible,fullcity,gt,wkt,data,checks,dates,audit,bound=load(input_dir)
    r=calculate(s,eligible,fullcity,data,checks);years=r["years"];N=len(years)
    for name,v in [("all_candidate_dates",audit),("coverage_audit",checks),("qualified_pre_monsoon_dates",dates),("annual_hotspot_thresholds",r["annual"]),
      ("ward_hotspot_screening",r["wards"]),("threshold_sensitivity",r["sensitivity"]),("recurrence_transition",r["transition_rows"]),
      ("surface_characteristics",r["spectral"]),("annual_index_quartile_contrast",r["index_associations"]),("hotspot_frequency_distribution",r["frequency"])]:
        csvwrite(tab/(name+".csv"),v)
    c=r["common"];p=r["persist"]
    bands={"full_municipal_mask":fullcity.astype(float),"eligible_terrestrial_mask":eligible.astype(float),"valid_year_count":np.where(eligible,r["nvalid"],np.nan),
      "common_support":np.where(eligible,c,np.nan),"hotspot_year_count":np.where(c,r["count"],np.nan),"persistent_hotspot":np.where(c,p,np.nan),
      "available_year_persistence":np.where(r["possible"],r["apersist"],np.nan),"early_recent_recurrence":r["transition"]}
    if len(r["transition_maps"])>1:bands["2017_2019_recent_recurrence"]=list(r["transition_maps"].values())[1]
    for i,y in enumerate(years):bands[f"annual_hotspot_{y}"]=np.where(c,r["hot"][i],np.nan)
    write_raster(ras/"Ranchi_Hotspot_Persistence_2013_2025.tif",bands,gt,wkt)
    figures(Map(gt,fullcity,bound),s,eligible,fullcity,data,r,fig)
    meta={"study_years":CALENDAR,"supported_years":years,"excluded_years":[y for y in CALENDAR if y not in years],
      "candidate_dates":len(audit),"qualified_dates_all_years":len(dates),"qualified_dates_included":sum(d["year"] in years for d in dates),
      "full_municipal_cells":int(fullcity.sum()),"eligible_terrestrial_cells":int(eligible.sum()),"common_cells":int(c.sum()),
      "common_coverage_pct":pct(c.sum(),eligible.sum()),"persistent_cells":int(p.sum()),"persistent_area_km2":int(p.sum())*.01,"persistent_share_pct":pct(p.sum(),c.sum()),
      "all_supported_years_hotspot_cells":int((c&(r["count"]==N)).sum()),"available_year_support_cells":int(r["possible"].sum()),"available_year_persistent_cells":int(r["apersist"].sum()),
      "unranked_wards":[w["ward_id"] for w in r["wards"] if not w["adequate_common_coverage"]],
      "available_year_unranked_wards":[w["ward_id"] for w in r["wards"] if not w["available_year_support_pct"]>=80],
      "joint_spectral_common_cells":int(r["support_joint"].sum()),"threshold_percentile":80,"persistent_years":r["min_persist"],
      "persistent_fraction_pct":75,"minimum_ward_common_coverage_pct":80,"primary_period_comparison":r["primary_comparison"],"grid":"EPSG:32645; 100 m"}
    (out/"analysis_metadata.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(json.dumps(meta,indent=2));return meta
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--input",default="../local-inputs");ap.add_argument("--output",default="../reproduced-results")
    args=ap.parse_args();run(args.input,args.output)
