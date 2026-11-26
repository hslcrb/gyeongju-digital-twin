import {
  AdditiveBlending, BackSide, BufferGeometry, Float32BufferAttribute, Group, Mesh, Points, ShaderMaterial,
  SphereGeometry, TextureLoader, Vector3, type PerspectiveCamera, type Texture,
} from 'three';
import catalogue from './street-stars.json';

import {horizontalDirection,localSiderealDegrees,naturalFrame} from './street-astronomy';
import type {chooseWeatherPreset,ForecastSample} from './street-weather';
import type {nightWeatherOptics} from './night-weather-optics';

const horizonVertex=`
varying vec3 vDirection;
void main(){
  vDirection=position;
  gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);
  gl_Position.z=gl_Position.w*0.999999;
}`;
export function createStreetSky(camera:PerspectiveCamera,redraw:()=>void) {
  const domeGroup=new Group();
  const domeUniforms={
    night:{value:0}, hasDay:{value:0}, hasNight:{value:0},
    warmth:{value:0}, afterglow:{value:0}, cloudOffset:{value:.29}, clouds:{value:.75}, solar:{value:new Vector3()},
    storm:{value:0}, midnightVeil:{value:0}, midnightScatter:{value:0},
    dayPhoto:{value:null as Texture|null}, nightPhoto:{value:null as Texture|null},
  };
  const loader=new TextureLoader();
  const photos:Record<string,string>={
    clear:'kloofendal_43d_clear_puresky',scattered:'hwangridan-day',
    overcast:'kloofendal_overcast_puresky',night:'hwangridan-night',
  };
  const memo=new Map<string,Promise<Texture>>();
  let selectedPhoto='';
  function requestPhoto(name:string){
    if(selectedPhoto===name)return;
    selectedPhoto=name;
    if(!memo.has(name))memo.set(name,loader.loadAsync(new URL('./sky/'+photos[name]+'.jpg',document.baseURI).href));
    void memo.get(name)!.then(image=>{
      if(selectedPhoto!==name)return;
      if(name==='night'){
        domeUniforms.nightPhoto.value=image;
        domeUniforms.hasNight.value=1;
      } else {
        domeUniforms.dayPhoto.value=image;
        domeUniforms.hasDay.value=1;
      }
      redraw();
    }).catch(()=>{});
  }
  requestPhoto('scattered');
  const dome=new Mesh(new SphereGeometry(9,32,18), new ShaderMaterial({
    uniforms:domeUniforms, side:BackSide, depthTest:false, depthWrite:false, toneMapped:false,
    vertexShader:horizonVertex,
    fragmentShader:`
      varying vec3 vDirection; uniform float night,hasDay,hasNight,warmth,afterglow,cloudOffset,clouds,storm,midnightVeil,midnightScatter;
      uniform vec3 solar;
      uniform sampler2D dayPhoto,nightPhoto;
      vec2 sphereUV(vec3 d,float twist) {
        return vec2(fract(atan(d.z,d.x)/6.2831853+.5+twist),.5+asin(clamp(d.y,-1.,1.))/3.14159265);
      }
      void main() {
        vec3 d=normalize(vDirection);
        float raised=max(0.0,d.y);
        float ground=smoothstep(-.35,-.007,d.y);
        vec3 clear=mix(vec3(.76,.83,.88),vec3(.32,.58,.82),smoothstep(0.,.83,raised));
        vec3 dark=mix(vec3(.21,.235,.305),vec3(.035,.065,.125),smoothstep(0.,.54,raised));
        float haze=pow(max(0.,1.-raised*4.4),3.);
        dark+=vec3(.07,.036,.008)*haze*(.62+.38*max(0.,-d.z));
        if(hasDay>.5){
          vec3 sky=texture2D(dayPhoto,sphereUV(d,cloudOffset)).rgb;
          clear=mix(clear,sky,smoothstep(-.018,.07,d.y)*clouds);
          clear=mix(clear,vec3(.37,.56,.73)+.58*(sky-vec3(.40,.48,.54)),warmth*.37);
        }
        if(hasNight>.5){
          // Blend just the blurred zenith. Do not import the golf course skyline,
          // lamps, or its star positions into the geographic render.
          vec3 photo=texture2D(nightPhoto,sphereUV(d,.07)).rgb;
          dark=mix(dark,photo*vec3(.30,.38,.57),smoothstep(.19,.41,d.y)*.38);
        }
        float azimuthProbe=dot(normalize(vec3(d.x,.085,d.z)),normalize(vec3(solar.x,.085,solar.z)));
        float pop=pow(max(0.,azimuthProbe),3.5)*exp(-raised*5.);
        float hazeBand=exp(-raised*8.);
        clear+=warmth*(vec3(.24,.042,-.048)*hazeBand+vec3(.29,.078,-.088)*pop);
        dark+=afterglow*(vec3(.24,.084,.111)*hazeBand+vec3(.28,.087,.026)*pop);
        dark+=warmth*(vec3(.27,.115,.030)*exp(-raised*3.4)+vec3(.26,.07,-.033)*pop);
        clear=mix(clear,vec3(.63,.67,.69),haze*(.43+.4*hazeBand)*(1.-storm*.69));
        clear=mix(clear,vec3(.36,.42,.51),storm*.58);
        // The foreground illuminance stays the same; scattering lowers contrast in the sky.
        dark=mix(dark,vec3(.108,.128,.165),midnightVeil*(.52+.38*hazeBand));
        dark+=vec3(.047,.031,.022)*midnightScatter*hazeBand;
        vec3 c=mix(clear,dark,night);
        gl_FragColor=vec4(mix(mix(vec3(.55,.58,.54),vec3(.05,.054,.067),night),c,ground),1.);
      }`,
  }));
  dome.frustumCulled=false;
  dome.renderOrder=-1000;
  domeGroup.add(dome);
  const geometry=new BufferGeometry();
  const positions=new Float32BufferAttribute(new Float32Array(catalogue.length*3),3);
  const intensities=new Float32BufferAttribute(new Float32Array(catalogue.length),1);
  geometry.setAttribute('position',positions);
  geometry.setAttribute('brightness',intensities);
  geometry.setDrawRange(0, 0);
  let lastStars=NaN;
  function placeStars(time:number) {
    const timeSlice=Math.floor(time/60000);
    if(timeSlice===lastStars)return;
    lastStars=timeSlice;
    const sidereal=localSiderealDegrees(time);
    let count=0;
    for(const [,ra,dec,mag] of catalogue){
      const [x,y,z]=horizontalDirection(ra,dec,sidereal);
      if(y<.055)continue;
      positions.setXYZ(count,x*8,y*8,z*8);
      intensities.setX(count,(1-Math.min(1,(mag+1.46)/7.2))*.84+.12);
      count++;
    }
    positions.needsUpdate=true;intensities.needsUpdate=true;
    geometry.setDrawRange(0,count);
  }
  const pixelRatio={value:1}, opacity={value:0};
  const fixedStars=new Points(geometry,new ShaderMaterial({
    uniforms:{pixelRatio,opacity},depthWrite:false,depthTest:true,toneMapped:false,transparent:true,blending:AdditiveBlending,
    vertexShader:`
      attribute float brightness; varying float light; uniform float pixelRatio;
      void main(){
        light=brightness*smoothstep(.035,.27,position.y/8.);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
        gl_Position.z=gl_Position.w*.9999999;
        gl_PointSize=(1.65+2.85*brightness)*pixelRatio;
      }`,
    fragmentShader:`
      varying float light; uniform float opacity;
      void main(){
        float r=length(gl_PointCoord-.5)*2.;
        if(r>.91||light<.025)discard;
        float glow=exp(-7.*r*r)*light;
        gl_FragColor=vec4(vec3(.84,.90,1.),glow*opacity);
      }`,
  }));
  // Add starlight to the sky, at far depth so opaque roofs and terrain still occlude it.
  fixedStars.renderOrder=-1;
  fixedStars.frustumCulled=false;
  fixedStars.visible=false;
  domeGroup.add(fixedStars);
  return {
    group:domeGroup,
    setTime(time:number,frame:ReturnType<typeof naturalFrame>,preset:ReturnType<typeof chooseWeatherPreset>,forecast:ForecastSample|undefined,optics:ReturnType<typeof nightWeatherOptics>) {
      const v=preset.variant,f=preset.family;
      domeUniforms.night.value=1-frame.day;
      domeUniforms.warmth.value=frame.warmth*(f==='golden'?v.warm: .17);
      domeUniforms.afterglow.value=frame.afterglow*(f==='overcast'||f==='rain'?.48:.95);
      domeUniforms.solar.value.set(...frame.direction);
      domeUniforms.cloudOffset.value=(frame.cloudOffset*.37+v.bearing)%1;
      const cover=forecast?forecast.cover/100:v.cloud;
      domeUniforms.clouds.value=.38+cover*.28+v.cloud*.32;
      domeUniforms.midnightVeil.value=optics.veil;
      domeUniforms.midnightScatter.value=optics.scatter;
      domeUniforms.storm.value=f==='rain'?.70:f==='snow'?.37:0;
      opacity.value=frame.stars*Math.pow(1-cover,1.5)*optics.starTransmission;
      fixedStars.visible=opacity.value>.015;
      if(fixedStars.visible)placeStars(time);
      requestPhoto(v.photo);
    },
    update(ratio:number) {domeGroup.position.copy(camera.position);pixelRatio.value=ratio;},
  };
}

