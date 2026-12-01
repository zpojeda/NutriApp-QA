import http from 'k6/http';
import {check,sleep} from 'k6';
const base=__ENV.API_URL || 'http://127.0.0.1:8000';
const perfiles={normal:{vus:10,duration:'20s'},estres:{stages:[{duration:'10s',target:20},{duration:'15s',target:100},{duration:'5s',target:0}]},pico:{stages:[{duration:'5s',target:5},{duration:'1s',target:50},{duration:'10s',target:50},{duration:'5s',target:0}]}};
export const options={...perfiles[__ENV.PERFIL||'normal'],thresholds:{http_req_failed:['rate<0.01'],http_req_duration:['p(95)<500'],checks:['rate>0.99']}};
export function setup(){const r=http.post(base+'/login',JSON.stringify({usuario:'ana',password:'NutriDemo2026!'}),{headers:{'Content-Type':'application/json'}});if(r.status!==200)throw Error('Login fallido');return r.json('token');}
export default function(token){const r=http.get(base+'/recetas',{headers:{Authorization:'Bearer '+token}});check(r,{'HTTP 200':r=>r.status===200,'respuesta lista':r=>{try{return Array.isArray(r.json());}catch{return false;}}});sleep(1);}
