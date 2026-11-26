import presets from './gyeongju-sky-presets.json';
export type SkyFamily=keyof typeof presets;
export type ForecastSample={code:number;cover:number;visibility:number;precipitation:number};
type Forecast={hourly?:{
  time?:unknown;weather_code?:unknown;cloud_cover?:unknown;
  visibility?:unknown;precipitation?:unknown;
}};
const weatherKey='gyeongju-sky-forecast-v1';
const kstOffset=9*3600000;
const millisPerHour=3600000;
const weatherLifetime=45*60000;
const toKstHour=(time:number)=>new Date(time+kstOffset).toISOString().slice(0,13)+':00';
const wmo=new Set([0,1,2,3,45,48,51,53,55,56,57,61,63,65,66,67,71,73,75,77,80,81,82,85,86,95,96,99]);
const value=(a:unknown,i:number,min:number,max:number)=>{
  if(!Array.isArray(a)||typeof a[i]!=='number'||!Number.isFinite(a[i]))return undefined;
  return Math.max(min,Math.min(max,a[i]));
};
export function sampleForecast(f:Forecast|undefined,time:number):ForecastSample|undefined {
  const h=f?.hourly;
  if(!h||!Array.isArray(h.time))return;
  const i=h.time.indexOf(toKstHour(time));
  if(i<0)return;
  const code=value(h.weather_code,i,0,100), cover=value(h.cloud_cover,i,0,100);
  if(code==null||cover==null||!wmo.has(code))return;
  return {code,cover,visibility:value(h.visibility,i,0,100000)??10000,
    precipitation:value(h.precipitation,i,0,100)??0};
}
export function weatherFamily(sample:ForecastSample|undefined,altitude:number):SkyFamily {
  if(altitude < -8)return 'night';
  if(sample){
    if([71,73,75,77,85,86].includes(sample.code))return 'snow';
    if(sample.code>=51||sample.precipitation>=.1)return 'rain';
    if(sample.code===45||sample.code===48||sample.visibility<1300)return 'fog';
    if(altitude<9&&sample.cover<76)return 'golden';
    if(sample.cover>76||sample.code===3)return 'overcast';
    if(sample.cover>24||sample.code>=2)return 'scattered';
    return 'clear';
  }
  return altitude<9?'golden':'scattered';
}
export function chooseWeatherPreset(time:number,altitude:number,sample?:ForecastSample) {
  const family=weatherFamily(sample,altitude);
  const day=Math.floor((time+kstOffset)/(24*millisPerHour));
  const index=(day*5+3)%12;
  const variant=presets[family][index];
  return {family,variant};
}

export async function readForecast():Promise<Forecast|undefined> {
  let prior:Forecast|undefined;
  const now=Date.now();
  try {
    const raw=localStorage.getItem(weatherKey);
    if(raw){
      const cached=JSON.parse(raw) as {saved:number;value:Forecast};
      if(Number.isFinite(cached.saved)&&now-cached.saved<24*millisPerHour)prior=cached.value;
      if(prior&&cached.saved<=now&&now-cached.saved<weatherLifetime&&sampleForecast(prior,now))return prior;
    }
  } catch {}
  try {
    const r=await fetch(new URL('./api/weather',document.baseURI),{headers:{Accept:'application/json'},signal:AbortSignal.timeout(8500)});
    if(!r.ok||!r.headers.get('Content-Type')?.includes('application/json'))return prior;
    const result=await r.json() as Forecast;
    if(!sampleForecast(result,now))return prior;
    try{localStorage.setItem(weatherKey,JSON.stringify({saved:now,value:result}));}catch{}
    return result;
  } catch {return prior;}
}
