'use strict';
const NAMES=['head_center','pelvis_midline','lowest_visible_sole'];
const $=id=>document.getElementById(id);
let task,index=0,selected=0,active='head_center',start=null;
let running=false,activeMs=0,startedAt=0;
function elapsed(){return activeMs+(running?performance.now()-startedAt:0);}
$('start').onclick=()=>{if(!task)return;if(running){activeMs=elapsed();running=false;}else{startedAt=performance.now();running=true;}$('workspace').inert=!running;$('start').textContent=running?'Pause labeling':'Resume labeling';};
setInterval(()=>{$('clock').textContent=Math.round(elapsed()/1000)+' active seconds';},1000);
const records=[];
function fresh(id){return {image_id:id,image_status:'clear',candidates:[],inspected:false};}
function figure(){return {candidate_id:'figure-'+crypto.randomUUID(),appearance:'',controlled_player_identity:'unknown',identity_evidence:null,landmarks:Object.fromEntries(NAMES.map(n=>[n,{status:'unknown',rect:null,reason:'',...(n==='lowest_visible_sole'?{airborne:'unknown'}:{})}]))};}
function persistImage(){records[index].image_status=$('imageStatus').value;records[index].inspected=$('inspected').checked;}
function current(){return records[index].candidates[selected];}
function message(text){$('status').textContent=text;}
function element(tag,text){const e=document.createElement(tag);if(text)e.textContent=text;return e;}
function select(label,values,value,change){const l=element('label',label);const s=element('select');for(const v of values){const o=element('option',v);o.value=v;s.append(o);}s.value=value;s.onchange=()=>change(s.value);l.append(s);return l;}
function renderFields(){const box=$('fields');box.replaceChildren();const c=current();if(!c)return;
 const appearance=element('textarea');appearance.value=c.appearance;appearance.placeholder='Visible appearance, without a guessed player/enemy role';appearance.oninput=()=>c.appearance=appearance.value;const l=element('label','Visible appearance');l.append(appearance);box.append(l);
 box.append(select('Controlled-player identity',['unknown','explicit'],c.controlled_player_identity,v=>{c.controlled_player_identity=v;renderFields();}));
 if(c.controlled_player_identity==='explicit'){const e=element('input');e.placeholder='Explicit visible marker evidence';e.value=c.identity_evidence||'';e.oninput=()=>c.identity_evidence=e.value;box.append(e);}
 box.append(select('Active landmark',NAMES,active,v=>{active=v;renderFields();draw();}));const p=c.landmarks[active];
 box.append(select('Landmark status',['visible','ambiguous','occluded','unknown'],p.status,v=>{p.status=v;if(v==='unknown'||v==='occluded')p.rect=null;renderFields();draw();}));
 const reason=element('textarea');reason.placeholder='Explain uncertainty, occlusion, or why unknown';reason.value=p.reason;reason.oninput=()=>p.reason=reason.value;box.append(reason);
 if(active==='lowest_visible_sole')box.append(select('Airborne',['yes','no','unknown'],p.airborne,v=>p.airborne=v));
 const clear=element('button','Clear this uncertainty box');clear.onclick=()=>{p.rect=null;draw();};box.append(clear);
 const remove=element('button','Remove this figure');remove.onclick=()=>{persistImage();records[index].candidates.splice(selected,1);show();};box.append(remove);
}
function draw(){const svg=$('overlay');svg.replaceChildren();const c=current();if(!c)return;for(const n of NAMES){const p=c.landmarks[n];if(!p.rect)continue;const [x,y,r,b]=p.rect;const rect=document.createElementNS('http://www.w3.org/2000/svg','rect');for(const [k,v] of Object.entries({x,y,width:r-x+1,height:b-y+1}))rect.setAttribute(k,v);rect.setAttribute('stroke',n===active?'#facc15':'#60a5fa');svg.append(rect);}}
function show(){const image=task.images[index];$('picture').src=image.path;$('imageid').textContent='Image '+image.id;$('progress').textContent=(index+1)+' / '+task.images.length+' · '+task.purpose;$('imageStatus').value=records[index].image_status;$('inspected').checked=records[index].inspected;
 const s=$('candidate');s.replaceChildren();records[index].candidates.forEach((c,i)=>{const o=element('option',c.candidate_id);o.value=i;s.append(o);});selected=Math.min(selected,Math.max(0,records[index].candidates.length-1));s.value=selected;resize();renderFields();draw();message('');}
