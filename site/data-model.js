export const normalize=s=>String(s??'').normalize('NFKD').replace(/\p{M}/gu,'').toLocaleLowerCase();
export function indexData(data){
 const people=new Map(data.people.map(p=>[p.id,p])), records=new Map(data.records.map(r=>[r.id,{...r,fields:[]}])), events=new Map(data.events.map(e=>[e.id,e]));
 const roleRows=new Map(), individualRows=new Map();
 const houses=new Map((data.houses||[]).map(h=>[h.id,h])), houseRows=new Map(), eventHouses=new Map();
 for(const o of data.house_observations||[]){if(!houseRows.has(o.designation_id))houseRows.set(o.designation_id,[]);houseRows.get(o.designation_id).push(o);if(!eventHouses.has(o.event_id))eventHouses.set(o.event_id,[]);eventHouses.get(o.event_id).push(o)}
 for(const f of data.fields||[]){const r=records.get(f.record_id);if(r)(r.fields??=[]).push(f)}
 for(const o of data.observations){if(!roleRows.has(o.event_id))roleRows.set(o.event_id,[]);roleRows.get(o.event_id).push(o);if(!individualRows.has(o.person_id))individualRows.set(o.person_id,[]);individualRows.get(o.person_id).push(o)}
 const sortName=p=>{const n=p.names.find(n=>n.kind==='latin_alias')?.name||p.latin_name;const parts=String(n||'').trim().split(/\s+/);return parts.length>1&&!n.includes('[')?parts.at(-1)+', '+parts.slice(0,-1).join(' '):n||''};
 const sorted=[...data.people].sort((a,b)=>sortName(a).localeCompare(sortName(b),'en',{sensitivity:'base'}));
 // Expand only explicitly curated surname spellings, never make a relationship phrase an own-name assertion.
 const surnameAliases=new Map(Object.entries(data.surname_aliases||{}).map(([k,v])=>[normalize(k),normalize(v)]));
 const termMatches=(text,t)=>text.includes(t)||(surnameAliases.has(t)&&text.includes(surnameAliases.get(t)));
 const redirectByPerson=new Map();for(const [alias,canonical] of Object.entries(data.redirects||{})){if(!redirectByPerson.has(canonical))redirectByPerson.set(canonical,[]);redirectByPerson.get(canonical).push(alias)}
 const searchText=new Map(sorted.map(p=>[p.id,normalize([p.id,p.display_name,p.latin_name,...(redirectByPerson.get(p.id)||[]),...p.names.map(n=>n.name)].join(' '))]));
 function aliveIn(p,year){const y=Number(year);if(!Number.isInteger(y)||y<1400||y>1900)return false;
  const dated=(individualRows.get(p.id)||[]).map(o=>({o,e:events.get(o.event_id)})).filter(({o,e})=>e&&e.date_normalized&&(['child','deceased','groom','bride','prospective_groom','prospective_bride','godfather','godmother','witness','charter_issuer','grantee','petitioner','court_party','plaintiff','debtor','creditor'].includes(o.role)));
  const years=dated.map(({e})=>Number(e.date_normalized.slice(0,4))).filter(Number.isFinite);
  // A dated observed life event or an interval bracketed by two such events.
  // Never infer an unbounded lifespan from a missing birth or death.
  return years.length>0&&Math.min(...years)<=y&&Math.max(...years)>=y;
 }
 const houseMatchesRole=(h,role)=>!h.role||h.role==='unspecified'||h.role.split('_and_').includes(role);
 const housesForRole=(id,role)=>(eventHouses.get(id)||[]).filter(h=>houseMatchesRole(h,role));
 const matchPeople=(query='',filters={})=>{const terms=normalize(query).trim().split(/\s+/).filter(Boolean);const n=String(filters.house||'').trim();return sorted.filter(p=>terms.every(t=>termMatches(searchText.get(p.id),t))&&(!n||(individualRows.get(p.id)||[]).some(o=>housesForRole(o.event_id,o.role).some(h=>h.number_literal===n)))&&(!filters.year||aliveIn(p,filters.year)))};
 const searchMatches=(query='',filters={})=>{
  const terms=normalize(query).replace(/[,]/g,' ').trim().split(/\s+/).filter(Boolean),requestedSurname=normalize(filters.surname||''),exactSurname=surnameAliases.get(requestedSurname)||requestedSurname;
  const result=matchPeople(query.replace(/,/g,' '),filters),direct=[],mentions=[];
  for(const p of result){
   const aliases=p.names.filter(n=>['canonical_ukrainian','latin_alias','other_alias'].includes(n.kind)).map(n=>normalize(n.name));
   if(exactSurname){if(aliases.some(n=>n.trim().split(/\s+/).at(-1)===exactSurname))direct.push(p);continue}
   const idMatch=terms.length===1&&(p.id===terms[0]||data.redirects?.[terms[0]]===p.id);
   const ownAlias=aliases.some(n=>terms.every(t=>termMatches(n,t)));
   const rawDirect=p.names.filter(n=>n.kind==='as_written').some(n=>{const raw=normalize(n.name),first=raw.trim().split(/\s+/)[0];return terms.some(t=>first.startsWith(t))&&terms.every(t=>raw.includes(t))});
   (!terms.length||idMatch||ownAlias||rawDirect?direct:mentions).push(p);
  }return {direct,mentions}
 };
 const find=(query='',limit=50,filters={})=>{const m=searchMatches(query,filters);return [...m.direct,...m.mentions].slice(0,Math.max(1,Math.min(Number(limit)||50,200)))};
 const houseIndex=()=>[...houses.values()].map(h=>({...h,record_count:new Set((houseRows.get(h.id)||[]).map(o=>o.record_id)).size})).filter(h=>h.record_count>0).sort((a,b)=>a.number_literal.localeCompare(b.number_literal,undefined,{numeric:true})||a.locality_scope.localeCompare(b.locality_scope)||a.id.localeCompare(b.id));
 const houseNumberGroups=()=>{const groups=new Map();for(const h of houseIndex()){if(!groups.has(h.number_literal))groups.set(h.number_literal,{number_literal:h.number_literal,houses:[],records:new Set()});const g=groups.get(h.number_literal);g.houses.push(h);for(const o of houseRows.get(h.id)||[])g.records.add(o.record_id)}return [...groups.values()].map(({records,...g})=>({...g,record_count:records.size}))};
 const findHouses=(query='',limit=50)=>{const q=normalize(query).trim();return houseIndex().filter(h=>!q||normalize(h.number_literal)===q||normalize(h.id)===q||(!/^#?\d/.test(q)&&normalize(h.locality_scope).includes(q))).slice(0,Math.max(1,Math.min(Number(limit)||50,200)))};

 // Source-specific, independently cited interpretations, kept separate from
 // observed numbers and searchable residence claims.
 const houseClaims=new Map();
 for(const f of data.fields||[]){if(!f.field_key.startsWith('inferred_house_claim_'))continue;let claim;try{claim=JSON.parse(f.value_normalized)}catch{continue}const record=records.get(f.record_id),event=events.get(claim.event_id),participant=(roleRows.get(claim.event_id)||[]).find(o=>o.id===claim.observation_id),evidence=claim.evidence_record_ids.map(id=>records.get(id));if(!houses.has(claim.designation_id)||!record||!event||!participant||evidence.some(r=>!r))continue;if(!houseClaims.has(claim.designation_id))houseClaims.set(claim.designation_id,[]);houseClaims.get(claim.designation_id).push({...claim,inferred:true,record,event,record_id:f.record_id,event_id:event.id,participants:[participant],associated_participants:[participant],evidence,explanation:f.notes})}
 const houseTimeline=id=>{const h=houses.get(id);if(!h)return null;const timeline=(houseRows.get(id)||[]).map(o=>({...o,event:events.get(o.event_id),participants:roleRows.get(o.event_id)||[],associated_participants:(roleRows.get(o.event_id)||[]).filter(p=>houseMatchesRole(o,p.role)),record:records.get(o.record_id)})).concat(houseClaims.get(id)||[]).sort((a,b)=>(a.event.sort_date||a.event.date_normalized||'').localeCompare(b.event.sort_date||b.event.date_normalized||''));return {...h,timeline}};
 const profile=id=>{id=data.redirects?.[id]||id;const p=people.get(id);if(!p)return null;const seen=new Set(), timeline=[];for(const o of individualRows.get(id)||[]){if(seen.has(o.event_id))continue;seen.add(o.event_id);const event=events.get(o.event_id);timeline.push({...event,role:o.role,house_associations:housesForRole(o.event_id,o.role),participants:roleRows.get(o.event_id),record:records.get(event.source_record_id)})}timeline.sort((a,b)=>(a.sort_date||a.date_normalized||'').localeCompare(b.sort_date||b.date_normalized||''));return {...p,timeline,identity_decisions:(data.identity_decisions||[]).filter(d=>(d.resolved_person_id||d.candidate_person_id)===id),relationships:data.relationships.filter(r=>r.subject_person_id===id||r.object_person_id===id)}};
 const neighborhood=(id,depth=1)=>{id=data.redirects?.[id]||id;if(!people.has(id))return null;let known=new Set([id]),front=[id];const d=Math.max(1,Math.min(Number(depth)||1,3));for(let i=0;i<d;i++){const next=[];for(const r of data.relationships){if(r.status==='rejected')continue;let t=front.includes(r.subject_person_id)?r.object_person_id:front.includes(r.object_person_id)?r.subject_person_id:null;if(t&&!known.has(t)){known.add(t);next.push(t)}}front=next}return {people:[...known].map(x=>people.get(x)),relationships:data.relationships.filter(r=>known.has(r.subject_person_id)&&known.has(r.object_person_id))}};
 // Group presentation only: never collapse UUIDs or assert same-person identity
 // based on a matching name. A single unanchored mention remains independently addressable.
 const anchor=p=>p.status==='reconciled'||(individualRows.get(p.id)||[]).some(o=>['child','deceased','groom','bride','prospective_groom','prospective_bride'].includes(o.role));
 const groupMatches=matches=>{const parent=new Map(matches.map(p=>[p.id,p.id])),seen=new Map();
  const root=id=>{let r=id;while(parent.get(r)!==r)r=parent.get(r);while(parent.get(id)!==id){const n=parent.get(id);parent.set(id,r);id=n}return r};
  for(const p of matches){for(const n of p.names.filter(n=>['canonical_ukrainian','latin_alias'].includes(n.kind))){if(n.name.trim().split(/\s+/).length<2||n.name.includes('['))continue;const k=normalize(n.name),q=seen.get(k);if(q)parent.set(root(p.id),root(q));else seen.set(k,p.id)}}
  const groups=new Map();for(const p of matches){const key=root(p.id);let g=groups.get(key);if(!g){g={key,name:p,anchored:[],unresolved:[]};groups.set(key,g)}(anchor(p)?g.anchored:g.unresolved).push(p)}
  for(const g of groups.values())if(g.anchored.length)g.name=g.anchored[0];
  return [...groups.values()]};
 const villageKinds=new Set(['population_census','economic_census','estate_subdivision_report','parish_directory','school_directory','estate_directory','charter_grant','charter_law','charter_confirmation','village_fire','reported_estate_sale','land_commission','landholding_voter_roll','historical_newspaper_report','land_registry_notice','school_funding_report','livestock_disease_report','agricultural_association_directory','fiscal_auction_notice','medical_district_notice']);
 const villageHistory=({year_from,year_to,type,limit=24,offset=0}={})=>{const matches=data.events.filter(e=>villageKinds.has(e.event_type)&&(!type||e.event_type===type)&&(!year_from||Number((e.date_normalized||'').slice(0,4))>=year_from)&&(!year_to||Number((e.date_normalized||'').slice(0,4))<=year_to)).sort((a,b)=>(a.sort_date||a.date_normalized||'').localeCompare(b.sort_date||b.date_normalized||'')||a.id.localeCompare(b.id));const start=Math.max(0,Math.floor(Number(offset)||0)),count=Math.max(1,Math.min(Math.floor(Number(limit)||24),200));return {total:matches.length,offset:start,limit:count,entries:matches.slice(start,start+count).map(e=>({...e,record:records.get(e.source_record_id),participants:roleRows.get(e.id)||[]}))}};
 return {people,records,events,find,matchPeople,searchMatches,sortName,profile,neighborhood,roleRows,houses,houseIndex,houseNumberGroups,findHouses,houseTimeline,eventHouses,groupMatches,villageHistory};
}
const months=['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC'];
function dateGed(s){const [y,m,d]=s.split('-');return d?Number(d)+' '+months[Number(m)-1]+' '+y:m?months[Number(m)-1]+' '+y:y}
function clean(s){return String(s??'').replace(/[\r\n]+/g,' ').replace(/@/g,'@@')}
export function gedcom(data,selected=null){
 const ix=indexData(data), ids=selected?new Set(ix.neighborhood(selected,1)?.people.map(p=>p.id)||[]):new Set(data.people.map(p=>p.id));
 // Exclude hypothesis-only family links. Group one child with a pair of unambiguous observed parents.
 const families=new Map(), parentGroups=new Map();
 const accept=r=>['confirmed','observed'].includes(r.status)&&ids.has(r.subject_person_id)&&ids.has(r.object_person_id);
 for(const r of data.relationships.filter(accept)){if(['father_of','mother_of'].includes(r.predicate)){let g=parentGroups.get(r.object_person_id)||{father:new Set(),mother:new Set()};g[r.predicate==='father_of'?'father':'mother'].add(r.subject_person_id);parentGroups.set(r.object_person_id,g)}}
 function family(a,b){const key=[a||'',b||''].sort().join(':');if(!families.has(key))families.set(key,{a,b,children:new Set(),date:null,source:null});return families.get(key)}
 for(const [child,g] of parentGroups){if(g.father.size>1||g.mother.size>1)continue;const f=[...g.father][0],m=[...g.mother][0];if(f||m)family(f,m).children.add(child)}
 for(const r of data.relationships.filter(accept)){if(r.predicate==='spouse_of'){const f=family(r.subject_person_id,r.object_person_id);const e=data.events.find(e=>e.source_record_id===r.record_id&&e.event_type==='marriage');if(e){f.date=e.date_normalized;f.source=r.record_id}}}
 const plist=[...ids].map(id=>ix.people.get(id)).filter(Boolean), ptr=new Map(plist.map((p,i)=>[p.id,'I'+(i+1)]));
 const rptr=new Map(data.records.map((r,i)=>[r.id,'S'+(i+1)]));
 const fentries=[...families.values()].map((f,i)=>({...f,id:'F'+(i+1)}));
 const lines=['0 HEAD','1 SOUR VOLOSHCHA','1 GEDC','2 VERS 7.0'];
 for(const p of plist){lines.push('0 @'+ptr.get(p.id)+'@ INDI','1 UID '+p.id,'1 NAME '+clean(p.display_name));if(p.latin_name&&p.latin_name!==p.display_name)lines.push('1 NAME '+clean(p.latin_name));
 const prof=ix.profile(p.id);for(const e of prof.timeline){let tag=e.role==='child'?(e.event_type==='birth'?'BIRT':e.event_type==='baptism'?'BAPM':null):e.role==='deceased'?(e.event_type==='burial'?'BURI':e.event_type==='death'?'DEAT':null):null;const historical=['charter_grant','charter_law','charter_confirmation','court_appearance','parish_correspondence','parish_commentary','village_fire','school_administration','banns_attestation','document_issuance','historical_artwork_attribution','historical_newspaper_report','parish_directory','school_directory','estate_directory'].includes(e.event_type);const supplemental=(['supplemental_baptism_confirmation','supplemental_baptismal_ceremony','legitimation'].includes(e.event_type)&&e.role==='child')||(e.event_type==='paternity_acknowledgment'&&['child','father'].includes(e.role));if(!tag&&!historical&&!supplemental)continue;if(historical||supplemental)tag='EVEN';lines.push('1 '+tag,...((historical||supplemental)?['2 TYPE '+clean(e.event_type+' ('+e.role+')')]:[]),...(e.date_normalized?['2 DATE '+(historical&&e.calendar?.startsWith('Julian')?'JULIAN ':'')+dateGed(e.date_normalized)]:[]),...(e.locality_normalized||e.locality_original?['2 PLAC '+clean(e.locality_normalized||e.locality_original)]:[]),'2 SOUR @'+rptr.get(e.source_record_id)+'@');if(e.house_number_original)lines.push('3 PAGE '+clean(e.row_locator+'; house '+e.house_number_original));if(e.event_type==='baptism'&&e.record.fields?.some(f=>f.field_key==='baptism_date_parallel'))lines.push('3 NOTE Baptism date supplied by the cited parallel register; original museum register gives birth date only.');for(const rid of e.record.comparison_record_ids||[]){const cr=ix.records.get(rid);if(!cr||!rptr.has(rid))continue;if(cr.record_type==='death_copy_comparison'&&e.event_type!=='death'||['birth_copy','birth_parallel'].includes(cr.record_type)&&!['birth','baptism'].includes(e.event_type))continue;lines.push('2 SOUR @'+rptr.get(rid)+'@','3 PAGE '+clean(cr.page_locator+'; '+cr.row_locator),'3 NOTE '+(cr.record_type==='historical_annotation_conflict'?'Conflicting historical annotation; not a second death or corroborating date.':cr.record_type==='earlier_transcription'?'Earlier partial transcription of the same original entry; not new evidence.':cr.record_type==='death_copy_comparison'?'Certified death register, compared with original birth-register death annotation; literal dates and house claims retained.':cr.record_type.endsWith('_parallel')?'Parallel register entry for the same event; independence unknown.':'Certified copy of the same event; not independent evidence.'))}}
 for(const f of fentries){if(f.a===p.id||f.b===p.id)lines.push('1 FAMS @'+f.id+'@');if(f.children.has(p.id))lines.push('1 FAMC @'+f.id+'@')}
 }
 for(const f of fentries){lines.push('0 @'+f.id+'@ FAM');if(f.a&&ptr.has(f.a))lines.push('1 HUSB @'+ptr.get(f.a)+'@');if(f.b&&ptr.has(f.b))lines.push('1 WIFE @'+ptr.get(f.b)+'@');for(const child of f.children)lines.push('1 CHIL @'+ptr.get(child)+'@');if(f.date){lines.push('1 MARR','2 DATE '+dateGed(f.date),'2 SOUR @'+rptr.get(f.source)+'@');const rid=ix.records.get(f.source)?.fields.find(k=>k.field_key==='marriage_date_banns_record')?.value_normalized;if(rid&&rptr.has(rid)){const cr=ix.records.get(rid);lines.push('2 SOUR @'+rptr.get(rid)+'@','3 PAGE '+clean(cr.page_locator+'; '+cr.row_locator),'3 NOTE Wedding date supplied by the explicitly recorded outcome in the banns register.')}}}
 for(const r of data.records){lines.push('0 @'+rptr.get(r.id)+'@ SOUR','1 TITL '+clean(r.archive_ref+'; '+r.source_title+'; '+r.page_locator+'; '+r.row_locator),'1 NOTE '+clean(r.citation))}
 return lines.concat('0 TRLR','').join('\n');
}
