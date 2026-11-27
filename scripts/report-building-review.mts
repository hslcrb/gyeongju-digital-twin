import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {buildReviewQueue,decodeBuildingReviewRow,type Unit} from './building-review-queue.ts';
const path=process.argv[2]??'data/';
const read=(name:string):unknown=>JSON.parse(gunzipSync(readFileSync(path+name)).toString('utf8'));
const source=read('gyeongju-building-coverage-audit.odbl.json.gz') as {records:unknown[]};
if(!Array.isArray(source.records))throw Error('Review records absent');
const boundaries=read('gyeongju-admin-20260701.geojson.gz') as {features:{id:string;properties:{category:string;name:string;unit:Unit['kind']};geometry:{type:string;coordinates:Unit['polygons']}}[]};
if(!Array.isArray(boundaries.features))throw Error('Administrative features absent');
const units=boundaries.features.filter(x=>x.properties.category==='administrative-subdistrict').map(x=>{
 if(x.geometry.type!=='MultiPolygon'||!['읍','면','동'].includes(x.properties.unit))throw Error('Unexpected boundary schema');
 return {id:x.id,name:x.properties.name,kind:x.properties.unit,polygons:x.geometry.coordinates};
});
console.log(JSON.stringify(buildReviewQueue(source.records.map(decodeBuildingReviewRow),units),null,2));
