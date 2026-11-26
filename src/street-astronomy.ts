export const nightDate='2026-11-26T13:00:00Z'; // 22:00 KST, fixed rather than live weather.
const latitude=35.837;
const longitude=129.210;
const rad=Math.PI/180;
const wrap=(a:number)=>(a%360+360)%360;

// Approximate mean sidereal time; USNO GAST FAQ. No nutation/precession,
// proper motion, refraction or local terrain horizon in this short catalogue.
export function localSiderealDegrees(time:number,east=longitude) {
  const d=time/86400000+2440587.5-2451545;
  const t=d/36525;
  return wrap(280.46061837+360.98564736629*d+.000387933*t*t-t*t*t/38710000+east);
}

export function horizontalDirection(ra:number,dec:number,sidereal:number,lat=latitude):[number,number,number] {
  const h=(sidereal-ra)*rad, d=dec*rad, l=lat*rad;
  return [
    -Math.cos(d)*Math.sin(h),
    Math.sin(l)*Math.sin(d)+Math.cos(l)*Math.cos(d)*Math.cos(h),
    -(Math.cos(l)*Math.sin(d)-Math.sin(l)*Math.cos(d)*Math.cos(h)),
  ]; // x east, y up, z south.
}

export function approximateSolarDirection(time:number) {
  const d=time/86400000+2440587.5-2451545;
  const mean=wrap(357.528+.9856003*d)*rad;
  const ecliptic=wrap(280.460+.9856474*d+1.915*Math.sin(mean)+.020*Math.sin(2*mean))*rad;
  const obliquity=(23.439-.0000004*d)*rad;
  const ra=Math.atan2(Math.cos(obliquity)*Math.sin(ecliptic),Math.cos(ecliptic))/rad;
  const dec=Math.asin(Math.sin(obliquity)*Math.sin(ecliptic))/rad;
  return horizontalDirection(ra,dec,localSiderealDegrees(time));
}

export const kst=9*3600000;
const dayMs=86400000;
const clamp=(x:number)=>Math.max(0,Math.min(1,x));
function fade(a:number,b:number,x:number) {
  const t=clamp((x-a)/(b-a));
  return t*t*(3-2*t);
}
export function dateInKorea(time:number) {return new Date(time+kst).toISOString().slice(0,10);}
export function startOfKoreanDay(date:string) {
  if(!/^20\d\d-\d\d-\d\d$/.test(date))return NaN;
  const z=Date.parse(date+'T00:00:00+09:00');
  return Number.isFinite(z)&&dateInKorea(z)===date?z:NaN;
}
export function koreanMinutes(time:number) {return Math.floor((((time+kst)%dayMs+dayMs)%dayMs)/60000);}
export function sunsetInGyeongju(koreanDay:number) {
  // Refracted upper limb is conventionally visible until centre = −0.833°.
  // This estimates a sea-level horizon; an actual Gyeongju ridge can hide it earlier.
  let a=koreanDay+12*3600000,b=koreanDay+23*3600000;
  const limit=Math.sin(-.833*rad);
  for(let i=0;i<24;i++){
    const m=(a+b)*.5;
    if(approximateSolarDirection(m)[1]>limit)a=m;
    else b=m;
  }
  return (a+b)*.5;
}
export function naturalFrame(time:number){
  const direction=approximateSolarDirection(time);
  const altitude=Math.asin(direction[1])/rad;
  const day=fade(-9,18,altitude);
  const warmth=fade(-9,-1.2,altitude)*(1-fade(3,17,altitude));
  const afterglow=fade(-13,-5.5,altitude)*(1-fade(-3,6,altitude));
  // A reproducible cloud panorama bearing + visibility profile, not meteorology.
  const dayIndex=Math.floor((time+kst)/dayMs);
  let seed=Math.imul(dayIndex^0x38c2fa,0x45d9f3b);
  seed=Math.imul(seed^(seed>>>16),0x45d9f3b);
  const cloudOffset=(seed>>>0)/4294967296;
  const clouds=.48+((seed>>>12)&255)/820;
  return {direction,altitude,day,warmth,afterglow,cloudOffset,clouds,stars:1-fade(-15,-5,altitude)};
}
