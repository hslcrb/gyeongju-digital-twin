// The coordinates and provider are fixed. This endpoint is not a general proxy.
const upstream='https://api.open-meteo.com/v1/forecast?'
  +new URLSearchParams({
    latitude:'35.837',longitude:'129.210',timezone:'Asia/Seoul',forecast_days:'4',
    hourly:'weather_code,cloud_cover,visibility,precipitation',
  });
type EdgeRequestInit = RequestInit & {cf:{cacheEverything:boolean;cacheTtlByStatus:Record<string,number>}};
export async function onRequestGet() {
  try {
    const init:EdgeRequestInit={
      cf:{cacheEverything:true,cacheTtlByStatus:{'200-299':2700,'400-499':30,'500-599':0}},
      headers:{Accept:'application/json'},
      signal:AbortSignal.timeout(6500),
    };
    const r=await fetch(upstream,init);
    if(!r.ok)throw Error('forecast unavailable');
    const data=await r.json() as Record<string,unknown>;
    if(data.timezone!=='Asia/Seoul'||typeof data.hourly!=='object'||!data.hourly)throw Error('unexpected response');
    return Response.json({timezone:data.timezone,hourly:data.hourly},{
      headers:{'Cache-Control':'private, max-age=900'},
    });
  } catch {
    return Response.json({error:'forecast unavailable'},{status:503,headers:{'Cache-Control':'no-store'}});
  }
}
