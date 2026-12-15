from audit import *
def support(e,d1,h):
    # upper bound on displacement in direction e from radar to any allowed 18:28 position.
    b=ecef(*radar);p=ecef(*radar,h);up=(ecef(*radar,10000)-b)/10000
    rmin=A*(1-E)
    s=sat(-1905.096)
    dist=length(s-p); q=(s-p)/dist
    low=(12480+495679-58)*C/2e6-length(s-perth)
    # Satellite above local horizon for every allowed position and altitude <= 13 km.
    assert (s-b)@up-d1-length(s-b)*d1/rmin-13000>0
    corner=h*d1/rmin
    vmin=-.5*d1*d1/rmin
    a=(dist*dist+(d1+corner)**2-low**2)/(2*dist)+corner
    w=q-(q@up)*up
    a=(a-min(vmin*(q@up),0))/length(w)
    w=w/length(w)
    f=e-(e@up)*up
    upper=max(0,(e@up)*vmin)
    if a>=d1*(w@f)/length(f):
        return upper+d1*length(f)
    return upper+a*(w@f)+np.sqrt(d1*d1-a*a)*length(f-w*(w@f))
def bounds(rows):
    out=[]
    for r,case in zip(rows,read('refined')):
        x,y=float(case['x39']),float(case['y39']);p=np.radians(float(r['course39_deg']))
        cap=float(case['speed']);v=cap*1852/3600;radius=float(case['radius'])*1852
        course=vel(x,y,np.sin(p),np.cos(p))
        nom=ecef(*radar);end=ecef(x,y);chord=end-nom
        leg=end-ecef(float(case['x28']),float(case['y28']))
        z=leg/length(leg)
        upper=support(z,radius+v*362.904,11470.115413384721)
        upper0=support(z,radius+v*362.904,0.)
        lower=(chord@z-upper)
        assert lower<=length(leg)+1.e-5
        ob=dict(site=r['site'],mode=r['mode'],product=r['product'],level=r['level'],cap=cap,minimum_projected_nm=lower/1852)
        x,y=map(float,(case['x28'],case['y28']))
        h=11470.115413384721
        # Triangle inequality on the earlier R-channel burst 9 seconds before anchor.
        ob['max_err2805_us']=bto(-1914.096,x,y,h)-12500+9*v*(1+h/(A*(1-E)))*2e6/C
        x,y=map(float,(case['x39'],case['y39']))
        q=sat(-1202)-ecef(x,y,h)
        ob['up100fpm_Hz']=q@(ecef(x,y,h)-ecef(x,y))/(h*length(q))*1646652500*.508/C
        for omega in [3,1,.5]:
            def waste(e):
                theta=np.arccos(e@course)
                return (theta-np.sin(min(theta,np.pi/2)))/np.radians(omega)
            ob['radar_slack_'+str(omega)+'_nm']=(radius+v*(1066-waste(chord/length(chord)))-length(chord))/1852
            ob['any_height_slack_'+str(omega)+'_nm']=(v*(703.096-waste(z))-chord@z+upper0)/1852
            ob['timing_slack_'+str(omega)+'_nm']=(v*(703.096-waste(z))-lower)/1852
        out.append(ob)
    save('projection',out)
if __name__=='__main__':bounds(read('turns'))
