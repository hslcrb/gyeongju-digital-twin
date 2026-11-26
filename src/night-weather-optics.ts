import type {ForecastSample} from './street-weather';

const clamp=(v:number)=>Math.max(0,Math.min(1,v));
const nightWeight=(altitude:number)=>{
  const t=clamp((-altitude-4)/4);
  return t*t*(3-2*t);
};
const snowyCodes=new Set([71,73,75,77,85,86]);

/** Independent optical layer: the nightly sky still uses its astronomical preset. */
export function nightWeatherOptics(sample:ForecastSample|undefined,altitude:number) {
  const weight=nightWeight(altitude);
  if(!sample||weight===0)return {veil:0,depth:0,starTransmission:1,scatter:0};
  const fogCode=sample.code===45||sample.code===48;
  const snow=snowyCodes.has(sample.code);
  const wet=sample.code>=51||sample.precipitation>=.1;
  const lowVisibility=clamp((1800-sample.visibility)/1800);
  const fog=fogCode?Math.max(.57,lowVisibility):lowVisibility;
  const precipitation=wet?Math.max(.15,clamp(Math.log1p(sample.precipitation)/Math.log1p(7))):0;
  const cloud=clamp((sample.cover-40)/60);
  const veil=clamp(fog*.93+precipitation*.63+cloud*.45)*weight;
  const depth=clamp(fog*.94+precipitation*.45)*weight;
  const ext=clamp(fog*1.05+precipitation*.76+cloud*.60)*weight;
  const scatter=clamp(fog*.78+precipitation*(snow?1.35:.28))*weight;
  return {veil,depth,starTransmission:1-ext,scatter};
}