function resize(){const z=Number($('zoom').value);$('picture').width=320*z;$('picture').height=224*z;}
function nativePoint(event){const r=$('picture').getBoundingClientRect();return [Math.max(0,Math.min(319,Math.floor((event.clientX-r.left)*320/r.width))),Math.max(0,Math.min(223,Math.floor((event.clientY-r.top)*224/r.height)))];}
$('stage').onpointerdown=e=>{if(!current())return message('Add or select a figure first.');e.preventDefault();start=nativePoint(e);$('stage').setPointerCapture(e.pointerId);};
$('stage').onpointerup=e=>{if(!start||!current())return;const end=nativePoint(e);const p=current().landmarks[active];p.rect=[Math.min(start[0],end[0]),Math.min(start[1],end[1]),Math.max(start[0],end[0]),Math.max(start[1],end[1])];p.status='ambiguous';start=null;renderFields();draw();};
$('stage').onpointercancel=()=>{start=null;};
function valid(r){if(!r.inspected)throw Error('Confirm inspection first.');for(const c of r.candidates){if(!c.appearance.trim())throw Error('Describe each visible figure.');if(c.controlled_player_identity==='explicit'&&!c.identity_evidence?.trim())throw Error('State the explicit visible identity cue.');for(const n of NAMES){const p=c.landmarks[n];if((p.status==='unknown'||p.status==='occluded'||p.status==='ambiguous')&&!p.reason.trim())throw Error('Explain each unknown, occluded, or ambiguous landmark.');if(p.status==='visible'&&!p.rect)throw Error('Visible landmarks require an uncertainty box.');}}}
function save(){records[index].image_status=$('imageStatus').value;records[index].inspected=$('inspected').checked;valid(records[index]);}
$('candidate').onchange=()=>{selected=Number($('candidate').value);renderFields();draw();};
$('add').onclick=()=>{persistImage();if(records[index].candidates.length>=8)return message('Eight-figure limit. Use candidate_overflow if needed.');records[index].candidates.push(figure());selected=records[index].candidates.length-1;show();};
$('zoom').onchange=resize;
$('imageStatus').onchange=()=>records[index].image_status=$('imageStatus').value;
$('inspected').onchange=()=>records[index].inspected=$('inspected').checked;
$('previous').onclick=()=>{records[index].image_status=$('imageStatus').value;records[index].inspected=$('inspected').checked;if(index>0){index--;selected=0;show();}};
$('next').onclick=()=>{try{save();if(index<records.length-1){index++;selected=0;show();}else message('All images reviewed. Export the private JSON.');}catch(e){message(e.message);}};
$('export').onclick=()=>{try{save();records.forEach(valid);if(task.purpose!=='automated_ui_test'&&!$('humanConfirm').checked)throw Error('Confirm whether you are the human completing this pilot.');const result={protocol:'visible_landmarks_v1',annotator_kind:task.purpose==='automated_ui_test'?'automated_ui_test':'human_self_reported',human_self_reported:$('humanConfirm').checked,pilot:true,task_id:task.task_id,protocol_sha256:task.protocol_sha256,interface_sha256:task.interface_sha256,active_labeling_seconds:Math.round(elapsed()/1000),interaction_notes:$('notes').value,images:records.map(({inspected,...r})=>r)};const text=JSON.stringify(result,null,2);const url=URL.createObjectURL(new Blob([text],{type:'application/json'}));const a=element('a');a.href=url;a.download='private-landmark-'+task.task_id+'.json';a.click();URL.revokeObjectURL(url);window.lastExportForVerification=task.purpose==='automated_ui_test'?result:undefined;activeMs=elapsed();running=false;$('workspace').inert=true;$('start').textContent='Resume labeling';message('Local JSON exported; no labels were uploaded.');}catch(e){message(e.message);}};
fetch('manifest.json').then(r=>r.json()).then(value=>{task=value;for(const i of task.images)records.push(fresh(i.id));if(task.purpose==='automated_ui_test')$('humanLabel').hidden=true;const image=element('img');image.id='picture';image.draggable=false;image.alt='Image to inspect';image.src=task.images[0].path;$('loading').remove();$('stage').prepend(image);show();}).catch(()=>message('Task could not be loaded.'));
