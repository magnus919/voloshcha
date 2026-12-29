import assert from 'node:assert/strict';
import fs from 'node:fs';
import {indexData,gedcom} from '../site/data-model.js';
import {detectLanguage,translations} from '../site/i18n.js';
const d=JSON.parse(fs.readFileSync(new URL('../dist/data.json',import.meta.url),'utf8'));
const ix=indexData(d);
assert(d.coverage.people >= 26);
assert(ix.find('Нечипор').length>=4);
assert(ix.find('Necypor').length>=4);
const f=ix.find('Theodorus Necypor').find(p=>ix.profile(p.id).timeline.some(e=>e.date_normalized==='1824-06-18'));
assert(f);assert(ix.profile(f.id).timeline.some(e=>e.event_type==='marriage'));assert(ix.profile(f.id).relationships.some(r=>r.predicate==='mother_of'&&r.status==='hypothesis'));
assert(ix.neighborhood(f.id,2).people.length>=7);
assert(gedcom(d,f.id).includes('1 UID '+f.id));assert(gedcom(d).includes('0 TRLR'));
const deaths=d.events.filter(e=>e.event_type==='death'&&e.date_normalized>='1785-01-01'&&e.date_normalized<='1789-12-31');
assert.equal(deaths.length,74);
assert.equal(d.events.filter(e=>e.event_type==='death'&&e.date_normalized.slice(0,4)>='1790'&&e.date_normalized.slice(0,4)<='1799').length,208);
assert(deaths.some(e=>e.locality_original==='de Maynicz'));
assert(deaths.some(e=>ix.records.get(e.source_record_id).fields.some(f=>f.field_key==='comparison_source')));
assert(!gedcom(d).includes('2 PLAC null'));
assert(d.houses.length>0&&d.house_observations.length>0);
const houses=ix.findHouses('65');assert(houses.length>0);assert(ix.houseTimeline(houses[0].id).timeline.length>0);
assert(ix.matchPeople('',{house:'65'}).length>0);
assert(ix.matchPeople('',{year:1824}).some(p=>p.id===f.id));
assert(!ix.matchPeople('',{year:1800}).some(p=>p.id===f.id));
for (const h of d.houses) assert(fs.existsSync(new URL('../dist/houses/'+h.id+'/index.md',import.meta.url)));
assert(fs.existsSync(new URL('../dist/llms.txt',import.meta.url)));


for(const p of d.people)assert(fs.existsSync(new URL('../dist/people/'+p.id+'/index.html',import.meta.url)));
assert.equal(detectLanguage(['pl-PL']),'pl');assert.equal(detectLanguage(['uk-UA']),'uk');assert.equal(detectLanguage(['fr-FR']),'en');assert.equal(detectLanguage(['ru-RU'],'en'),'en');
for(const t of Object.values(translations))assert.deepEqual(Object.keys(t).sort(),Object.keys(translations.en).sort());
console.log('Search, network, GEDCOM, persistent URLs and language tests passed.');

