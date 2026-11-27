import {nightWeatherOptics} from '../src/night-weather-optics.ts';

const cover=4;
const opticalExamples={
  clear:{code:0,visibility:45000,precipitation:0},
  fog:{code:48,visibility:150,precipitation:0},
  rain:{code:65,visibility:10000,precipitation:7},
  snow:{code:75,visibility:5000,precipitation:1},
};
console.log(JSON.stringify(Object.fromEntries(Object.entries(opticalExamples).map(([label,condition])=>
  [label,nightWeatherOptics({...condition,cover},-20)])),null,2));
