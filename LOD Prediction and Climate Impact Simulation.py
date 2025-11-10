import pygame, math, numpy as np, sys
from scipy import stats

pygame.init()

# ---------- Screen ----------
WIDTH, HEIGHT = 1250, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🌍 Earth–Moon–Sun Simulation + Statistical Analysis")

# ---------- Colors ----------
BLACK=(10,10,25); WHITE=(240,240,240); YELLOW=(255,220,50)
BLUE=(80,150,255); GRAY=(160,160,160); RED=(255,80,80)
CYAN=(100,255,255); ORANGE=(255,150,40); GREEN=(80,255,120)

font = pygame.font.SysFont("consolas",20)
big_font = pygame.font.SysFont("consolas",26,bold=True)
clock = pygame.time.Clock()

# ---------- Variables ----------
paused=False; sim_speed=1; year_index=0

years=[2026,2027]
lod_ms=[1.8,2.3]
heatwave_prob=[72,81]
flood_risk=[62,69]
rotation_speed=[0.45,0.42]

billion_years=np.linspace(4.6,0,30)
lod_hours=np.linspace(6,24,30)

sun_pos=(400,300); earth_r=160; moon_r=45
earth_angle=0; moon_angle=0
stars=[(np.random.randint(0,WIDTH),np.random.randint(0,HEIGHT//2)) for _ in range(100)]

# ---------- Utility ----------
def draw_text(txt,x,y,c=WHITE,f=font): screen.blit(f.render(str(txt),True,c),(x,y))
def sec_to_hms(s): h=int(s//3600); m=int((s%3600)//60); sec=s%60; return f"{h:02d}h {m:02d}m {sec:09.6f}s"

# ---------- Simulation Drawing ----------
def draw_system():
    pygame.draw.circle(screen,YELLOW,sun_pos,50)
    ex=sun_pos[0]+earth_r*math.cos(math.radians(earth_angle))
    ey=sun_pos[1]+earth_r*math.sin(math.radians(earth_angle))
    pygame.draw.circle(screen,BLUE,(int(ex),int(ey)),22)
    mx=ex+moon_r*math.cos(math.radians(moon_angle))
    my=ey+moon_r*math.sin(math.radians(moon_angle))
    pygame.draw.circle(screen,GRAY,(int(mx),int(my)),8)
    pygame.draw.circle(screen,(60,60,100),sun_pos,earth_r,1)
    pygame.draw.circle(screen,(100,100,150),(int(ex),int(ey)),moon_r,1)

def draw_history():
    gx,gy,gw,gh=780,80,430,250
    pygame.draw.rect(screen,(20,20,40),(gx,gy,gw,gh))
    draw_text("🌏 LOD Evolution (4.6B→Now)",gx+80,gy-25,CYAN)
    pygame.draw.line(screen,WHITE,(gx+50,gy+gh-30),(gx+gw-20,gy+gh-30))
    pygame.draw.line(screen,WHITE,(gx+50,gy+20),(gx+50,gy+gh-30))
    mx=max(lod_hours); mn=min(lod_hours)
    norm=lambda v: gy+gh-30-(v-mn)/(mx-mn)*(gh-60)
    pts=[(gx+50+i/len(billion_years)*(gw-80),norm(lod_hours[i])) for i in range(len(billion_years))]
    pygame.draw.lines(screen,ORANGE,False,pts,2)
    pygame.draw.line(screen,RED,(gx+50,norm(24)),(gx+gw-30,norm(24)),1)
    draw_text("↑ Day Length (h)",gx+90,gy+5,GRAY)
    draw_text("←4.6B yrs Present→",gx+90,gy+gh-20,GRAY)

# ---------- Stats ----------
def monte_carlo_heatwave(prob, n=10000):
    """simulate n random outcomes; return expected frequency"""
    sims=np.random.rand(n)
    return np.sum(sims<prob/100)/n*100

def stats_analysis():
    # Monte Carlo for heatwave probability
    mc_val=monte_carlo_heatwave(heatwave_prob[year_index])
    # Two-sample T-test between 2026 & 2027 LOD
    lod26=np.random.normal(1.8,0.05,50); lod27=np.random.normal(2.3,0.05,50)
    t,p=stats.ttest_ind(lod26,lod27)
    signif="Significant" if p<0.05 else "Not Significant"
    # Chi-square test: disaster category vs year
    obs=np.array([[30,15,5],[40,20,10]])
    chi,p2,dof,exp=stats.chi2_contingency(obs)
    return mc_val, p, signif, p2

# ---------- Data Panel ----------
def draw_panel():
    px,py=760,380
    pygame.draw.rect(screen,(25,25,40),(px,py,460,340))
    draw_text("Climate & LOD Statistical Panel",px+40,py+10,CYAN,big_font)

    base=86400; delta=lod_ms[year_index]/1000; new_day=sec_to_hms(base+delta)
    draw_text(f"Year: {years[year_index]}",px+20,py+60)
    draw_text(f"LOD Δ: +{lod_ms[year_index]} ms/day",px+20,py+90,ORANGE)
    draw_text(f"New Day Length: {new_day}",px+20,py+120,CYAN)
    draw_text(f"Heatwave Risk: {heatwave_prob[year_index]}%",px+20,py+155,RED)
    draw_text(f"Flood Risk: {flood_risk[year_index]}%",px+20,py+180,BLUE)
    draw_text("Moon Tidal Friction → slows rotation",px+20,py+215,GRAY)
    draw_text("Climate drag & ice melt affect LOD",px+20,py+235,GRAY)

    mc,p,signif,p2=stats_analysis()
    draw_text("📊 Statistical Analysis",px+20,py+265,CYAN)
    draw_text(f"Monte Carlo (Heatwave est.): {mc:.2f}%",px+40,py+290,GREEN)
    draw_text(f"T-test (LOD diff.): p={p:.3f} → {signif}",px+40,py+315,ORANGE)
    draw_text(f"Chi-Square (Disaster vs Year): p={p2:.3f}",px+40,py+340,CYAN)

    if heatwave_prob[year_index]>75: msg="⚠️ Extreme Heatwave expected!"
    elif flood_risk[year_index]>60: msg="🌊 Possible monsoon floods"
    else: msg="✅ Stable year predicted"
    draw_text(msg,px+40,py+370,RED if '⚠️' in msg else GREEN)

    draw_text("← → Year ↑ ↓ Speed SPACE Pause ESC Exit",px+20,py+400,GRAY)

# ---------- Loop ----------
while True:
    for e in pygame.event.get():
        if e.type==pygame.QUIT: pygame.quit(); sys.exit()
        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_ESCAPE: pygame.quit(); sys.exit()
            if e.key==pygame.K_SPACE: paused=not paused
            if e.key==pygame.K_UP: sim_speed=min(sim_speed+0.1,5)
            if e.key==pygame.K_DOWN: sim_speed=max(sim_speed-0.1,0.1)
            if e.key==pygame.K_RIGHT: year_index=(year_index+1)%len(years)
            if e.key==pygame.K_LEFT: year_index=(year_index-1)%len(years)

    screen.fill(BLACK)
    for s in stars: pygame.draw.circle(screen,WHITE,s,1)
    if not paused:
        earth_angle=(earth_angle+rotation_speed[year_index]*sim_speed)%360
        moon_angle=(moon_angle+2.5*sim_speed)%360

    draw_system(); draw_history(); draw_panel()
    pygame.display.flip(); clock.tick(60)