const old='6e6f1682-4869-59c0-8862-f7ef849e6063', canonical='b669a1c9-e3c0-5658-85d1-9e217a4cfd46';
assert.equal(ix.profile(old).id,canonical);
assert.equal(ix.profile(canonical).timeline.length,2);
assert.equal(ix.profile(canonical).identity_decisions.length,1);
assert.equal(ix.profile(canonical).identity_decisions[0].evidence.length,2);
assert.equal(ix.find(old)[0].id,canonical);
assert(!d.people.some(p=>p.id===old));
assert(fs.existsSync(new URL('../dist/people/'+old+'/index.html',import.meta.url)));
assert(ix.profile('d7df3a63-df21-54d3-9c70-c0333da093da').timeline.some(e=>e.role==='deceased'));
assert.equal(ix.profile('29042330-369a-54e9-afbd-0aa06f066dd4').id,'62e6b094-bf97-5f4f-a7e2-9dbdeecfc09f');
assert.notEqual(ix.profile('d7df3a63-df21-54d3-9c70-c0333da093da').id,ix.profile('29042330-369a-54e9-afbd-0aa06f066dd4').id);
console.log('Identity redirects, evidence and distinct same-name father/child passed.');
const birthRows=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/953 — Voloshcha births 1785–1790');
assert.equal(birthRows.length,175);
const earlyEventIds=d.events.filter(e=>birthRows.some(r=>r.id===e.source_record_id));
assert.equal(earlyEventIds.filter(e=>e.event_type==='birth').length,175);
assert.equal(earlyEventIds.filter(e=>e.event_type==='baptism').length,175);
const john1786=ix.profile('3a805468-1462-5b85-b9ce-499b07051cf4');
assert(john1786.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1786-11-23'));
assert(john1786.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1790-01-13'));
assert(john1786.timeline.some(e=>e.event_type==='baptism'));
assert(john1786.relationships.some(r=>r.predicate==='father_of'));
assert(john1786.relationships.some(r=>r.predicate==='godfather_of'));
assert(gedcom(d,john1786.id).includes('1 BIRT'));
assert(gedcom(d,john1786.id).includes('1 DEAT'));
assert(gedcom(d,john1786.id).includes('1 BAPM'));
const twins=earlyEventIds.filter(e=>e.event_type==='birth'&&e.date_normalized==='1785-01-08'&&e.house_number_original==='7');
assert.equal(twins.length,2);
const twinChildren=twins.map(e=>ix.roleRows.get(e.id).find(o=>o.role==='child').person_id);
assert.notEqual(twinChildren[0],twinChildren[1]);
assert.equal(new Set(twins.map(e=>ix.roleRows.get(e.id).find(o=>o.role==='father').person_id)).size,1);
assert(earlyEventIds.some(e=>e.event_type==='birth'&&e.date_normalized==='1785-02'&&e.date_precision==='month'));
assert(birthRows.filter(r=>ix.records.get(r.id).fields.some(f=>f.field_key==='legitimacy'&&f.value_as_written==='Illegitimi')).length===2);
for(const e of earlyEventIds.filter(e=>e.event_type==='birth'))assert(!ix.roleRows.get(e.id).some(o=>o.role==='godfather'||o.role==='godmother'));
console.log('Complete 1785–1790 birth/baptism coverage, documented cross-batch matches, twins, source precision, and role separation passed.');
const decadeDeaths=d.events.filter(e=>e.event_type==='death'&&e.date_normalized.slice(0,4)>='1800'&&e.date_normalized.slice(0,4)<='1809');
assert.equal(decadeDeaths.length,269);
const familyDeaths=decadeDeaths.filter(e=>e.house_number_original==='121'&&['1807-10-20','1807-10-26','1807-11-04'].includes(e.date_normalized));
assert.equal(familyDeaths.length,3);
const prokip=familyDeaths.map(e=>ix.roleRows.get(e.id).find(o=>['father','spouse'].includes(o.role)).person_id);
assert.equal(new Set(prokip).size,1);
assert.equal(new Set(familyDeaths.map(e=>ix.roleRows.get(e.id).find(o=>o.role==='deceased').person_id)).size,3);
assert(decadeDeaths.some(e=>e.date_normalized==='1809-07-15'&&e.house_number_original==='107'&&ix.roleRows.get(e.id).some(o=>o.age_literal==='99')));
assert(decadeDeaths.some(e=>e.date_normalized==='1809-01-02'&&ix.records.get(e.source_record_id).fields.some(f=>f.field_key==='cause_of_death'&&f.value_as_written==='Epidemicus')));
console.log('Complete 1800–1809 death coverage and reconciled household passed.');
const priest=ix.profile('03be5042-3a29-558f-b776-5b0c8b1d6ab7');
assert(priest.timeline.some(e=>e.role==='deceased'&&e.date_normalized==='1795-02-28'));
assert(priest.timeline.filter(e=>e.role==='sponsor_spouse_reference').length>=7);
assert(d.coverage.merged_uuid_count>=226);
console.log('Full-corpus evidence-backed reconciliation preserves priest identity and source references.');
const andrii=d.people.filter(p=>p.names.some(n=>n.kind==='latin_alias'&&n.name==='Andrii Nechypor'));
assert(andrii.length>=5);
const h35=ix.profile('3e788576-5887-513f-8229-7e9d8ee5f050');
assert(h35.timeline.filter(e=>e.role==='father'&&e.event_type==='birth').length>=3);
assert.equal(ix.profile('f7f13008-4856-5059-936f-84562da453c2').id,'7b9515ee-f738-545d-bbd8-8c12664dc30e');
assert.equal(new Set(['3e788576-5887-513f-8229-7e9d8ee5f050','7b9515ee-f738-545d-bbd8-8c12664dc30e','e4a1291d-1af8-5dcd-a13b-2ef3da8a6fdb','d694cab7-616c-59e3-9b8d-4a2971549007','e2f686f9-d32d-5a06-be0e-e2976dd9efb4'].map(id=>ix.profile(id).id)).size,5);
console.log('Andrii Nechypor: five distinct profiles retained after evidence review.');
const mayTwins=d.events.filter(e=>e.event_type==='birth'&&e.house_number_original==='94'&&['1793-05-11','1793-05-12'].includes(e.date_normalized));
assert.equal(mayTwins.length,2);
for(const role of ['father','mother'])assert.equal(new Set(mayTwins.map(e=>ix.roleRows.get(e.id).find(o=>o.role===role).person_id)).size,1);
assert.equal(new Set(mayTwins.map(e=>ix.roleRows.get(e.id).find(o=>o.role==='child').person_id)).size,2);
console.log('1793 twins remain separate children with the same parent identities.');
const paternal=d.observations.find(o=>o.role==='paternal_grandfather_reference'&&o.name_as_written==='Petri Necypor');
assert(paternal);
const paternalProfile=ix.profile(paternal.person_id);
assert(paternalProfile.relationships.some(r=>r.predicate==='father_of'&&r.subject_person_id===paternalProfile.id));
assert(!d.people.some(p=>p.names.some(n=>n.name==='Ivan filius')));
console.log('Explicit paternal grandfather is retained without treating filius as a surname.');
const unnamed=d.observations.find(o=>o.role==='child'&&o.name_as_written==='[name not recorded]');
assert(unnamed);
const unnamedRecord=ix.records.get(unnamed.source_record_id);
assert(unnamedRecord.fields.some(f=>f.field_key==='child'&&!f.value_as_written));
assert(unnamedRecord.fields.some(f=>f.field_key==='sex'&&!f.value_as_written&&!f.normalized_value));
assert(ix.profile(unnamed.person_id).relationships.some(r=>r.predicate==='father_of'||r.predicate==='mother_of'));
console.log('Blank child name and sex preserved; unnamed child still has stable identity.');
const andriiHouseBridge=ix.profile('e4a1291d-1af8-5dcd-a13b-2ef3da8a6fdb');
assert.equal(andriiHouseBridge.id,'e4a1291d-1af8-5dcd-a13b-2ef3da8a6fdb');
assert(andriiHouseBridge.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1791-07-02'));
assert(andriiHouseBridge.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1799-04-05'));
const janHouseBridge=ix.profile('a15c3cee-f031-573a-be63-1c60ea83f1af');
assert(janHouseBridge.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1800-01-20'));
assert(janHouseBridge.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1801-02-28'));
console.log('House 72–80 corroboration attaches both children to existing death-profile UUIDs.');
const decadeBirthRecords=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/953 — Voloshcha births 1791–1800');
assert.equal(decadeBirthRecords.length,360);
const decadeBirthRecordIds=new Set(decadeBirthRecords.map(r=>r.id));
const decadeBirthEvents=d.events.filter(e=>decadeBirthRecordIds.has(e.source_record_id));
assert.equal(decadeBirthEvents.length,720);
assert.equal(decadeBirthEvents.filter(e=>e.event_type==='birth').length,360);
assert(decadeBirthEvents.some(e=>e.date_normalized==='1800-08'&&e.date_precision==='month'));
assert.equal(decadeBirthEvents.filter(e=>e.date_normalized==='1800-12'&&e.event_type==='birth').length,2);
console.log('Complete 1791–1800 birth and baptism series: 360 entries, 720 events; uncertain dates preserved.');

const earlyMarriageRows=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/953 — Voloshcha marriages 1791–1800');
assert(earlyMarriageRows.length>=12);
const firstMarriage=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1791-02-06'&&e.house_number_original==='18');
assert(firstMarriage);
const coupleRoles=ix.roleRows.get(firstMarriage.id);
assert.equal(coupleRoles.find(o=>o.role==='groom').age_literal,'19');
assert.equal(coupleRoles.find(o=>o.role==='bride').age_literal,'17');
assert.equal(coupleRoles.filter(o=>o.role==='witness').length,2);
for(const role of ['groom','bride'])assert(ix.profile(coupleRoles.find(o=>o.role===role).person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1792-06-13'));
const sameNameWedding=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1792-02-13'&&e.house_number_original==='79');
assert(sameNameWedding);
const sr=ix.roleRows.get(sameNameWedding.id);
assert(sr.some(o=>o.role==='groom_father'));
assert.notEqual(sr.find(o=>o.role==='groom').person_id,sr.find(o=>o.role==='witness'&&o.name_as_written==='Joannes Kaczmarz').person_id);
console.log('Marriage registry: ages, witness roles, parents, same-name distinct identities and cross-register family linkage passed.');
const danielMarriage1=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1791-11-13'&&e.house_number_original==='23');
const danielMarriage2=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1793-05-22'&&e.house_number_original==='23');
assert(danielMarriage1&&danielMarriage2);
const danielId=ix.roleRows.get(danielMarriage1.id).find(o=>o.role==='groom').person_id;
assert.equal(danielId,ix.roleRows.get(danielMarriage2.id).find(o=>o.role==='groom').person_id);
const daniel=ix.profile(danielId);
assert(daniel.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1793-03-25'&&e.role==='spouse'));
assert(daniel.identity_decisions.some(x=>x.evidence.length>=3));
assert(andriiHouseBridge.identity_decisions.some(x=>x.evidence.length>=3));
console.log('Widower remarriage reconciled against intervening death with explicit contextual source citations.');

const nameGroup=ix.groupMatches(ix.matchPeople('Andrii Nechypor'));
assert.equal(nameGroup.length,1);
assert(nameGroup[0].anchored.length>=5&&nameGroup[0].unresolved.length>0);
assert.equal(nameGroup[0].anchored.length+nameGroup[0].unresolved.length,ix.matchPeople('Andrii Nechypor').length);
const danielGroup=ix.groupMatches(ix.matchPeople('Danylo Szakali'));
assert.equal(danielGroup.length,1);
assert(danielGroup[0].anchored.some(p=>p.id===danielId));
assert(danielGroup[0].unresolved.length>0);
console.log('Search name groups preserve every UUID while separating unresolved references.');
assert.equal(earlyMarriageRows.length,71);
assert.equal(d.events.filter(e=>e.event_type==='marriage'&&earlyMarriageRows.some(r=>r.id===e.source_record_id)).length,71);
const widowWedding=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1796-02'&&ix.records.get(e.source_record_id).exact_transcription.includes('vidua Georgii Woytow'));
assert(widowWedding);
const widowRoles=ix.roleRows.get(widowWedding.id);
assert(widowRoles.some(o=>o.role==='bride_prior_spouse'));
assert(!widowRoles.some(o=>o.role==='bride_father'));
assert(ix.profile(widowRoles.find(o=>o.role==='bride').person_id).relationships.some(r=>r.predicate==='former_spouse_of'));
assert.equal(ix.profile('238a1f99-95bd-5563-85b5-d0538f5ed546').id,ix.profile('2ad91213-abde-5eb6-a7dd-1daf1716e020').id);
console.log('All 71 marriages indexed; explicit former spouse and repeated Andrii godfather are correctly recorded.');
const danielSearch=ix.searchMatches('Daniel Szakali');
assert(danielSearch.direct.some(p=>p.id===danielId));
for(const id of ['4de56a04-b310-5937-b635-e31d13d4805a','d9ac8151-5748-569a-9a2e-89f0609b9522']){assert(danielSearch.mentions.some(p=>p.id===id));assert(!danielSearch.direct.some(p=>p.id===id))}
const exactSurnameMatches=ix.searchMatches('Nechypor',{surname:'Nechypor'});
assert(exactSurnameMatches.direct.length>0);
assert(exactSurnameMatches.direct.every(p=>p.names.some(n=>n.kind==='latin_alias'&&n.name.endsWith(' Nechypor'))));
assert.equal(exactSurnameMatches.mentions.length,0);
console.log('Direct name and exact surname searches separate mentions of others in relational phrases.');
const copyRows=d.records.filter(r=>r.record_type==='death_copy');
assert.equal(copyRows.length,351);
const originalDecadeDeaths=d.events.filter(e=>e.event_type==='death' && /^179[1-9]|^1800/.test(e.date_normalized||''));
assert.equal(originalDecadeDeaths.length,212);
assert.equal(new Set(d.record_equivalence.filter(x=>x.relationship==='certified_copy_of').map(x=>x.original_record_id)).size,351);
assert(originalDecadeDeaths.every(e=>d.record_equivalence.some(x=>x.original_record_id===e.source_record_id)));
const parallelRows=d.records.filter(r=>r.record_type==='death_parallel');
const birthParallelRows=d.records.filter(r=>r.record_type==='birth_parallel');
const earlierTranscriptions=d.records.filter(r=>r.record_type==='earlier_transcription');
assert.equal(earlierTranscriptions.length,1);
assert.equal(d.record_equivalence.length,copyRows.length+parallelRows.length+birthParallelRows.length+earlierTranscriptions.length-1);
assert(!d.events.some(e=>[...copyRows,...parallelRows,...birthParallelRows,...earlierTranscriptions].some(r=>r.id===e.source_record_id)));
const barbaraCopy=copyRows.find(r=>r.page_locator==='Image 4346'&&r.row_locator==='right row 4');
assert(barbaraCopy&&barbaraCopy.exact_transcription.includes('Szakalio consors'));
const barbaraOriginal=d.record_equivalence.find(r=>r.comparison_record_id===barbaraCopy.id).original_record_id;
assert(ix.records.get(barbaraOriginal).comparison_record_ids.includes(barbaraCopy.id));
assert.equal(d.events.filter(e=>e.source_record_id===barbaraOriginal).length,1);
assert.equal(d.coverage.comparison_records,copyRows.length+parallelRows.length+birthParallelRows.length+earlierTranscriptions.length);
console.log('Historical death copies preserve their own row citations without adding duplicate events or people.');

const nextMarriageRows=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/953 — Voloshcha marriages 1801–1810');
assert.equal(nextMarriageRows.length,51);
assert.equal(d.events.filter(e=>e.event_type==='marriage'&&nextMarriageRows.some(r=>r.id===e.source_record_id)).length,51);
assert(!nextMarriageRows.some(r=>r.page_locator==='Image 4352'));
const joachimWedding=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1808-06-12'&&e.house_number_original==='70');
assert(joachimWedding);
const joachimId=d.observations.find(o=>o.source_record_id===joachimWedding.source_record_id&&o.role==='groom').person_id;
const joachimTimeline=ix.profile(joachimId).timeline;
assert(joachimTimeline.some(e=>e.event_type==='death'&&e.date_normalized==='1808-04-15'&&e.role==='spouse'));
console.log('Complete 1801–1810 marriage series, duplicate film excluded, and widower continuity verified.');

const andriiID='e4a1291d-1af8-5dcd-a13b-2ef3da8a6fdb';
const andriiGED=gedcom(d,andriiID);
const andriiIndividual=andriiGED.split(/\n0 @I\d+@ INDI\n/).find(x=>x.includes('1 UID '+andriiID));
const deathBlock=andriiIndividual.match(/1 DEAT\n(?:[2-9] [^\n]+\n)+/)[0];
assert.equal((deathBlock.match(/2 SOUR @S\d+@/g)||[]).length,2);
assert(deathBlock.includes('Image 4350; left row 1'));
assert(deathBlock.includes('Certified copy of the same event; not independent evidence.'));
assert(andriiGED.includes('https://archium.tsdial.archives.gov.ua/file-viewer/138212#file-1012494'));
assert.equal(d.events.filter(e=>e.event_type==='death'&&e.date_normalized.startsWith('1810')&&e.source_record_id&&ix.records.get(e.source_record_id).archive_ref==='Voloshcha school museum 2-18').length,17);
console.log('1810 final original page and multiple GEDCOM citations for one death verified.');

assert.equal(parallelRows.length,496);
assert.equal(new Set(d.record_equivalence.filter(x=>x.relationship==='parallel_register_entry'&&parallelRows.some(r=>r.id===x.comparison_record_id)).map(x=>x.original_record_id )).size,496);
const death1810Decade=d.events.filter(e=>e.event_type==='death'&&e.date_normalized.slice(0,4)>='1801'&&e.date_normalized.slice(0,4)<='1810');
assert.equal(death1810Decade.length,251);
assert(death1810Decade.every(e=>d.record_equivalence.some(x=>x.original_record_id===e.source_record_id&&x.relationship==='parallel_register_entry')));
assert(!parallelRows.some(r=>r.page_locator==='Image 4361'));
const ilko=ix.profile('c5202f59-9ba8-5e22-a865-0d1d9c8c13ea');
assert(ilko.person?ilko.person.names.some(n=>n.name==='Ilko Pavlenko [?]'):ilko.names.some(n=>n.name==='Ilko Pavlenko [?]'));
assert.equal(ilko.timeline.filter(e=>e.event_type==='death'&&e.role==='deceased').length,1);
const m1808=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1808-05-15'&&e.house_number_original==='80');
assert(m1808);
const groom1808=d.observations.find(o=>o.source_record_id===m1808.source_record_id&&o.role==='groom');
const groomProfile=ix.profile(groom1808.person_id);
assert(groomProfile.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1808-03-04'&&e.role==='spouse'));
assert(groomProfile.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1801-05-30'&&e.role==='groom'));
console.log('All 251 parallel death entries linked once; source-backed name recovery and widower continuity verified.');

const births1803=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/953 — Voloshcha births beginning 1803');
assert.equal(births1803.length,75);
assert.equal(new Set(births1803.map(r=>r.page_locator)).size,5);
const early1800BirthEvents=d.events.filter(e=>births1803.some(r=>r.id===e.source_record_id));
assert.equal(early1800BirthEvents.filter(e=>e.event_type==='birth').length,75);
assert.equal(early1800BirthEvents.filter(e=>e.event_type==='baptism').length,75);
const maria1803=ix.profile('d31af73b-f1f8-5157-89c2-eaaf8abfddc5');
assert(maria1803.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1803-03'&&e.date_precision==='month'));
assert(maria1803.timeline.some(e=>e.event_type==='baptism'&&e.date_normalized==='1803-03-05'));
assert(maria1803.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1807-04-27'));
const eliRows=births1803.filter(r=>r.page_locator==='Image 4367'&&['left row 1','left row 2'].includes(r.row_locator));
assert.equal(eliRows.length,2);
assert.equal(new Set(d.observations.filter(o=>eliRows.some(r=>r.id===o.source_record_id)&&o.role==='child').map(o=>o.person_id)).size,2);
assert.equal(new Set(d.observations.filter(o=>eliRows.some(r=>r.id===o.source_record_id)&&o.role==='father').map(o=>o.person_id)).size,2);
const priest1803=ix.profile('6aa40b8a-fbf9-557f-a21d-2b29d5ef8303');
assert(priest1803.timeline.some(e=>e.event_type==='baptism'&&e.role==='godfather'&&e.date_normalized==='1803-03-19'));
assert(priest1803.timeline.some(e=>e.event_type==='birth'&&e.role==='father'&&e.date_normalized==='1803-11-21'));
assert(priest1803.timeline.some(e=>e.event_type==='death'&&e.role==='father'&&e.date_normalized==='1806-12-19'));
console.log('1803–1804 visible births, cross-register life-event identity, priest-linked records and distinct namesakes passed.');

const museumBirthRows=d.records.filter(r=>r.archive_ref==='Voloshcha school museum 2-22');
assert.equal(museumBirthRows.length,659);
const museumBirthEvents=d.events.filter(e=>museumBirthRows.some(r=>r.id===e.source_record_id));
assert.equal(museumBirthEvents.filter(e=>e.event_type==='birth').length,659);
assert.equal(museumBirthEvents.filter(e=>e.event_type==='baptism'&&e.date_normalized===null&&e.date_precision==='unknown').length,634);
const onufrii1807=ix.profile('c0879be2-883f-57ce-989d-2652dfebbba9');
assert(onufrii1807.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1807-07-11'));
assert(onufrii1807.timeline.some(e=>e.event_type==='baptism'&&e.date_normalized===null));
assert(onufrii1807.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1807-08-10'));
const onufriiGed=gedcom(d,onufrii1807.id);
const onufriiBlock=onufriiGed.split(/\n0 @I\d+@ INDI\n/).find(x=>x.includes('1 UID '+onufrii1807.id));
assert(onufriiBlock.match(/1 BAPM\n2 (?:PLAC|SOUR)/));
assert(!onufriiBlock.includes('1 BAPM\n2 DATE'));
assert(museumBirthEvents.filter(e=>e.event_type==='baptism').every(e=>!e.house_number_original));
console.log('Museum births with undated baptisms: complete source roles and no fabricated date or house in GEDCOM.');

assert.equal(birthParallelRows.length,1085);
assert.equal(new Set(d.record_equivalence.filter(x=>birthParallelRows.some(r=>r.id===x.comparison_record_id)).map(x=>x.original_record_id)).size,1084);
const eufimia1808=ix.profile('71645e22-565c-5312-ab21-9d7fc72533cd');
assert(eufimia1808.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1808-08-07'&&e.record.comparison_record_ids.length===1));
assert(eufimia1808.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1809-02-11'));
const recoveredBaptism=museumBirthEvents.find(e=>e.event_type==='baptism'&&e.date_normalized==='1809-02-26');
assert(recoveredBaptism&&ix.records.get(recoveredBaptism.source_record_id).comparison_record_ids.length===1);
const twins1808=museumBirthEvents.filter(e=>e.event_type==='birth'&&e.date_normalized==='1808-04-14'&&e.house_number_original==='165');
assert.equal(twins1808.length,2);
assert.equal(new Set(twins1808.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role==='child').map(o=>o.person_id))).size,2);
assert.equal(new Set(twins1808.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role==='father').map(o=>o.person_id))).size,1);
console.log('Parallel birth rows matched individually, explicit baptism dates recovered, twins and birth-to-death identity preserved.');
const recoveredChild=ix.roleRows.get(recoveredBaptism.id).find(o=>o.role==='child').person_id;
const recoveredGed=gedcom(d,recoveredChild);
const recoveredIndi=recoveredGed.split(/\n0 @I\d+@ INDI\n/).find(x=>x.includes('1 UID '+recoveredChild));
const recoveredBlock=recoveredIndi.match(/1 BAPM\n(?:[2-9] [^\n]+\n)+/)[0];
assert(recoveredBlock.includes('2 DATE 26 FEB 1809'));
assert(recoveredBlock.includes('Baptism date supplied by the cited parallel register'));
assert.equal((recoveredBlock.match(/2 SOUR @S\d+@/g)||[]).length,2);

const ambiguousTwin=birthParallelRows.find(r=>r.page_locator==='Image 4373'&&r.row_locator==='right row 9');
assert(ambiguousTwin);
assert(!d.record_equivalence.some(x=>x.comparison_record_id===ambiguousTwin.id));
assert(ix.records.get(ambiguousTwin.id).fields.some(f=>f.field_key==='comparison_status'&&f.verification==='uncertain'));
assert.equal(ix.records.get(ambiguousTwin.id).fields.filter(f=>f.field_key.startsWith('candidate_')).length,2);
const bokataTwins=museumBirthEvents.filter(e=>e.event_type==='birth'&&e.date_normalized==='1810-01-27'&&e.house_number_original==='21');
assert.equal(bokataTwins.length,2);
assert.equal(new Set(bokataTwins.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role==='child').map(o=>o.person_id))).size,2);
assert.equal(new Set(bokataTwins.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role==='father').map(o=>o.person_id))).size,1);
assert(bokataTwins.every(e=>!e.record_notes?.includes('unresolved')));
assert(museumBirthEvents.some(e=>e.event_type==='baptism'&&e.date_normalized==='1810-01-05'));
console.log('Conflicting twins kept separate; unresolved parallel citation available without invented equivalence.');

const damian1810=ix.profile('a0a04a55-fed7-5516-bed7-fcd4433bc441');
assert(damian1810.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1803-05-08'));
assert(damian1810.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1810-03-22'&&e.role==='father'));
const twoBilinskiBirths=museumBirthEvents.filter(e=>e.event_type==='birth'&&e.house_number_original==='152'&&['1810-08-15','1810-10-12'].includes(e.date_normalized));
assert.equal(twoBilinskiBirths.length,2);
assert.equal(new Set(twoBilinskiBirths.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role==='child').map(o=>o.person_id))).size,2);
assert(twoBilinskiBirths.every(e=>ix.records.get(e.source_record_id).notes.includes('unusually short')));
console.log('1810 marriage-to-birth family continuity and unresolved short birth interval verified.');

const marriages1811=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/953 — Voloshcha marriages 1811–1820');
assert.equal(marriages1811.length,105);
assert.equal(d.events.filter(e=>e.event_type==='marriage'&&marriages1811.some(r=>r.id===e.source_record_id)).length,105);
const widowEva=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1812-05-23'&&e.house_number_original==='76');
assert(widowEva);
const widowEvaRoles=ix.roleRows.get(widowEva.id);
assert(widowEvaRoles.some(o=>o.role==='bride_prior_spouse'&&o.name_as_written==='Michaelis Necypor'));
assert.equal(widowEvaRoles.filter(o=>o.role==='groom').length,1);
const andriiLev1812=ix.profile('1d8729d5-9462-5335-86fb-e2fcf03a000f');
assert(andriiLev1812.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1790-12-12'));
assert(andriiLev1812.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1812-11-15'&&e.role==='groom'));
const annaTershak1811=ix.profile('bac14bc8-c9fe-5a56-9c64-3289daa41325');
assert(annaTershak1811.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1811-02-17'&&e.role==='bride'));
assert(ix.profile('59b96071-9255-545a-868a-8b4473b42fd2').names.some(n=>n.name==='Anna Nechypor'));
console.log('1811–1813 marriages: observed prior spouse, birth-to-marriage links and normalized maiden variants verified.');

const historicalSurname=ix.searchMatches('Necypor');
assert(historicalSurname.direct.some(p=>p.id==='59b96071-9255-545a-868a-8b4473b42fd2'));
assert(exactSurnameMatches.direct.every(p=>historicalSurname.direct.some(q=>q.id===p.id)));
assert(historicalSurname.mentions.some(p=>p.id==='0847a449-0745-51ff-a6da-7abe8f03e2e5'));
assert(!historicalSurname.direct.some(p=>p.id==='0847a449-0745-51ff-a6da-7abe8f03e2e5'));
console.log('Historical surname variants return canonical own-name matches without turning spousal mentions into surnames.');

const mariaLev1814=ix.profile('590f8149-621a-5419-934a-88e8b0e9f108');
assert(mariaLev1814.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1799-04-19'));
assert(mariaLev1814.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1814-05-08'));
const vasylLev1806=ix.profile('d1ad1bd8-1b04-5c5b-8667-deacbcfcd80a');
assert(vasylLev1806.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1806-04-06'&&e.role==='deceased'));
assert(vasylLev1806.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1799-04-19'&&e.role==='father'));
assert(vasylLev1806.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1814-05-08'&&e.role==='bride_father'));
assert.notEqual(vasylLev1806.id,ix.profile('0c80b54b-dfd3-57eb-a500-681363fff992').id);
const kuzmaG=ix.profile('35f273a0-1c5b-5794-9be2-149539eeb112');
assert(kuzmaG.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1797-11-11'));
assert(kuzmaG.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1810-01-31'));
assert(kuzmaG.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1804-02-21'&&e.role==='father'));
assert.equal(kuzmaG.id,ix.profile('83bdc3dc-f16d-5ceb-8c51-f8a7b4f9e30c').id);
assert(kuzmaG.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1815-02-04'&&e.role==='spouse'));
assert(kuzmaG.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1815-06-04'));
console.log('Three-register father/daughter life history, distinct same-name deaths, and 1797 marriage/1810 births verified.');

const wedding1818=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1818-01-25'&&e.house_number_original==='24');
assert(wedding1818);
const w1818roles=ix.roleRows.get(wedding1818.id);
const groom1818=w1818roles.find(o=>o.role==='groom');const bride1818=w1818roles.find(o=>o.role==='bride');
const gm1818=w1818roles.find(o=>o.role==='groom_mother');const bm1818=w1818roles.find(o=>o.role==='bride_mother');
assert.equal(gm1818.name_as_written,'Agatha de Badeckich');
assert.equal(bm1818.name_as_written,'Catharina');
assert(ix.profile(gm1818.person_id).relationships.some(r=>r.predicate==='mother_of'&&r.object_person_id===groom1818.person_id));
assert(ix.profile(bm1818.person_id).relationships.some(r=>r.predicate==='mother_of'&&r.object_person_id===bride1818.person_id));
const r1816=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1816-02-25'&&e.house_number_original==='35');
assert(ix.roleRows.get(r1816.id).some(o=>o.role==='bride_prior_spouse'&&o.name_as_written==='Alexii Tanczyn'));
const andrii1795wed=ix.profile('8e4232e9-290c-536d-826e-582124d55b75');
assert(andrii1795wed.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1795-08-01'));
assert(andrii1795wed.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1817-11-16'&&e.house_number_original==='144'));
const mykytaFather=ix.profile('8e8b7576-2db6-56ff-a357-39b61bfdf9c5');
assert(mykytaFather.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1808-11-07'&&e.house_number_original==='144'));
assert(mykytaFather.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1817-11-16'&&e.role==='groom_father'));
console.log('1818 mothers and 1816 prior spouse are explicit graph roles, 1795 Andrii reconciled across house move and marriage.');

const julianaBirth=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1811-12-29'&&e.house_number_original==='20');
assert(julianaBirth);
const julianaId=ix.roleRows.get(julianaBirth.id).find(o=>o.role==='child').person_id;
assert(ix.profile(julianaId).timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1812-02-09'));
assert.equal(ix.roleRows.get(julianaBirth.id).find(o=>o.role==='father').person_id,'3f081ead-7777-5972-9f65-9891e797f9dc');
const sofia=ix.profile('c2a5033b-fb00-59a2-8871-239a2ebf5821');
assert(sofia.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1811-07-22'));
assert(sofia.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1815-06-15'));
console.log('1811 birth and death pairs, preserved father UUID and explicitly documented alias verified.');

const matrona=ix.profile('bc4d043a-3ce5-5307-9f1c-b6f76e547a0f');
assert(matrona.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1813-04-18'&&e.house_number_original==='20'));
assert(matrona.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1814-07-18'&&e.house_number_original==='20'));
const matronaBirth=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1813-04-18'&&e.house_number_original==='20');
assert.equal(ix.roleRows.get(matronaBirth.id).find(o=>o.role==='father').person_id,'3f081ead-7777-5972-9f65-9891e797f9dc');
const matronaDeath=matrona.timeline.find(e=>e.event_type==='death');
assert(!ix.roleRows.get(matronaDeath.id).some(o=>o.role==='father'));
console.log('1813 Matrona birth and death joined without inventing parentage on death record.');

const panteleimonBirth=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1813-11-23'&&e.house_number_original==='57');
assert(panteleimonBirth);
const panteleimonChild=ix.roleRows.get(panteleimonBirth.id).find(o=>o.role==='child');
assert.equal(panteleimonChild.name_as_written,'Pantilemon');
const olderSibling=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1810-01-12'&&e.house_number_original==='57');
assert(olderSibling);
for(const role of ['father','mother']) assert.equal(ix.roleRows.get(panteleimonBirth.id).find(o=>o.role===role).person_id,ix.roleRows.get(olderSibling.id).find(o=>o.role===role).person_id);
const swobod=d.observations.find(o=>o.name_as_written==='Onufrius Swobodziak vel Woytowicz'&&o.role==='father');
const babyn=d.observations.find(o=>o.name_as_written==='Joanes Lew vulgo Babyn'&&o.role==='father');
assert(swobod&&babyn);
for(const [o, name] of [[swobod,'Onufrius Woytowicz'],[babyn,'Joanes Babyn']]) {
 assert(ix.profile(o.person_id).names.some(n=>n.name===name&&n.kind==='other_alias'));
 assert(ix.find(name).some(p=>p.id===o.person_id));
}
const priestChild=d.observations.find(o=>o.name_as_written==='Jewellotta vel Eva'&&o.role==='child');
assert(ix.profile(priestChild.person_id).names.some(n=>n.name==='Eva'&&n.kind==='other_alias'));
console.log('Pinczak sibling parents, recorded alternate surnames and child alternate given name verified.');

const udiak1785=ix.profile('4540866d-44a4-530b-85b5-9c4e1a66caf5'), udiakElder=ix.profile('59113ff9-0ec9-595f-9381-11e00fbf8c19');
assert(udiak1785.id!==udiakElder.id);
assert(udiak1785.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1785-07-28'&&e.role==='child'));
assert(udiak1785.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1820-07-30'&&e.role==='groom'));
assert(!udiak1785.timeline.some(e=>e.role==='father'&&e.date_normalized&&e.date_normalized<'1820-07-30'));
assert(udiakElder.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1814-08-28'&&e.role==='father'));
const annaUdiak=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1814-02-17'&&e.house_number_original==='104');
assert(annaUdiak);
assert.notEqual(ix.roleRows.get(annaUdiak.id).find(o=>o.role==='father').person_id,udiakElder.id);
const bilinskiTwins=museumBirthEvents.filter(e=>e.event_type==='birth'&&e.date_normalized==='1814-08-08'&&e.house_number_original==='120');
assert.equal(bilinskiTwins.length,2);
for(const role of ['child','father','mother']) assert.equal(new Set(bilinskiTwins.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,role==='child'?2:1);
console.log('Udiak elder separated from 1785-born groom, both prior UUIDs restored; explicitly recorded twins kept distinct.');

const kobykTwins=museumBirthEvents.filter(e=>e.event_type==='birth'&&e.date_normalized==='1815-04-21'&&e.house_number_original==='20');
assert.equal(kobykTwins.length,2);
for(const role of ['child','father','mother']) assert.equal(new Set(kobykTwins.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,role==='child'?2:1);
const twinBaptisms=museumBirthEvents.filter(e=>e.event_type==='baptism'&&kobykTwins.some(b=>b.source_record_id===e.source_record_id));
for(const role of ['godfather','godmother']) assert.equal(new Set(twinBaptisms.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,1);
for(const birth of kobykTwins){
 const roles=ix.roleRows.get(birth.id);
 assert.equal(roles.find(o=>o.role==='father').person_id,'3f081ead-7777-5972-9f65-9891e797f9dc');
 assert.equal(roles.find(o=>o.role==='mother').name_as_written,'Xiczka a Halak');
 const child=roles.find(o=>o.role==='child');
 const death=ix.profile(child.person_id).timeline.find(e=>e.event_type==='death');
 assert.equal(death.date_normalized,child.name_as_written==='Maria'?'1817-10-16':'1817-10-02');
}
assert.equal(ix.profile('0099c74a-e177-57ca-8a22-74474b2321c8').latin_name,'Kseniia Halak');
console.log('Kobyk twins born 21 April 1815 retain distinct life histories, shared parents and explicit mother surname.');

const alexius1816=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1816-04-04'&&e.house_number_original==='108');
const alexiusChild=ix.roleRows.get(alexius1816.id).find(o=>o.role==='child');
const alexiusProfile=ix.profile(alexiusChild.person_id);
assert(alexiusProfile.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1817-06-13'));
assert(alexiusProfile.names.some(n=>n.name.includes('Pinczak vel Hruszczak')));
const zakhar=ix.profile('4f6d7bd3-4d0d-52d8-8c0d-5eb47de3e439');
assert(zakhar.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1791-11-13'));
assert(zakhar.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1816-07-25'&&e.role==='father'));
for(const day of ['1816-01-02','1816-06-10']) assert(museumBirthEvents.some(e=>e.event_type==='birth'&&e.date_normalized===day&&e.locality_normalized==='Mainych'));
console.log('Explicit surname alternative corroborated across birth/death; 1791 marriage linked to 1816 birth; Mainych locality preserved.');

const fewrona1796=ix.profile('f31a5857-313b-59f9-ac12-3cb7dfb9f32d');
assert(fewrona1796.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1796-07-01'&&e.role==='child'));
assert(fewrona1796.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1811-11-17'&&e.role==='bride'));
assert(fewrona1796.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1814-01-02'&&e.role==='mother'));
assert(fewrona1796.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1816-10-23'&&e.role==='mother'));
const maria1816=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1816-10-23'&&e.house_number_original==='94');
assert.equal(ix.roleRows.get(maria1816.id).find(o=>o.role==='mother').person_id,fewrona1796.id);
assert(ix.profile(ix.roleRows.get(maria1816.id).find(o=>o.role==='child').person_id).timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1816-10-27'));
console.log('Three-generation Terszak–Necypor chain and October 1816 infant death verified; original age discrepancy preserved.');

const oct18=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1817-10-18'&&e.house_number_original==='92');
const oct28=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1817-10-28'&&e.house_number_original==='111');
assert.notEqual(ix.roleRows.get(oct18.id).find(o=>o.role==='father').person_id,ix.roleRows.get(oct28.id).find(o=>o.role==='father').person_id);
const simeon1817=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1817-05-22'&&e.house_number_original==='104');
assert.notEqual(ix.roleRows.get(simeon1817.id).find(o=>o.role==='father').person_id,udiakElder.id);
assert.equal(ix.roleRows.get(simeon1817.id).find(o=>o.role==='father').person_id,ix.roleRows.get(annaUdiak.id).find(o=>o.role==='father').person_id);
assert(!ix.profile(ix.roleRows.get(simeon1817.id).find(o=>o.role==='child').person_id).timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1818-11-19'));
const femaleFirst=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1816-12-27'&&e.house_number_original==='62');
const femaleFirstBaptism=museumBirthEvents.find(e=>e.event_type==='baptism'&&e.source_record_id===femaleFirst.source_record_id);
assert(ix.roleRows.get(femaleFirstBaptism.id).some(o=>o.role==='godmother'&&o.name_as_written==='Maria uxor Joachimi Necypor'));
assert(ix.roleRows.get(femaleFirstBaptism.id).some(o=>o.role==='godfather'&&o.name_as_written==='Joachimus Pinczak'));
console.log('Distinct Andreas Necypor households, Udiak family evidence, and reversed sponsor order verified.');

const max1818=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1818-02-02'&&e.house_number_original==='104');
assert.equal(ix.roleRows.get(max1818.id).find(o=>o.role==='father').person_id,udiakElder.id);
const eva1818=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1818-03-19'&&e.house_number_original==='33');
const juliana1816=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1816-01-02'&&e.house_number_original==='33');
for(const role of ['father','mother']) assert.equal(ix.roleRows.get(eva1818.id).find(o=>o.role===role).person_id,ix.roleRows.get(juliana1816.id).find(o=>o.role===role).person_id);
for(const [birth,death] of [[eva1818,'1818-12-14'],[juliana1816,'1817-02-15']]) assert(ix.profile(ix.roleRows.get(birth.id).find(o=>o.role==='child').person_id).timeline.some(e=>e.event_type==='death'&&e.date_normalized===death));
console.log('1818 elder Udiak corroboration and Josaphat sibling birth/death links verified.');

const joanes1818=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1818-10-20'&&e.house_number_original==='57');
for(const role of ['father','mother']) assert.equal(ix.roleRows.get(joanes1818.id).find(o=>o.role===role).person_id,ix.roleRows.get(panteleimonBirth.id).find(o=>o.role===role).person_id);
assert.notEqual(ix.roleRows.get(joanes1818.id).find(o=>o.role==='child').person_id,ix.roleRows.get(olderSibling.id).find(o=>o.role==='child').person_id);
const terszakTwins=museumBirthEvents.filter(e=>e.event_type==='birth'&&e.date_normalized==='1818-10-31'&&e.house_number_original==='93');
assert.equal(terszakTwins.length,2);
for(const role of ['child','father','mother']) assert.equal(new Set(terszakTwins.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,role==='child'?2:1);
const terszakTwinsBaptism=museumBirthEvents.filter(e=>e.event_type==='baptism'&&terszakTwins.some(b=>b.source_record_id===e.source_record_id));
for(const role of ['godfather','godmother']) assert.equal(new Set(terszakTwinsBaptism.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,2);
console.log('Pinczak sibling identity and same-name children, Terszak twins with distinct godparents verified.');

const fedenkoAlias=d.observations.find(o=>o.role==='father'&&o.name_as_written==='Antonius Fedenko vel Pinczak');
assert(fedenkoAlias);
assert(ix.profile(fedenkoAlias.person_id).names.some(n=>n.name==='Antonius Pinczak'&&n.kind==='other_alias'));
for(const day of ['1813-05-01','1816-10-01','1819-09-20']) {
 const b=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized===day&&e.house_number_original==='102');
 assert.equal(ix.roleRows.get(b.id).find(o=>o.role==='father').person_id,fedenkoAlias.person_id);
}
const cirilConflict=museumBirthEvents.filter(e=>e.event_type==='birth'&&['1819-04-10','1819-04-20'].includes(e.date_normalized)&&e.house_number_original==='146');
assert.equal(cirilConflict.length,2);
for(const role of ['father','mother']) assert.equal(new Set(cirilConflict.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,1);
assert.equal(new Set(cirilConflict.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role==='child').map(o=>o.person_id))).size,2);
console.log('Explicit Fedenko/Pinczak alias corroborates earlier household; conflicting April 1819 entries preserve both observations.');

const greg1819=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1819-10-10'&&e.house_number_original==='104');
const gregFather=ix.roleRows.get(greg1819.id).find(o=>o.role==='father').person_id;
assert.equal(gregFather,ix.roleRows.get(simeon1817.id).find(o=>o.role==='father').person_id);
assert.notEqual(gregFather,udiakElder.id);
assert(ix.profile(ix.roleRows.get(greg1819.id).find(o=>o.role==='child').person_id).timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1820-01-17'));
assert(ix.profile(gregFather).timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1820-01-17'&&e.role==='father'));
const maria1819=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1819-10-26'&&e.house_number_original==='33');
for(const role of ['father','mother']) assert.equal(ix.roleRows.get(maria1819.id).find(o=>o.role===role).person_id,ix.roleRows.get(eva1818.id).find(o=>o.role===role).person_id);
const christmas1819=museumBirthEvents.filter(e=>e.event_type==='birth'&&e.date_normalized==='1819-12-25'&&e.house_number_original==='62');
assert.equal(christmas1819.length,2);
for(const role of ['child','father','mother']) assert.equal(new Set(christmas1819.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,role==='child'?2:1);
const bokata1820=museumBirthEvents.filter(e=>e.event_type==='birth'&&['1820-01-07','1820-01-21'].includes(e.date_normalized)&&['24','21'].includes(e.house_number_original));
assert.equal(bokata1820.length,2);
assert.notEqual(ix.roleRows.get(bokata1820[0].id).find(o=>o.role==='father').person_id,ix.roleRows.get(bokata1820[1].id).find(o=>o.role==='father').person_id);
console.log('Gregorius birth/death resolves previously ambiguous father, Christmas siblings and distinct Bokata households verified.');

for(const [day,house,death] of [['1820-01-07','24','1820-01-30'],['1819-12-31','80','1820-08-09']]){
 const b=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized===day&&e.house_number_original===house);
 assert(ix.profile(ix.roleRows.get(b.id).find(o=>o.role==='child').person_id).timeline.some(e=>e.event_type==='death'&&e.date_normalized===death));
}
const grHruszczak=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1820-02-03'&&e.house_number_original==='17');
const eustBirth=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1820-02-08'&&e.house_number_original==='84');
const eustBaptism=museumBirthEvents.find(e=>e.event_type==='baptism'&&e.source_record_id===eustBirth.source_record_id);
assert.equal(ix.roleRows.get(grHruszczak.id).find(o=>o.role==='mother').person_id,ix.roleRows.get(eustBaptism.id).find(o=>o.role==='godmother').person_id);
assert.equal(ix.roleRows.get(grHruszczak.id).find(o=>o.role==='father').person_id,ix.roleRows.get(eustBaptism.id).find(o=>o.role==='sponsor_spouse_reference').person_id);
const pantelemon1820=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1820-04-21'&&e.house_number_original==='12');
assert(ix.profile(ix.roleRows.get(pantelemon1820.id).find(o=>o.role==='father').person_id).timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1820-05-03'&&e.role==='father'));
assert(!ix.profile(ix.roleRows.get(pantelemon1820.id).find(o=>o.role==='child').person_id).timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1820-05-03'));
console.log('Birth/death certainties reconciled, Hafia appears as mother and godmother, conflicting child given names retained.');

const parij=d.observations.find(o=>o.role==='father'&&o.name_as_written==='Nicitius Pinczak vel Parij');
assert(parij);
assert(ix.profile(parij.person_id).names.some(n=>n.name==='Nicitius Parij'&&n.kind==='other_alias'));
assert(ix.profile(parij.person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1814-03-17'));
assert.equal(new Set(museumBirthRows.map(r=>r.page_id)).size,47);
const springTwins=museumBirthEvents.filter(e=>e.event_type==='birth'&&e.date_normalized==='1821-03-18'&&e.house_number_original==='87');
assert.equal(springTwins.length,2);
for(const role of ['child','father','mother']) assert.equal(new Set(springTwins.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,role==='child'?2:1);
for(const b of springTwins){
 const baptism=museumBirthEvents.find(e=>e.event_type==='baptism'&&e.source_record_id===b.source_record_id);
 assert.equal(baptism.date_normalized,'1821-03-18');
 assert.equal(ix.records.get(b.source_record_id).comparison_record_ids.length,1);
}
const g1821=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1821-01-12'&&e.house_number_original==='104');
assert.equal(ix.roleRows.get(g1821.id).find(o=>o.role==='father').person_id,udiakElder.id);
const dudycz1814=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1814-11-29'&&e.house_number_original==='116');
const znak1821=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1821-01-09'&&e.house_number_original==='116');
assert.equal(ix.roleRows.get(dudycz1814.id).find(o=>o.role==='father').person_id,ix.roleRows.get(znak1821.id).find(o=>o.role==='father').person_id);
assert.notEqual(ix.roleRows.get(dudycz1814.id).find(o=>o.role==='mother').person_id,ix.roleRows.get(znak1821.id).find(o=>o.role==='mother').person_id);
console.log('Complete 52-page museum volume, 20 new cross-linked baptisms, Parij alias, 1821 twins, distinct mother surnames and elder Udiak verified.');

const volume3rows=d.records.filter(r=>r.archive_ref==='Voloshcha school museum 2-23');
assert.equal(volume3rows.length,623);
const volume3events=d.events.filter(e=>volume3rows.some(r=>r.id===e.source_record_id));
assert.equal(volume3events.length,1246);
assert(volume3events.every(e=>e.date_normalized));
const agripina=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1821-06-15'&&e.house_number_original==='104');
assert.equal(ix.roleRows.get(agripina.id).find(o=>o.role==='father').person_id,'4540866d-44a4-530b-85b5-9c4e1a66caf5');
assert.notEqual(ix.roleRows.get(agripina.id).find(o=>o.role==='father').person_id,udiakElder.id);
const longin=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1821-07-17'&&e.house_number_original==='64');
assert.equal(volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===longin.source_record_id).date_normalized,'1821-07-18');
assert(!ix.roleRows.get(longin.id).some(o=>o.role==='father'));
const terleckiTwins=volume3events.filter(e=>e.event_type==='birth'&&e.date_normalized==='1821-08-01'&&e.house_number_original==='29');
assert.equal(terleckiTwins.length,2);
for(const role of ['child','father','mother']) assert.equal(new Set(terleckiTwins.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,role==='child'?2:1);
for(const b of terleckiTwins) assert.equal(ix.records.get(b.source_record_id).comparison_record_ids.length,1);
for(const [days,house] of [[['1821-06-07','1821-06-16'],'73'],[['1821-08-01','1821-10-13'],'69']]){
 const b=volume3events.filter(e=>e.event_type==='birth'&&days.includes(e.date_normalized)&&e.house_number_original===house);
 assert.equal(b.length,2);
 for(const role of ['father','mother']) assert.equal(new Set(b.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,1);
 assert.equal(new Set(b.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role==='child').map(o=>o.person_id))).size,2);
}
assert.equal(volume3rows.filter(r=>ix.records.get(r.id).comparison_record_ids.length===1).length,620);
console.log('Volume III, distinct dates, twin identities, uncertain repeated entries and young Udiak groom verified.');

const kozma=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1821-11-11'&&e.house_number_original==='65');
const fedor=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1824-06-18');
for(const role of ['father','mother']) assert.equal(ix.roleRows.get(kozma.id).find(o=>o.role===role).person_id,ix.roleRows.get(fedor.id).find(o=>o.role===role).person_id);
const kozmaBaptism=volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===kozma.source_record_id);
assert.equal(ix.roleRows.get(kozmaBaptism.id).find(o=>o.role==='godfather').person_id,ix.roleRows.get(d.events.find(e=>e.event_type==='baptism'&&e.source_record_id===fedor.source_record_id).id).find(o=>o.role==='godfather').person_id);
assert.equal(ix.records.get(kozma.source_record_id).comparison_record_ids.length,2);
const tetyna=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1821-12-08'&&e.house_number_original==='118');
assert(!ix.roleRows.get(tetyna.id).some(o=>o.role==='father'));
const hudyma=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1821-11-18'&&e.house_number_original==='15');
assert(ix.roleRows.get(hudyma.id).some(o=>o.role==='mother'));
console.log('Kozma–Fedor sibling parents and repeated godfather, unknown father, and mother retained despite copy omission verified.');

const greg1822=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1822-04-04'&&e.house_number_original==='9');
assert.equal(volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===greg1822.source_record_id).date_normalized,'1822-05-09');
const anna1822=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1822-06-22'&&e.house_number_original==='2');
assert.equal(volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===anna1822.source_record_id).date_normalized,'1822-06-22');
const annaCopy=birthParallelRows.find(r=>r.page_locator==='Image 4400'&&r.row_locator==='left row 7');
assert(annaCopy.exact_transcription.includes('baptism_literal: 23'));
const basilius1822=volume3events.filter(e=>e.event_type==='birth'&&e.date_normalized==='1822-04-03'&&['1','168'].includes(e.house_number_original));
assert.equal(basilius1822.length,2);
assert.notEqual(ix.roleRows.get(basilius1822[0].id).find(o=>o.role==='child').person_id,ix.roleRows.get(basilius1822[1].id).find(o=>o.role==='child').person_id);
assert.equal(basilius1822.filter(e=>ix.roleRows.get(e.id).some(o=>o.role==='father')).length,1);
assert(!birthParallelRows.some(r=>r.page_locator==='Image 4399'));
console.log('Cross-month baptism, conflicting parallel date, same-day distinct namesakes, and refilmed duplicate exclusion verified.');

const longin1823=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1823-02-14'&&e.house_number_original==='29');
assert(!ix.roleRows.get(longin1823.id).some(o=>o.role==='father'));
const presumed=ix.roleRows.get(longin1823.id).find(o=>o.role==='presumed_father_reference');assert(presumed);
const longinId=ix.roleRows.get(longin1823.id).find(o=>o.role==='child').person_id;
assert(d.relationships.some(r=>r.predicate==='presumed_father_of'&&r.subject_person_id===presumed.person_id&&r.object_person_id===longinId));
assert(!d.relationships.some(r=>r.predicate==='father_of'&&r.object_person_id===longinId));
const pinczakClose=volume3events.filter(e=>e.event_type==='birth'&&['1823-04-27','1823-04-29'].includes(e.date_normalized)&&e.house_number_original==='72');
assert.equal(pinczakClose.length,2);
for(const role of ['father','mother','child']) assert.equal(new Set(pinczakClose.map(e=>ix.roleRows.get(e.id).find(o=>o.role===role).person_id)).size,role==='child'?2:1);
const three=volume3events.filter(e=>e.event_type==='birth'&&e.date_normalized==='1823-05-02');
assert.equal(three.length,3);
for(const role of ['father','mother','child']) assert.equal(new Set(three.map(e=>ix.roleRows.get(e.id).find(o=>o.role===role).person_id)).size,3);
console.log('Qualified paternity acknowledgment, two-day siblings, three same-day namesakes, and parental UUID separation verified.');

for(const [date,house,copyImage,copyRow,copyLiteral] of [['1823-07-25','5','Image 4403','right row 2','25 June'],['1823-09-16','17','Image 4404','left row 3','15'],['1823-11-25','9','Image 4404','right row 3','23']]){
 const e=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized===date&&e.house_number_original===house);
 assert(e);
 const bapt=volume3events.find(b=>b.event_type==='baptism'&&b.source_record_id===e.source_record_id);
 assert.equal(bapt.date_normalized,date);
 const cp=birthParallelRows.find(r=>r.page_locator===copyImage&&r.row_locator===copyRow);
 assert(cp.exact_transcription.includes('baptism_literal: '+copyLiteral));
 assert.equal(ix.records.get(e.source_record_id).comparison_record_ids.length,1);
}
console.log('Month and day conflicts preserved in both sources without overwriting original event dates.');

assert.equal(fedor.id,'56c97b7c-e019-539a-931d-3bf59d906224');
assert.equal(fedor.source_record_id,'3ec635e5-58b2-5b13-9ef5-0de9222b188b');
assert.equal(ix.roleRows.get(fedor.id).find(o=>o.role==='child').person_id,'ce00b340-6224-5564-949d-971dcd94aa0f');
assert.equal(d.events.filter(e=>e.date_normalized==='1824-06-18'&&e.event_type==='birth'&&e.house_number_original==='65').length,1);
assert.equal(ix.profile('204c23c4-56d1-5aa0-a886-0a00e252c911').timeline.filter(e=>e.event_type==='birth'&&e.role==='child').length,1);
assert(d.record_equivalence.some(r=>r.relationship==='earlier_transcription_of'&&r.comparison_record_id==='22d4a01d-6d28-5b35-8104-3e895c4d4249'&&r.original_record_id===kozma.source_record_id));
const ben=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1824-03-24'&&e.house_number_original==='56');
assert.equal(ix.roleRows.get(ben.id).find(o=>o.role==='father').person_id,'44b59f11-2912-5698-a60f-12c32c3b14d0');
const benBaptism=volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===ben.source_record_id);assert(ix.roleRows.get(benBaptism.id).some(o=>o.role==='baptizing_priest'));
console.log('Seeded Fedor record, event and person UUIDs retained; Kozma earlier transcription superseded and no duplicate birth; baptizing priest separately recorded.');

const masiakTwins=volume3events.filter(e=>e.event_type==='birth'&&e.date_normalized==='1824-12-19'&&e.house_number_original==='11');
assert.equal(masiakTwins.length,2);
for(const role of ['child','father','mother'])assert.equal(new Set(masiakTwins.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,role==='child'?2:1);
const masiakTwinBaptisms=masiakTwins.map(b=>volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===b.source_record_id));
for(const role of ['godfather','godmother'])assert.equal(new Set(masiakTwinBaptisms.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,role==='godmother'?2:1);
const shortInterval=volume3events.filter(e=>e.event_type==='birth'&&['1825-01-02','1825-02-06'].includes(e.date_normalized)&&e.house_number_original==='119');
assert.equal(shortInterval.length,2);
for(const role of ['child','father','mother']) assert.equal(new Set(shortInterval.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,role==='child'?2:1);
const copyPraxeda=birthParallelRows.find(r=>r.page_locator==='Image 4408'&&r.row_locator==='left row 1');
assert(copyPraxeda.exact_transcription.includes('sex: F'));
assert.equal(ix.records.get(fedor.source_record_id).comparison_record_ids.length,1);
console.log('Masiak twins share parents and godfather, distinct godmothers; short interval siblings preserved; Fedor parallel citation and conflicting sex mark verified.');

const thomasCzayka=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1825-04-17'&&e.house_number_original==='39');
const joachimusCzayka=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1822-11-19'&&e.house_number_original==='39');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(thomasCzayka.id).find(o=>o.role===role).person_id,ix.roleRows.get(joachimusCzayka.id).find(o=>o.role===role).person_id);
const youngCyrillus=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1825-06-13'&&e.house_number_original==='104');
assert.equal(ix.roleRows.get(youngCyrillus.id).find(o=>o.role==='father').person_id,'4540866d-44a4-530b-85b5-9c4e1a66caf5');
assert.equal(ix.roleRows.get(youngCyrillus.id).find(o=>o.role==='mother').person_id,ix.roleRows.get(agripina.id).find(o=>o.role==='mother').person_id);
const aliasCopy=birthParallelRows.find(r=>r.page_locator==='Image 4409'&&r.row_locator==='left row 1');
assert(aliasCopy.exact_transcription.includes('vel Kowalik'));
assert.equal(ix.records.get(youngCyrillus.source_record_id).comparison_record_ids.length,1);
assert.equal(volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===youngCyrillus.source_record_id).date_normalized,'1825-06-13');
console.log('Czayka siblings, younger Udiak family, explicit Kowalik alias in parallel record, and baptism recovered from parallel register.');

const sameDaySeb=volume3events.filter(e=>e.event_type==='birth'&&e.date_normalized==='1825-12-30');
assert.equal(sameDaySeb.length,2);
for(const role of ['child','father','mother'])assert.equal(new Set(sameDaySeb.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,2);
const julianna=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1826-01-01'&&e.house_number_original==='73');
assert.equal(volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===julianna.source_record_id).date_normalized,'1826-01-03');
const julCopy=birthParallelRows.find(r=>r.page_locator==='Image 4412'&&r.row_locator==='right row 5');
assert(julCopy.exact_transcription.includes('baptism_literal: 1'));
console.log('Same-day Sebastianus namesakes remain distinct; January baptism conflict preserved; copy recovers missing June baptism.');

const fedekoAlias=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1826-07-09'&&e.house_number_original==='102');
const oldFedenko=museumBirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1819-09-20'&&e.house_number_original==='102');
for(const role of ['father','mother']) assert.equal(ix.roleRows.get(fedekoAlias.id).find(o=>o.role===role).person_id,ix.roleRows.get(oldFedenko.id).find(o=>o.role===role).person_id);
const lewChildren=volume3events.filter(e=>e.event_type==='birth'&&e.house_number_original==='150'&&['1825-09-03','1826-11-25'].includes(e.date_normalized));
assert.equal(lewChildren.length,2);
for(const role of ['child','father','mother'])assert.equal(new Set(lewChildren.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,role==='child'?2:1);
const septBaptism=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1826-08-31'&&e.house_number_original==='6');
assert.equal(volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===septBaptism.source_record_id).date_normalized,'1826-09-05');
console.log('Explicit Fedenko/Pinczak alias links 1819–1826 parents; named sons remain distinct; cross-month baptism confirmed.');

const petrusFedorBrother=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1827-07-09'&&e.house_number_original==='65');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(petrusFedorBrother.id).find(o=>o.role===role).person_id,ix.roleRows.get(fedor.id).find(o=>o.role===role).person_id);
const petrusBaptism=volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===petrusFedorBrother.source_record_id);
assert.equal(ix.roleRows.get(petrusBaptism.id).find(o=>o.role==='godfather').person_id,ix.roleRows.get(kozmaBaptism.id).find(o=>o.role==='godfather').person_id);
const explicitMidwives=d.relationships.filter(r=>r.predicate==='midwife_of');
const contextualMidwives=d.relationships.filter(r=>r.predicate==='possible_midwife_of');
assert.equal(explicitMidwives.length,667);assert(explicitMidwives.every(r=>r.status==='observed'));
assert.equal(contextualMidwives.length,110);assert(contextualMidwives.every(r=>r.status==='hypothesis'));
assert.equal(new Set([...explicitMidwives,...contextualMidwives].map(r=>r.subject_person_id)).size,30);
for(const e of volume3events.filter(e=>e.event_type==='baptism'))assert(!ix.roleRows.get(e.id).some(o=>['midwife','possible_midwife'].includes(o.role)));
const barbaraMidwifeBirth=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1827-12-17'&&e.house_number_original==='46');
const barbaraBaptism=volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===barbaraMidwifeBirth.source_record_id);
assert.notEqual(ix.roleRows.get(barbaraMidwifeBirth.id).find(o=>o.role==='midwife').person_id,ix.roleRows.get(barbaraBaptism.id).find(o=>o.role==='godmother').person_id);
const juliannaPriest=volume3events.find(e=>e.event_type==='baptism'&&e.date_normalized==='1827-05-13');
assert(ix.roleRows.get(juliannaPriest.id).some(o=>o.role==='baptizing_priest'));
console.log('Third Necypor sibling and repeated sponsor; source-attested midwife names with explicit/hypothesis roles, distinct from godparents; named priest confirmed.');

const catharinaTerszak=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1828-01-16'&&e.house_number_original==='99');
const mariaTerszak=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1824-09-04'&&e.house_number_original==='99');
for(const role of ['father','mother','godmother']){
 const a=role==='godmother'?volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===catharinaTerszak.source_record_id):catharinaTerszak;
 const b=role==='godmother'?volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===mariaTerszak.source_record_id):mariaTerszak;
 assert.equal(ix.roleRows.get(a.id).find(o=>o.role===role).person_id,ix.roleRows.get(b.id).find(o=>o.role===role).person_id);
}
const nonApproved=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1828-01-22'&&e.house_number_original==='142');
assert(ix.records.get(nonApproved.source_record_id).exact_transcription.includes('nie approbowana'));
assert(ix.roleRows.get(nonApproved.id).some(o=>o.role==='midwife'));
const longin1828=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1828-02-28'&&e.house_number_original==='89');
assert.equal(volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===longin1828.source_record_id).date_normalized,'1828-12-14');
console.log('Terszak sibling linkage with conflicting source dates; historical midwife approval annotation preserved; long baptism interval corroborated.');

const athanasius=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1828-05-14'&&e.house_number_original==='65');
const athRec=ix.records.get(athanasius.source_record_id);
assert(athRec.exact_transcription.includes('Athanasius'));
assert.equal(athRec.comparison_record_ids.length,1);
assert(ix.records.get(athRec.comparison_record_ids[0]).exact_transcription.includes('Anasthasia'));
const basiliusEarlier=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1822-11-05'&&e.house_number_original==='65');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(athanasius.id).find(o=>o.role===role).person_id,ix.roleRows.get(basiliusEarlier.id).find(o=>o.role===role).person_id);
assert.notEqual(ix.roleRows.get(athanasius.id).find(o=>o.role==='child').person_id,ix.roleRows.get(basiliusEarlier.id).find(o=>o.role==='child').person_id);
const lewJan1829=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1829-01-11'&&e.house_number_original==='44');
assert.equal(volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===lewJan1829.source_record_id).date_normalized,'1829-01-11');
console.log('Conflicting child name and sex retained in both registers; 1822–1828 sibling parents, and recovered 1829 baptism date verified.');

const mykola1829=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1829-12-18'&&e.house_number_original==='65');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(mykola1829.id).find(o=>o.role===role).person_id,ix.roleRows.get(fedor.id).find(o=>o.role===role).person_id);
const mykolaProfile=ix.profile(ix.roleRows.get(mykola1829.id).find(o=>o.role==='child').person_id);
assert(mykolaProfile.names.some(n=>n.name==='Nicolaus'&&n.verification==='observed'));
assert(mykolaProfile.names.some(n=>n.name==='Mykola'));
assert.notEqual(mykolaProfile.id,ix.roleRows.get(fedor.id).find(o=>o.role==='child').person_id);
const juneAnna=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1829-06-26'&&e.house_number_original==='11');
assert.equal(juneAnna.date_precision,'day');
assert(ix.roleRows.get(juneAnna.id).some(o=>o.name_as_written==='Anna'));
const mayNovNicholaus=volume3events.filter(e=>e.event_type==='birth'&&e.house_number_original==='17'&&['1829-05-19','1829-11-19'].includes(e.date_normalized));
assert.equal(mayNovNicholaus.length,2);
for(const role of ['child','father','mother'])assert.equal(new Set(mayNovNicholaus.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,role==='child'?2:1);
console.log('Fourth sibling in house 65, source-attested vernacular/Latin variants, recovered birth day, and unresolved repeated birth preserved.');

const sixFebruary=volume3events.filter(e=>e.event_type==='birth'&&e.date_normalized==='1830-02-28');
assert.equal(sixFebruary.length,6);
assert.equal(new Set(sixFebruary.map(e=>ix.roleRows.get(e.id).find(o=>o.role==='child').person_id)).size,6);
const cyrillus1831=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1831-06-20'&&e.house_number_original==='11');
assert(cyrillus1831);
assert(ix.roleRows.get(cyrillus1831.id).some(o=>o.role==='father'&&o.name_as_written==='Gregorius Baran'));
assert(ix.roleRows.get(cyrillus1831.id).some(o=>o.role==='mother'&&o.name_as_written==='Pellagia Hruszczakowa'));
const cyrillusBaptism=volume3events.find(e=>e.event_type==='baptism'&&e.source_record_id===cyrillus1831.source_record_id);
assert(ix.roleRows.get(cyrillusBaptism.id).some(o=>o.role==='godfather'&&o.name_as_written==='Demetrius Hruszczak'));
assert(ix.roleRows.get(cyrillusBaptism.id).some(o=>o.role==='godmother'&&o.name_as_written==='Maria Terszakowa'));
const evaGrandfather=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1830-02-28'&&e.house_number_original==='121');
const laterTerszak=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1831-05-05'&&e.house_number_original==='121');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(evaGrandfather.id).find(o=>o.role===role).person_id,ix.roleRows.get(laterTerszak.id).find(o=>o.role===role).person_id);
console.log('Six distinct births on one day, Baran paternal ancestor, and three-generation Terszak–Necypor family record verified.');

const cyrillusSource=ix.records.get(cyrillus1831.source_record_id);
assert.equal(cyrillusSource.comparison_record_ids.length,1);
const cc=ix.records.get(cyrillusSource.comparison_record_ids[0]);
assert.equal(cc.page_locator,'Image 4461');
assert.equal(cc.row_locator,'left row 5');
assert(cc.exact_transcription.includes('Gregorius Baran'));
assert.equal(birthParallelRows.filter(r=>Number(r.page_locator.split(' ').at(-1))>=4460&&Number(r.page_locator.split(' ').at(-1))<=4477).length,222);
const twoBenedictus=volume3events.filter(e=>e.event_type==='birth'&&e.date_normalized==='1832-03-26'&&['167','168'].includes(e.house_number_original));
assert.equal(twoBenedictus.length,2);
for(const role of ['child','father','mother'])assert.equal(new Set(twoBenedictus.flatMap(e=>ix.roleRows.get(e.id).filter(o=>o.role===role).map(o=>o.person_id))).size,2);
const bothDeceased=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1832-03-27'&&e.house_number_original==='67');
assert(ix.records.get(bothDeceased.source_record_id).notes.includes('ambo defuncti'));
const mainychChild=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1831-09-07'&&e.house_number_original==='6');
assert.equal(mainychChild.locality_normalized,'Mainych');
const praMidwife=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1832-03-26'&&e.house_number_original==='6');
assert(ix.roleRows.get(praMidwife.id).some(o=>o.role==='midwife'&&o.name_as_written==='Praxeda Bilinska'));
console.log('New 954 parallel register, Baran baptism corroboration, Mainych locality, deceased-parent annotation, and new midwife verified.');

const twoJoachim1832=volume3events.filter(e=>e.event_type==='birth'&&['1832-11-18','1832-11-26'].includes(e.date_normalized)&&['69','70'].includes(e.house_number_original));
assert.equal(twoJoachim1832.length,2);
assert.equal(new Set(twoJoachim1832.map(e=>ix.roleRows.get(e.id).find(o=>o.role==='father').person_id)).size,2);
const sameNameMother=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1832-10-11'&&e.house_number_original==='87');
assert.notEqual(ix.roleRows.get(sameNameMother.id).find(o=>o.role==='mother').person_id,ix.roleRows.get(sameNameMother.id).find(o=>o.role==='possible_midwife').person_id);
const maria1832=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1832-12-08'&&e.house_number_original==='39');
assert(ix.roleRows.get(maria1832.id).some(o=>o.role==='maternal_grandfather_reference'&&o.name_as_written.includes('Petri Tanczyn')));
assert(volume3events.filter(e=>e.event_type==='birth'&&['1832-07-30','1832-07-31','1832-08-04'].includes(e.date_normalized)).length>=3);
console.log('Complete 1832 births; distinct adjacent Necypor households, mother/midwife roles, explicit maternal grandfather, and three Elias namesakes verified.');

const marthaTerszak=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1833-07-18'&&e.house_number_original==='99');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(marthaTerszak.id).find(o=>o.role===role).person_id,ix.roleRows.get(catharinaTerszak.id).find(o=>o.role===role).person_id);
const priestDaughterBirths=volume3events.filter(e=>e.event_type==='birth'&&['1833-02-14','1833-11-01'].includes(e.date_normalized)&&['167','1'].includes(e.house_number_original));
const priestDaughter=volume3events.filter(e=>e.event_type==='baptism'&&priestDaughterBirths.some(b=>b.source_record_id===e.source_record_id));
assert.equal(priestDaughter.length,2);
assert.equal(new Set(priestDaughter.map(e=>ix.roleRows.get(e.id).find(o=>o.role==='godmother').person_id)).size,1);
const conflictGrandfather=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1833-03-19'&&e.house_number_original==='149');
assert(ix.roleRows.get(conflictGrandfather.id).some(o=>o.role==='maternal_grandfather_reference'&&o.name_as_written.includes('Alexii Necypor')));
const cfRec=ix.records.get(conflictGrandfather.source_record_id);
assert(cfRec.comparison_record_ids.length===1);
assert(ix.records.get(cfRec.comparison_record_ids[0]).fields.some(f=>f.field_key==='mother'&&f.value_as_written.includes('Joanis Pinczak')));
console.log('Terszak sibling, repeated priest daughter sponsors and conflicting grandfather identifications verified.');

const vol4rows=d.records.filter(r=>r.archive_ref==='Voloshcha school museum 2-24');
assert.equal(vol4rows.length,409);
const vol4events=d.events.filter(e=>vol4rows.some(r=>r.id===e.source_record_id));
assert.equal(vol4events.length,818);
assert.equal(vol4rows.filter(r=>r.comparison_record_ids.length===1).length,381);
assert.equal(volume3events.filter(e=>e.event_type==='birth').map(e=>e.date_normalized).sort().at(-1),'1834-05-09');
assert.equal(vol4events.filter(e=>e.event_type==='birth').map(e=>e.date_normalized).sort()[0],'1834-06-12');
const juliannaFedeka=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1834-06-22');
const demetriusPin=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1832-11-07'&&e.house_number_original==='102');
const f1=ix.roleRows.get(juliannaFedeka.id).find(o=>o.role==='father');
assert.equal(f1.person_id,ix.roleRows.get(demetriusPin.id).find(o=>o.role==='father').person_id);
assert(ix.find('Antonius Fedeka').some(p=>p.id===f1.person_id));
console.log('Complete third birth volume through May 1834, start fourth volume, same image spans both sources, and recte surname correction verified.');

const gapRows=d.records.filter(r=>r.page_locator==='Image 4472'&&r.record_type==='birth_and_baptism');
assert.equal(gapRows.length,14);
assert.equal(d.events.filter(e=>gapRows.some(r=>r.id===e.source_record_id)).length,28);
assert(gapRows.every(r=>r.archive_ref==='TsDIAL 201/4a/954 — Voloshcha births 1831–1835 parallel register'));
assert.equal(birthParallelRows.filter(r=>r.page_locator==='Image 4472').length,1);
const maria1835=vol4events.find(e=>e.id==='2f015489-0d76-5a51-8d97-308aef4f26c2');
assert(maria1835);assert.equal(maria1835.source_record_id,'33fc2758-5d5b-5d2a-b844-2bc2e09d55a4');
assert.equal(ix.roleRows.get(maria1835.id).find(o=>o.role==='child').person_id,'807039d0-ef1f-550c-8b55-c17b48bd36c2');
assert.equal(d.events.filter(e=>e.event_type==='birth'&&e.date_normalized==='1835-01-08'&&e.house_number_original==='57').length,1);
const maria1835record=ix.records.get(maria1835.source_record_id);
assert.equal(maria1835record.comparison_record_ids.length,1);assert.equal(ix.records.get(maria1835record.comparison_record_ids[0]).page_locator,'Image 4474');
assert(ix.records.get(maria1835record.comparison_record_ids[0]).fields.some(f=>f.field_key==='sex'&&f.value_as_written==='M'));
console.log('Fourteen births recovered from missing original leaves; mixed archival image, stable ancestor identities, and original/copy conflict verified.');

const augustBirth=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1835-08-05'&&e.house_number_original==='81');
const augustRecord=ix.records.get(augustBirth.source_record_id);
assert(augustRecord.comparison_record_ids.length===1);
assert(ix.records.get(augustRecord.comparison_record_ids[0]).fields.some(f=>f.field_key==='birth_literal'&&f.value_normalized==='1835-04-05'));
const xmasTwins=vol4events.filter(e=>e.event_type==='birth'&&e.date_normalized==='1835-12-23'&&e.house_number_original==='11');
assert.equal(xmasTwins.length,2);
assert.equal(new Set(xmasTwins.map(e=>ix.roleRows.get(e.id).find(o=>o.role==='child').person_id)).size,2);
for(const role of ['father','mother'])assert.equal(new Set(xmasTwins.map(e=>ix.roleRows.get(e.id).find(o=>o.role===role).person_id)).size,1);
assert(vol4rows.some(r=>r.page_locator==='PDF page 7'&&r.row_locator.includes('inserted')&&r.comparison_record_ids.length===0));
assert(vol4rows.some(r=>r.page_locator==='PDF page 9'&&r.row_locator.includes('inserted')&&r.comparison_record_ids.length===0));
console.log('1835 complete, certified copy omissions and incorrect month retained, marginal entries preserved, distinct Christmas twins verified.');

const first1836=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/954 — Voloshcha births 1836 parallel register');
assert.equal(first1836.length,57);
const xenia1836=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1836-01-14'&&e.house_number_original==='161');
assert(xenia1836);const xenia1836Record=ix.records.get(xenia1836.source_record_id);
assert.equal(xenia1836Record.comparison_record_ids.length,1);
assert(ix.records.get(xenia1836Record.comparison_record_ids[0]).fields.some(f=>f.field_key==='child'&&!f.value_as_written));
const h156=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1836-02-19'&&e.house_number_original==='156');
assert(h156);const h156Bap=vol4events.find(e=>e.source_record_id===h156.source_record_id&&e.event_type==='baptism');
assert.notEqual(ix.roleRows.get(h156.id).find(o=>o.role==='midwife').person_id,ix.roleRows.get(h156Bap.id).find(o=>o.role==='godmother').person_id);
console.log('Distinct 1836 parallel extract, blank copy name restored from original, and separate attendance and spiritual roles verified.');

const recoveredMaria=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1836-09-17'&&e.house_number_original==='2');
assert(recoveredMaria);
assert(vol4events.some(e=>e.source_record_id===recoveredMaria.source_record_id&&e.event_type==='baptism'&&e.date_normalized==='1836-09-17'));
assert(ix.records.get(recoveredMaria.source_record_id).fields.some(f=>f.field_key==='birth_literal'&&f.value_as_written.includes('illegible')));
const cirilusTerszak=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1836-06-21'&&e.house_number_original==='99');
const marthaTerszak1833=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1833-07-18'&&e.house_number_original==='99');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(cirilusTerszak.id).find(o=>o.role===role).person_id,ix.roleRows.get(marthaTerszak1833.id).find(o=>o.role===role).person_id);
const possiblyTwins=vol4events.filter(e=>e.event_type==='birth'&&e.date_normalized==='1837-01-28'&&e.house_number_original==='143');
assert.equal(possiblyTwins.length,2);assert.equal(new Set(possiblyTwins.map(e=>ix.roleRows.get(e.id).find(o=>o.role==='child').person_id)).size,2);
assert.equal(new Set(possiblyTwins.map(e=>ix.roleRows.get(e.id).find(o=>o.role==='mother').person_id)).size,1);
console.log('1836 certified birth extract complete, missing date recovered, Terszak siblings reconciled, distinct possible twins retained.');

const extract1837=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/954 — Voloshcha births 1837 parallel register');
assert.equal(extract1837.length,46);
const anna1837h57=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1837-04-20'&&e.house_number_original==='57');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(anna1837h57.id).find(o=>o.role===role).person_id,ix.roleRows.get(maria1835.id).find(o=>o.role===role).person_id);
const ewa1837h85=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1837-02-24'&&e.house_number_original==='85');
const joanes1836h85=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1836-01-16'&&e.house_number_original==='85');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(ewa1837h85.id).find(o=>o.role===role).person_id,ix.roleRows.get(joanes1836h85.id).find(o=>o.role===role).person_id);
const maria1837h178=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1837-04-30');
assert(vol4events.some(e=>e.event_type==='baptism'&&e.source_record_id===maria1837h178.source_record_id&&e.date_normalized==='1837-04-30'));
console.log('1837 extract distinguished, sibling parents and literal surname alias preserved; missing baptism day supplied by matching certified copy.');

const woytow1837=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1837-08-04'&&e.house_number_original==='66');
const familyWoytow=ix.roleRows.get(woytow1837.id);
const woytowRole=(role)=>familyWoytow.find(o=>o.role===role);
const grandNames=[['paternal_grandfather_reference','Simeonis Woytow','father_of','father'],['paternal_grandmother_reference','Mariae ex Pinczak','mother_of','father'],['maternal_grandfather_reference','Joannis Nyczypor','father_of','mother'],['maternal_grandmother_reference','Catharinae ex Wozniak','mother_of','mother']];
for(const [role,raw,predicate,parent] of grandNames){
 const o=woytowRole(role);assert.equal(o.name_as_written,raw);
 assert(d.relationships.some(r=>r.subject_person_id===o.person_id&&r.predicate===predicate&&r.object_person_id===woytowRole(parent).person_id&&r.record_id===woytow1837.source_record_id));
}
assert.equal(new Set(grandNames.map(([role])=>woytowRole(role).person_id)).size,4);
const woytow1809=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1809-07-22'&&e.house_number_original==='66');
assert.equal(woytowRole('father').person_id,ix.roleRows.get(woytow1809.id).find(o=>o.role==='child').person_id);
const gregorius1813=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1813-05-01'&&e.house_number_original==='102');
const praxeda1837=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1837-08-25'&&e.house_number_original==='102');
assert.equal(ix.roleRows.get(praxeda1837.id).find(o=>o.role==='father').person_id,ix.roleRows.get(gregorius1813.id).find(o=>o.role==='child').person_id);
assert(!ix.roleRows.get(praxeda1837.id).some(o=>o.role==='maternal_grandmother_reference'));
assert.equal(vol4rows.filter(r=>r.page_locator==='PDF page 16'&&r.row_locator==='left row 5').length,0);
assert.equal(extract1837.filter(r=>r.page_locator==='Image 4513'&&r.row_locator==='left row 4').length,0);
console.log('Four explicit grandparents, two parent birth identities, missing grandmother, crossed duplicate exclusion, and certified baptism recovery verified.');

const extract1838=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/954 — Voloshcha births 1838 parallel register');
assert.equal(extract1838.length,45);
const dateConflict1838=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1838-01-22'&&e.house_number_original==='172');
assert(ix.records.get(ix.records.get(dateConflict1838.source_record_id).comparison_record_ids[0]).fields.some(f=>f.field_key==='birth_literal'&&f.value_normalized==='1838-01-20'));
const jaryna1838=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1838-05-05'&&e.house_number_original==='39');
const maria1832h39=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1832-12-08'&&e.house_number_original==='39');
assert(ix.roleRows.get(jaryna1838.id).some(o=>o.role==='paternal_grandfather_reference'&&o.name_as_written==='Michaelis'));
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(jaryna1838.id).find(o=>o.role===role).person_id,ix.roleRows.get(maria1832h39.id).find(o=>o.role===role).person_id);
console.log('1838 original/copy date discrepancy and Ilko/Elias household identity verified.');

const h59John1838=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1838-10-11'&&e.house_number_original==='59');
const h59Xenia1834=volume3events.find(e=>e.event_type==='birth'&&e.date_normalized==='1834-02-07'&&e.house_number_original==='59');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(h59John1838.id).find(o=>o.role===role).person_id,ix.roleRows.get(h59Xenia1834.id).find(o=>o.role===role).person_id);
assert(ix.roleRows.get(h59John1838.id).some(o=>o.role==='paternal_grandfather_reference'&&o.name_as_written==='Iwas Hruszczak'));
assert(ix.roleRows.get(h59John1838.id).some(o=>o.role==='maternal_grandfather_reference'&&o.name_as_written==='Theodori Terszak'));
const lateAndreas=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1838-12-02'&&e.house_number_original==='2');
assert.equal(ix.records.get(lateAndreas.source_record_id).comparison_record_ids.length,0);
const january1839=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1839-01-13'&&e.house_number_original==='108');
assert(ix.roleRows.get(january1839.id).some(o=>o.role==='paternal_grandmother_reference'&&o.name_as_written==='Anastasia Pataniukowey'));
assert(ix.roleRows.get(january1839.id).some(o=>o.role==='maternal_grandfather_reference'&&o.name_as_written==='Tymotheus Woytowicz'));
console.log('1838 complete: explicitly named grandfathers at h59, original-only December birth, and 1839 rollover verified.');

const extract1839=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/954 — Voloshcha births 1839 parallel register');
assert.equal(extract1839.length,51);
const maria1839h65=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1839-02-11'&&e.house_number_original==='65');
const stefan1837h65=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1837-01-08'&&e.house_number_original==='65');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(maria1839h65.id).find(o=>o.role===role).person_id,ix.roleRows.get(stefan1837h65.id).find(o=>o.role===role).person_id);
assert.notEqual(ix.roleRows.get(maria1839h65.id).find(o=>o.role==='father').person_id,ix.roleRows.get(fedor.id).find(o=>o.role==='father').person_id);
assert(ix.roleRows.get(maria1839h65.id).some(o=>o.role==='paternal_grandmother_reference'&&o.name_as_written==='Justyna Hudymowa'));
const nicolaus1839h81=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1839-05-17'&&e.house_number_original==='81');
const andreas1834h81=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1834-12-11'&&e.house_number_original==='81');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(nicolaus1839h81.id).find(o=>o.role===role).person_id,ix.roleRows.get(andreas1834h81.id).find(o=>o.role===role).person_id);
assert(ix.roleRows.get(nicolaus1839h81.id).some(o=>o.role==='paternal_grandfather_reference'&&o.name_as_written==='Jeremiae Necypor'));
assert(ix.roleRows.get(nicolaus1839h81.id).some(o=>o.role==='maternal_grandmother_reference'&&o.name_as_written==='Maria Wozniak'));
assert(ix.records.get(ix.records.get(nicolaus1839h81.source_record_id).comparison_record_ids[0]).fields.some(f=>f.field_key==='father'&&f.value_as_written.includes('Joanis')));
console.log('1839 grandparent evidence, h65 distinct fathers, and h81 original/copy grandfather conflict verified.');

const magdalena1839=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1839-09-03'&&e.house_number_original==='57');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(magdalena1839.id).find(o=>o.role===role).person_id,ix.roleRows.get(maria1835.id).find(o=>o.role===role).person_id);
assert.equal(ix.roleRows.get(magdalena1839.id).find(o=>o.role==='father').person_id,'93049d40-714d-5cdf-b9c5-d2d614455b6c');
const pantelemon1813=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1813-11-23'&&e.house_number_original==='57');
assert.equal(ix.roleRows.get(pantelemon1813.id).find(o=>o.role==='child').person_id,'93049d40-714d-5cdf-b9c5-d2d614455b6c');
for(const role of ['maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(ix.roleRows.get(magdalena1839.id).find(o=>o.role===role).person_id,ix.roleRows.get(nicolaus1839h81.id).find(o=>o.role===role).person_id);
const joanes1839h81=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1839-06-24'&&e.house_number_original==='81');
for(const role of ['paternal_grandfather_reference','paternal_grandmother_reference'])assert.equal(ix.roleRows.get(joanes1839h81.id).find(o=>o.role===role).person_id,ix.roleRows.get(nicolaus1839h81.id).find(o=>o.role===role).person_id);
assert.notEqual(ix.roleRows.get(joanes1839h81.id).find(o=>o.role==='father').person_id,ix.roleRows.get(nicolaus1839h81.id).find(o=>o.role==='father').person_id);
const basilius1803=d.events.find(e=>e.event_type==='baptism'&&e.date_normalized==='1803-03-19'&&ix.roleRows.get(e.id)?.some(o=>o.role==='child'&&o.name_as_written==='Basilius'));
assert.equal(ix.roleRows.get(basilius1803.id).find(o=>o.role==='child').person_id,ix.roleRows.get(nicolaus1839h81.id).find(o=>o.role==='father').person_id);
console.log('Reconciled direct ancestor baptism in 1813 and 1839, and Pinczak/Czayka/Necypor family links; two h81 brothers distinct.');

const paraxeda1839=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1839-11-06'&&e.house_number_original==='99');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(paraxeda1839.id).find(o=>o.role===role).person_id,ix.roleRows.get(cirilusTerszak.id).find(o=>o.role===role).person_id);
assert(ix.roleRows.get(paraxeda1839.id).some(o=>o.role==='child'&&o.name_as_written==='Paraxeda'));
assert(ix.records.get(ix.records.get(paraxeda1839.source_record_id).comparison_record_ids[0]).fields.some(f=>f.field_key==='child'&&f.value_as_written==='Praxeda'));
const maria1839h11=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1839-01-30'&&e.house_number_original==='11');
const maria1839h17=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1839-01-27'&&e.house_number_original==='17');
for(const [a,b] of [['paternal_grandfather_reference','maternal_grandfather_reference'],['paternal_grandmother_reference','maternal_grandmother_reference']]){
 assert.equal(ix.roleRows.get(paraxeda1839.id).find(o=>o.role===a).person_id,ix.roleRows.get(maria1839h11.id).find(o=>o.role===b).person_id);
 assert.equal(ix.roleRows.get(maria1839h17.id).find(o=>o.role===b).person_id,ix.roleRows.get(maria1839h11.id).find(o=>o.role===b).person_id);
}
const joanes1839h68=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1839-09-29'&&e.house_number_original==='68');
assert.notEqual(ix.roleRows.get(joanes1839h68.id).find(o=>o.role==='father').person_id,ix.roleRows.get(nicolaus1839h81.id).find(o=>o.role==='father').person_id);
assert(extract1839.filter(r=>r.page_locator==='Image 4529'&&['right row 1','right row 2','right row 3'].includes(r.row_locator)).length===0);
console.log('1839 complete; exact Paraxeda/Praxeda discrepancy, three Terszak siblings, distinct h68 and h81, and excluded crossed rows verified.');

const extract1840=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/954 — Voloshcha births 1840 parallel register');
assert.equal(extract1840.length,54);
const andreas1840h3=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-01-19'&&e.house_number_original==='3');
const marya1838h3=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1838-08-29'&&e.house_number_original==='3');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(andreas1840h3.id).find(o=>o.role===role).person_id,ix.roleRows.get(marya1838h3.id).find(o=>o.role===role).person_id);
const catharina1840=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-01-27'&&e.house_number_original==='110');
assert(ix.records.get(ix.records.get(catharina1840.source_record_id).comparison_record_ids[0]).fields.some(f=>f.field_key==='house'&&f.value_as_written==='109'));
const trofym1840=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-02-12'&&e.house_number_original==='10');
assert(ix.records.get(trofym1840.source_record_id).fields.some(f=>f.field_key==='locality_literal'&&f.value_as_written==='Maynicz'));
const gregorius1840h6=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-02-22'&&e.house_number_original==='6');
const alexius1840h6=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-03-23'&&e.house_number_original==='6');
for(const role of ['paternal_grandfather_reference','paternal_grandmother_reference'])assert.equal(ix.roleRows.get(gregorius1840h6.id).find(o=>o.role===role).person_id,ix.roleRows.get(alexius1840h6.id).find(o=>o.role===role).person_id);
assert.notEqual(ix.roleRows.get(gregorius1840h6.id).find(o=>o.role==='father').person_id,ix.roleRows.get(alexius1840h6.id).find(o=>o.role==='father').person_id);
console.log('1840 original house correction, Mainych locality, repeated Gwozdiak parents, and distinct Melko brothers verified.');
const anna1840h23=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-07-03'&&e.house_number_original==='23');
for(const role of ['maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(ix.roleRows.get(anna1840h23.id).find(o=>o.role===role).person_id,ix.roleRows.get(magdalena1839.id).find(o=>o.role===role).person_id);
assert.notEqual(ix.roleRows.get(anna1840h23.id).find(o=>o.role==='mother').person_id,ix.roleRows.get(magdalena1839.id).find(o=>o.role==='mother').person_id);
const joannes1840h77=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-05-28'&&e.house_number_original==='77');
assert(ix.roleRows.get(joannes1840h77.id).some(o=>o.role==='child'&&o.name_as_written==='Joannes'));
assert(ix.records.get(ix.records.get(joannes1840h77.source_record_id).comparison_record_ids[0]).fields.some(f=>f.field_key==='child'&&f.value_as_written==='Nicolaus'));
const march1840h77=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-03-29'&&e.house_number_original==='77');
for(const role of ['paternal_grandfather_reference','paternal_grandmother_reference'])assert.equal(ix.roleRows.get(joannes1840h77.id).find(o=>o.role===role).person_id,ix.roleRows.get(march1840h77.id).find(o=>o.role===role).person_id);
assert.notEqual(ix.roleRows.get(joannes1840h77.id).find(o=>o.role==='father').person_id,ix.roleRows.get(march1840h77.id).find(o=>o.role==='father').person_id);
console.log('Third Czayka sister documented, h77 brothers remain distinct, and copy child-name discrepancy preserved.');

const gap1840=extract1840.filter(r=>r.record_type==='birth_and_baptism');
assert.equal(gap1840.length,6);
assert.equal(d.events.filter(e=>gap1840.some(r=>r.id===e.source_record_id)).length,12);
assert.equal(extract1840.filter(r=>r.page_locator==='Image 4541').length,9);
assert.equal(extract1840.filter(r=>r.page_locator==='Image 4542').length,8);
assert.equal(extract1840.filter(r=>r.page_locator==='Image 4544').length,0);
const martha1840Child=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-12-19'&&e.house_number_original==='172');
for(const role of ['maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(ix.roleRows.get(martha1840Child.id).find(o=>o.role===role).person_id,ix.roleRows.get(march1840h77.id).find(o=>o.role===role.replace('maternal','paternal')).person_id);
const gap161=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-11-22'&&e.house_number_original==='161');
const oct161=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-10-04'&&e.house_number_original==='161');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(gap161.id).find(o=>o.role===role).person_id,ix.roleRows.get(oct161.id).find(o=>o.role===('paternal_grand'+role+'_reference')).person_id);
const michael1840h114=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-10-30'&&e.house_number_original==='114');
assert(!ix.roleRows.get(michael1840h114.id).some(o=>o.role==='father'));
assert(ix.records.get(michael1840h114.source_record_id).fields.some(f=>f.field_key==='legitimacy'&&f.value_as_written==='Illegitimi'));
assert(vol4events.some(e=>e.event_type==='birth'&&e.date_normalized==='1841-01-02'&&e.house_number_original==='164'));
console.log('Six recovered November births, mixed source pages, missing father, h77 third sibling, and 1841 rollover verified.');
const extract1841=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/954 — Voloshcha births 1841–1842 parallel register');
assert.equal(extract1841.length,101);
const theodorus1841h63=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1841-02-24'&&e.house_number_original==='63');
for(const role of ['maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(ix.roleRows.get(theodorus1841h63.id).find(o=>o.role===role).person_id,ix.roleRows.get(nicolaus1839h81.id).find(o=>o.role===role.replace('maternal','paternal')).person_id);
const longin1841=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1841-03-26'&&e.house_number_original==='23');
assert(!ix.roleRows.get(longin1841.id).some(o=>o.role==='father'));
for(const role of ['maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(ix.roleRows.get(longin1841.id).find(o=>o.role===role).person_id,ix.roleRows.get(anna1840h23.id).find(o=>o.role===role.replace('maternal','paternal')).person_id);
console.log('1841–1842 distinct parallel volume, documented siblings and missing father verified.');
const reginaCzayka1841=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1841-08-02'&&e.house_number_original==='26');
const eliasCzayka1841=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1841-09-23'&&e.house_number_original==='39');
for(const role of ['maternal_grandfather_reference','maternal_grandmother_reference']){
 assert.equal(ix.roleRows.get(reginaCzayka1841.id).find(o=>o.role===role).person_id,ix.roleRows.get(magdalena1839.id).find(o=>o.role===role).person_id);
 assert.equal(ix.roleRows.get(eliasCzayka1841.id).find(o=>o.role===role.replace('maternal','paternal')).person_id,ix.roleRows.get(magdalena1839.id).find(o=>o.role===role).person_id);
}
const annaNecypor1841=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1841-11-08'&&e.house_number_original==='148');
for(const role of ['maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(ix.roleRows.get(annaNecypor1841.id).find(o=>o.role===role).person_id,ix.roleRows.get(theodorus1841h63.id).find(o=>o.role===role).person_id);
const demetrius1841h65=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1841-10-26'&&e.house_number_original==='65');
assert(ix.roleRows.get(demetrius1841h65.id).some(o=>o.role==='paternal_grandmother_reference'&&o.name_as_written==='Anna Stebelska'));
assert.notEqual(ix.roleRows.get(demetrius1841h65.id).find(o=>o.role==='paternal_grandmother_reference').person_id,ix.roleRows.get(maria1839h65.id).find(o=>o.role==='paternal_grandmother_reference').person_id);
console.log('Fourth Czayka sister and brother, fourth Necypor sibling, and unresolved h65 grandmother discrepancy verified.');

const anna1841h23=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1841-12-07'&&e.house_number_original==='23');
assert(anna1841h23);
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(anna1841h23.id).find(o=>o.role===role).person_id,ix.roleRows.get(anna1840h23.id).find(o=>o.role===role).person_id);
const dec161=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1841-12-20'&&e.house_number_original==='161');
assert(dec161);
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(dec161.id).find(o=>o.role===role).person_id,ix.roleRows.get(oct161.id).find(o=>o.role===role).person_id);
assert(vol4events.some(e=>e.event_type==='birth'&&e.date_normalized==='1842-01-13'&&e.house_number_original==='24'));
console.log('1841 ending, first 1842 births, recurring couples and house observations verified.');

assert.equal(extract1841.filter(r=>r.record_type==='birth_and_baptism').length,37);
assert.equal(vol4events.filter(e=>e.event_type==='birth').map(e=>e.date_normalized).sort().at(-1),'1842-03-29');
const late1842=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1842-12-28'&&e.house_number_original==='87');
assert(late1842);
const alexius1842=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1842-03-29'&&e.house_number_original==='57');
for(const role of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(ix.roleRows.get(alexius1842.id).find(o=>o.role===role).person_id,ix.roleRows.get(magdalena1839.id).find(o=>o.role===role).person_id);
const h49andreas=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1842-03-01'&&e.house_number_original==='49');
const h114stephanus=vol4events.find(e=>e.event_type==='birth'&&e.source_record_id===vol4rows.find(r=>r.page_locator==='PDF page 36'&&r.row_locator==='left row 3').id);
assert(h49andreas&&h114stephanus);
for(const r of ["grandfather","grandmother"]){ const a=ix.roleRows.get(h49andreas.id).find(o=>o.role==="maternal_"+r+"_reference").person_id;assert.equal(a,ix.roleRows.get(h114stephanus.id).find(o=>o.role==="paternal_"+r+"_reference").person_id);assert.notEqual(a,ix.roleRows.get(h114stephanus.id).find(o=>o.role==="maternal_"+r+"_reference").person_id); }
const h68joannes=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1842-02-08'&&e.house_number_original==='68');
const h75child=vol4events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-02-07'&&e.house_number_original==='75');
for(const role of ['paternal_grandfather_reference','paternal_grandmother_reference'])assert.equal(ix.roleRows.get(h68joannes.id).find(o=>o.role===role).person_id,ix.roleRows.get(h75child.id).find(o=>o.role===role).person_id);
assert.notEqual(ix.roleRows.get(h68joannes.id).find(o=>o.role==='father').person_id,ix.roleRows.get(h75child.id).find(o=>o.role==='father').person_id);
console.log('Complete volume IV, 37 later archival-only births through 1842, Pinczak direct family, and h68/h75 Necypor brothers verified.');

const restoredOriginals=parallelRows.filter(r=>r.archive_ref==='Voloshcha school museum 2-18'&&Array.from({length:14},(_,i)=>'PDF page '+(32+i)).includes(r.page_locator));
assert.equal(restoredOriginals.length,245);
for(const e of d.events.filter(e=>e.event_type==='death'&&['1811','1812','1813','1814','1815','1816','1817','1818','1819','1820'].includes(e.date_normalized.slice(0,4))))assert(d.record_equivalence.some(x=>x.original_record_id===e.source_record_id&&restoredOriginals.some(r=>r.id===x.comparison_record_id)));
assert(restoredOriginals.every(r=>d.record_equivalence.some(x=>x.comparison_record_id===r.id&&x.relationship==='parallel_register_entry')));
const mariaAndrei=restoredOriginals.find(r=>r.page_locator==='PDF page 32'&&r.row_locator==='right row 1');
assert(mariaAndrei.exact_transcription.includes('Maria Andrei Necypor uxor'));
const mariaCopy=d.record_equivalence.find(x=>x.comparison_record_id===mariaAndrei.id).original_record_id;
const mariaDeath=d.events.find(e=>e.source_record_id===mariaCopy&&e.event_type==='death');
const namedHusband=ix.roleRows.get(mariaDeath.id).find(o=>o.source_record_id===mariaAndrei.id&&o.role==='spouse');
assert(namedHusband&&namedHusband.name_as_written==='Andrei Necypor');
assert.equal(namedHusband.person_id,ix.roleRows.get(mariaDeath.id).find(o=>o.source_record_id===mariaCopy&&o.role==='spouse').person_id);
const conflictingTatiana=restoredOriginals.find(r=>r.page_locator==='PDF page 32'&&r.row_locator==='left row 4');
assert(conflictingTatiana.exact_transcription.includes('Tatianna Stecyszyn'));
assert(ix.records.get(d.record_equivalence.find(x=>x.comparison_record_id===conflictingTatiana.id).original_record_id).exact_transcription.includes('Julianna Nyczypor'));
console.log('Original death pages 32–45 preserved with 245 source citations, no duplicate events, original husband name recovered, and irreconcilable name conflict retained.');

const mariaTerszak1816=ix.profile('7eea86fc-7a99-5035-b8fd-2a30191164d1');
assert(mariaTerszak1816.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1816-07-25'));
assert(mariaTerszak1816.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1817-04-12'));
assert.equal(ix.profile('2a3cb82b-5ba0-52ce-998d-97aaca28123a').id,mariaTerszak1816.id);
const mariaTerszakOriginal=restoredOriginals.find(r=>r.page_locator==='PDF page 39'&&r.row_locator==='left row 8');
assert(mariaTerszakOriginal.exact_transcription.includes('house: 94'));
assert(mariaTerszakOriginal.exact_transcription.includes('Maria filia Zacharij Terszak'));
console.log('Original death page 39 correction links Maria Terszak birth and death with contextual citation.');
const page45deaths=d.records.filter(r=>r.archive_ref==='Voloshcha school museum 2-18'&&r.page_locator==='PDF page 45');
assert.equal(page45deaths.length,14);
assert.equal(page45deaths.filter(r=>r.record_type==='death').length,9);
assert.equal(page45deaths.filter(r=>r.record_type==='death_parallel').length,5);
for (const [id,birth,death] of [
 ['555f11e2-c9b8-5e20-a730-4cd6ab1f9400','1813-01-26','1818-12-06'],
 ['16a3d9f9-f75e-5fb5-a331-842d44e2ea75','1821-05-05','1821-06-15'],
 ['29101ebe-75a0-5461-b54d-badd8fa3cf50','1820-09-24','1821-03-30'],
 ['54d27cee-b592-5122-bbbd-81b2b4f009b2','1821-01-29','1821-03-30'],
 ['97ea4271-70e8-5073-b003-0094ac6072e0','1796-07-31','1821-06-03']
]){
 const profile=ix.profile(id);
 assert(profile.timeline.some(e=>e.event_type==='birth'&&e.date_normalized===birth));
 assert(profile.timeline.some(e=>e.event_type==='death'&&e.date_normalized===death));
}
const helenaKaspis=ix.profile('f988cb34-a27e-5a25-b999-35b626b4db95');
assert(helenaKaspis.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1821-05-05'));
assert(helenaKaspis.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1821-05-05'));
const romanKaspis=ix.profile('96048a5b-1868-57ab-901e-0f840912267c');
assert(romanKaspis.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1821-05-05'&&e.role==='spouse'));
assert(romanKaspis.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1821-06-15'&&e.role==='father'));
console.log('Mixed original/comparison death page complete; five infant/adult birth–death reconciliations and same-day maternal death documented.');
const orig1821to23=d.records.filter(r=>r.archive_ref==='Voloshcha school museum 2-18'&&['PDF page 46','PDF page 47','PDF page 48'].includes(r.page_locator));
assert.equal(orig1821to23.length,46);
assert(orig1821to23.every(r=>r.record_type==='death'));
for(const [id,birth,death] of [
 ['ee5b8262-1f4e-5bfe-8f6b-cdf939bb5d9c','1821-06-02','1821-07-17'],
 ['1355c41c-9c4d-5585-9008-e69579338ea5','1822-05-21','1823-01-08'],
 ['1ecfb8b0-3801-52d4-8f48-be88fa3579bd','1819-12-25','1821-08-15'],
 ['32ab4111-3b5d-5e67-92dc-f179cb7ed2cb','1821-08-01','1821-09-22'],
 ['2ec5b081-77e1-578b-8cb5-c468d18f9ef2','1813-11-20','1822-07-16'],
 ['4c63939c-f856-57f1-8103-f20de0f53c63','1821-07-02','1823-04-05'],
 ['d55eb447-e99b-5568-8f99-37baf0d134b7','1821-03-18','1823-05-26']
]){
 const p=ix.profile(id);
 assert(p.timeline.some(e=>e.event_type==='birth'&&e.date_normalized===birth));
 assert(p.timeline.some(e=>e.event_type==='death'&&e.date_normalized===death));
}
assert.notEqual(ix.profile('32ab4111-3b5d-5e67-92dc-f179cb7ed2cb').id,ix.profile('f5b57c91-c1e4-5cde-accb-672ee1d8ee25').id);
assert.notEqual(ix.profile('d55eb447-e99b-5568-8f99-37baf0d134b7').id,ix.profile('1ba6752b-772c-5bf7-b430-7256c410e87c').id);
const firstWifeLew=ix.profile('ad7744e3-a67e-5334-a8e8-8e1dbe4e4048');
assert(firstWifeLew.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1821-11-15'));
assert.equal(ix.profile('986e8482-5877-56ff-a88f-55bd93702271').id,'c0b4b52e-6120-5d1f-a301-8845ea8266a7');
assert.equal(ix.profile('9f5d3ed1-2ed0-5461-a1ca-8f4b2954405d').id,'dd550f42-5884-5b19-b898-30edf9fcbde2');
const tym=ix.profile('e86a5acb-24ce-55ba-95ff-e74c8794e9c4');
assert(tym.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1822-10-03'&&e.role==='spouse'));
assert(tym.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1834-11-10'&&e.role==='father'));
console.log('Complete 1821–1823 original death rows, child identities and twins, two documented first-wife deaths and later families verified.');
const newDeath1823to25=d.records.filter(r=>r.archive_ref==='Voloshcha school museum 2-18'&&['PDF page 49','PDF page 50','PDF page 51'].includes(r.page_locator));
assert.equal(newDeath1823to25.length,48);
const firstMaria70=ix.profile('eb449ae1-c9dd-51e4-9be2-d4b47af32934');
const secondMaria70=ix.profile('5dcf8f63-9675-5fe6-aa83-fd3d27b6a1eb');
assert(firstMaria70.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1807-12-06'&&e.role==='mother'));
assert(firstMaria70.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1808-04-15'));
assert(!firstMaria70.timeline.some(e=>e.event_type==='birth'&&e.date_normalized>'1808-04-15'&&e.role==='mother'));
assert(secondMaria70.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1808-06-12'));
assert(secondMaria70.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1811-02-23'&&e.role==='mother'));
assert(secondMaria70.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1819-11-02'&&e.role==='mother'));
assert(secondMaria70.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1825-07-27'));
assert.equal(ix.profile('71725027-8e40-54cb-ac21-50119e291c7d').id,secondMaria70.id);
assert.notEqual(firstMaria70.id,secondMaria70.id);
const annaLanowy=ix.profile('2a314deb-132a-5569-9daf-26425138456a');
assert(annaLanowy.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1824-02-06'));
const maxLanowy=ix.profile('088c9e11-08f4-5b72-a083-638d4f687b0a');
assert(maxLanowy.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1821-08-26'));
assert(maxLanowy.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1824-02-08'));
const pantelemon87=ix.profile('04734037-8834-5fea-9bab-c24e40befcb6');
assert(pantelemon87.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1816-11-16'));
assert(pantelemon87.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1840-11-25'&&e.role==='father'));
assert.equal(ix.profile('d971a740-bbff-5d25-a1b0-f0853350a3e0').id,pantelemon87.id);
console.log('Two successive Maria wives distinguished with original marriage and death evidence; stable redirects, mother–son deaths and adult birth identities verified.');
const lastOrigDeath=d.records.filter(r=>r.archive_ref==='Voloshcha school museum 2-18'&&['PDF page 52','PDF page 53','PDF page 54'].includes(r.page_locator));
assert.equal(lastOrigDeath.length,36);
const childMichael68=ix.profile('27e845a2-b49e-5abc-8510-d2a8bca8b4f9');
assert(childMichael68.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1823-11-16'));
assert(childMichael68.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1826-11-16'));
const regina72=ix.profile('7169b13a-cd6f-56d6-ade0-c54940e0c58a');
assert(regina72.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1826-11-05'));
assert.notEqual(regina72.id,ix.profile('f9e83aa9-2ba5-5892-9da1-cdde169f7bb0').id);
const melania72=ix.profile('f777accf-310a-57fd-b362-3b448ae773da');
assert(melania72.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1826-02-08'));
assert(melania72.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1826-10-27'));
const josaphat33=ix.profile('05754b89-7b59-5542-ac9f-c129c968d4ff');
assert(josaphat33.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1826-12-30'&&e.role==='deceased'));
assert(josaphat33.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1827-02-15'&&e.role==='father'));
console.log('Final original death entries, exact birth–death matches, sibling separation and source-discrepancy corroboration verified.');

const newDeathCopy=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/953 — Voloshcha deaths 1821–1830');
const newCertified=newDeathCopy.filter(r=>r.record_type==='death_copy');
assert.equal(newCertified.length,139);
assert.equal(new Set(d.record_equivalence.filter(x=>newCertified.some(r=>r.id===x.comparison_record_id)&&x.relationship==='certified_copy_of').map(x=>x.original_record_id)).size,139);
assert.equal(newDeathCopy.filter(r=>r.page_locator==='Image 4437').length,16);
const newPrimaryDeaths=newDeathCopy.filter(r=>r.record_type==='death');
assert.equal(newPrimaryDeaths.length,155);
assert.equal(d.events.filter(e=>newPrimaryDeaths.some(r=>r.id===e.source_record_id)&&e.event_type==='death').length,155);
for (const [id,birth,death] of [
 ['61a7b7a1-857e-510d-ac7c-e7347def2016','1824-03-11','1824-10-05'],
 ['2da8fd80-1a60-5cd9-9006-d0d51e8c0e98','1826-02-21','1827-06-08'],
 ['d4e21555-7709-516c-83d0-cf5f51af8909','1827-05-20','1827-06-15'],
 ['d02c90be-6944-5c5a-9c35-2adbdedf27f0','1822-12-22','1827-07-04'],
 ['5ec39044-0c3c-5ca7-beb7-1cd1fe23fdf5','1821-12-08','1827-07-13'],
 ['f8570d74-2324-565f-b02f-f627256115ac','1826-10-22','1827-08-01'],
 ['4e9a0bfe-6dda-58f3-b94a-0fcb7f2fe3bb','1820-09-12','1827-08-08'],
 ['9826a449-4079-592c-8f4c-40e20e688354','1826-07-06','1827-08-14']
]) {
 const profile=ix.profile(id);
 assert(profile.timeline.some(e=>e.event_type==='birth'&&e.date_normalized===birth&&e.role==='child'));
 assert(profile.timeline.some(e=>e.event_type==='death'&&e.date_normalized===death&&e.role==='deceased'));
}
const eva184=ix.profile('da77d5d4-4ea5-597d-b91e-5adda05cbf88');
assert(eva184.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1825-04-02'&&e.role==='mother'));
assert(eva184.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1826-09-02'&&e.role==='deceased'));
console.log('Certified 1821–1827 copies separated from primary surviving evidence; mixed page and eight child life histories verified.');
const h68Anna=ix.profile('ccd97e43-0ead-592b-863b-da24c7f6154d'),h68Alexius=ix.profile('c76b42ab-e3d1-5e53-adb5-5d3e5a0778e9');
assert(h68Anna.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1827-12-06'&&e.role==='deceased'));
assert(h68Alexius.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1828-01-31'&&e.role==='deceased'));
assert.equal(ix.profile('956afd67-8224-5146-97b2-36dc11c4742e').id,h68Anna.id);
const h77Hryc=ix.profile('d381db6c-2f77-5b4f-b089-527c91f8d537');
assert(h77Hryc.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1828-02-09'&&e.role==='deceased'));
assert(h77Hryc.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1798-11-13'&&e.role==='father'));
const h77Michael=ix.profile('955d3e1d-4576-5343-8dc4-bf23f5d83cee');
assert(h77Michael.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1798-11-13'&&e.role==='child'));
assert(h77Michael.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1840-05-28'&&e.role==='father'));
const h68Eva=ix.profile('dedd1c92-2c15-54b0-a1e1-765fa426b4d1');
assert(h68Eva.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1827-11-11'));
const h45Joannes=ix.profile('49e6b280-f501-5b89-bb4e-1a1289992a0e');
assert(h45Joannes.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1827-09-08'));
assert.notEqual(h45Joannes.id,ix.profile('dc985eaa-5aba-521c-9f76-d6e4e778a096').id);
console.log('Households 68 and 77 across generations, scarlet fever deaths and separate same-name children verified.');
const h65Petrus=ix.profile('b0a79414-1e4a-5e88-b6aa-5d2157568bd5');
assert(h65Petrus.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1827-07-09'));
assert(h65Petrus.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1830-03-13'));
assert(h65Petrus.timeline.some(e=>e.event_type==='death'&&e.record.exact_transcription.includes('3 3/4')));
const priestSon=ix.profile('530e2627-b663-558c-9561-45a200fd6afb');
assert(priestSon.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1824-03-24'));
assert(priestSon.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1829-07-30'));
assert(newPrimaryDeaths.some(r=>r.page_locator==='Image 4449'&&r.row_locator==='left row 1'));
assert.equal(newDeathCopy.length,294);
assert(!newDeathCopy.some(r=>['Image 4438','Image 4444','Image 4450'].includes(r.page_locator)));
console.log('Complete 1821–1830 certified death volume, excluded refilms, priest’s son and Petrus Necypor verified.');
