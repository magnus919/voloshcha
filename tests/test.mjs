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
assert(houses.every(h=>h.number_literal==='65'));
for(const h of ix.houseIndex()){assert.equal(h.record_count,new Set(d.house_observations.filter(o=>o.designation_id===h.id).map(o=>o.record_id)).size);assert(h.record_count>0)}
assert.equal(ix.houseIndex().length,new Set(d.house_observations.map(o=>o.designation_id)).size);
assert.equal(ix.findHouses(houses[0].id)[0].id,houses[0].id);
const numberGroups=ix.houseNumberGroups();
assert.equal(numberGroups.length,new Set(ix.houseIndex().map(h=>h.number_literal)).size);
const house65=numberGroups.find(g=>g.number_literal==='65');assert(house65.houses.length>1);
assert.equal(house65.record_count,new Set(d.house_observations.filter(o=>house65.houses.some(h=>h.id===o.designation_id)).map(o=>o.record_id)).size);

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
assert.equal(new Set(d.record_equivalence.filter(x=>x.relationship==='certified_copy_of'&&copyRows.some(r=>r.id===x.comparison_record_id)).map(x=>x.original_record_id)).size,351);
assert(originalDecadeDeaths.every(e=>d.record_equivalence.some(x=>x.original_record_id===e.source_record_id)));
const parallelRows=d.records.filter(r=>r.record_type==='death_parallel');
const birthParallelRows=d.records.filter(r=>r.record_type==='birth_parallel');
const marriageParallelRows=d.records.filter(r=>r.record_type==='marriage_parallel');
const earlierTranscriptions=d.records.filter(r=>r.record_type==='earlier_transcription');
const signedParallelRows=d.records.filter(r=>r.record_type==='parallel_baptism_attestation');
const historicalConflictRows=d.records.filter(r=>r.record_type==='historical_annotation_conflict');
assert.equal(earlierTranscriptions.length,1);
const upgradedAnnotationRows293=d.records.filter(r=>r.record_type==='death_annotation'&&d.record_equivalence.some(q=>q.comparison_record_id===r.id&&q.relationship==='parallel_register_entry'));assert.equal(upgradedAnnotationRows293.length,116);const medicalDeathCertificates295=d.records.filter(r=>r.record_type==='medical_death_certificate');assert.equal(medicalDeathCertificates295.length,1);const charterComparisons296=d.records.filter(r=>['charter_law','charter_endorsement'].includes(r.record_type)&&d.record_equivalence.some(q=>q.comparison_record_id===r.id));assert.equal(charterComparisons296.length,3);const charterTranscripts297=d.records.filter(r=>r.record_type==="charter_transcript"&&d.record_equivalence.some(q=>q.comparison_record_id===r.id&&q.relationship==="earlier_transcription_of"));assert.equal(charterTranscripts297.length,1);const fiscalEditions298=d.records.filter(r=>r.record_type==='fiscal_register_edition'&&d.record_equivalence.some(q=>q.comparison_record_id===r.id&&q.relationship==='earlier_transcription_of'));assert.equal(fiscalEditions298.length,3);
assert.equal(d.record_equivalence.length,copyRows.length+parallelRows.length+birthParallelRows.length+marriageParallelRows.length+earlierTranscriptions.length+signedParallelRows.length+historicalConflictRows.length+upgradedAnnotationRows293.length+medicalDeathCertificates295.length+charterComparisons296.length+charterTranscripts297.length+fiscalEditions298.length-1+54);
assert(!d.events.some(e=>[...copyRows,...parallelRows,...birthParallelRows,...marriageParallelRows,...earlierTranscriptions,...signedParallelRows,...historicalConflictRows,...upgradedAnnotationRows293,...medicalDeathCertificates295,...charterComparisons296,...charterTranscripts297,...fiscalEditions298].some(r=>r.id===e.source_record_id)));
const barbaraCopy=copyRows.find(r=>r.page_locator==='Image 4346'&&r.row_locator==='right row 4');
assert(barbaraCopy&&barbaraCopy.exact_transcription.includes('Szakalio consors'));
const barbaraOriginal=d.record_equivalence.find(r=>r.comparison_record_id===barbaraCopy.id).original_record_id;
assert(ix.records.get(barbaraOriginal).comparison_record_ids.includes(barbaraCopy.id));
assert.equal(d.events.filter(e=>e.source_record_id===barbaraOriginal).length,1);
assert.equal(d.coverage.comparison_records,copyRows.length+parallelRows.length+birthParallelRows.length+marriageParallelRows.length+earlierTranscriptions.length+signedParallelRows.length+historicalConflictRows.length+upgradedAnnotationRows293.length+medicalDeathCertificates295.length+charterComparisons296.length+charterTranscripts297.length+fiscalEditions298.length+42+d.records.filter(r=>r.record_type==='marriage_cancelled').length);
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

assert.equal(parallelRows.length,526);
assert.equal(new Set(d.record_equivalence.filter(x=>x.relationship==='parallel_register_entry'&&parallelRows.some(r=>r.id===x.comparison_record_id)).map(x=>x.original_record_id )).size,526);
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
assert.equal(births1803.length,182);
assert.equal(new Set(births1803.map(r=>r.page_locator)).size,12);
const early1800BirthEvents=d.events.filter(e=>births1803.some(r=>r.id===e.source_record_id));
assert.equal(early1800BirthEvents.filter(e=>e.event_type==='birth').length,146);
assert.equal(early1800BirthEvents.filter(e=>e.event_type==='baptism').length,146);
const looseSheetRows=births1803.filter(r=>['Image 4449','Image 4451','Image 4452','Image 4453','Image 4454','Image 4455','Image 4456'].includes(r.page_locator));
assert.equal(looseSheetRows.filter(r=>r.record_type==='birth_and_baptism').length,71);
assert.equal(looseSheetRows.filter(r=>r.record_type==='birth_parallel').length,36);
assert.equal(looseSheetRows.filter(r=>r.page_locator==='Image 4454').length,17);
assert(!births1803.some(r=>r.page_locator==='Image 4450'));
const rayna1807=early1800BirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1807-06-11'&&e.house_number_original==='57');
assert.equal(ix.roleRows.get(rayna1807.id).find(o=>o.role==='father').person_id,'92672996-bc1a-50ac-acb0-45e59e09f820');
assert.equal(ix.roleRows.get(rayna1807.id).find(o=>o.role==='mother').person_id,'b468d0c7-e044-5c96-8f9d-8c3bc254e20c');
const eli1806=early1800BirthEvents.find(e=>e.event_type==='birth'&&e.date_normalized==='1806-03-16'&&e.house_number_original==='121');
assert.equal(ix.roleRows.get(eli1806.id).find(o=>o.role==='mother').person_id,'dcb7cbe0-c107-5272-ad16-c75563b4caa3');
const alex1807=ix.profile('7eaeaad1-9cd9-5600-a2d8-a2d9ac2648fe');
assert(alex1807.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1807-03-22'));
assert(alex1807.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1828-07-24'));
console.log('Recovered archival loose sheets: primary and parallel rows, mixed page coverage, and reconciled Pinczak, Nechypor and Hudyma profiles verified.');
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
assert.equal(museumBirthEvents.filter(e=>e.event_type==='baptism'&&e.date_normalized===null&&e.date_precision==='unknown').length,599);
const onufrii1807=ix.profile('c0879be2-883f-57ce-989d-2652dfebbba9');
assert(onufrii1807.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1807-07-11'));
assert(onufrii1807.timeline.some(e=>e.event_type==='baptism'&&e.date_normalized==='1807-07-11'&&e.record.comparison_record_ids.length===1));
assert(onufrii1807.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1807-08-10'));
const onufriiGed=gedcom(d,onufrii1807.id);
const onufriiBlock=onufriiGed.split(/\n0 @I\d+@ INDI\n/).find(x=>x.includes('1 UID '+onufrii1807.id));
assert(onufriiBlock.includes('1 BAPM\n2 DATE 11 JUL 1807'));
const undatedBap=museumBirthEvents.find(e=>e.event_type==='baptism'&&e.date_normalized===null);
const undatedChild=ix.roleRows.get(undatedBap.id).find(o=>o.role==='child').person_id;
const undatedBlock=gedcom(d,undatedChild).split(/\n0 @I\d+@ INDI\n/).find(x=>x.includes('1 UID '+undatedChild));
assert(undatedBlock.match(/1 BAPM\n2 (?:PLAC|SOUR)/));
assert(!undatedBlock.includes('1 BAPM\n2 DATE'));
assert(museumBirthEvents.filter(e=>e.event_type==='baptism').every(e=>!e.house_number_original));
console.log('Museum births with undated baptisms: complete source roles and no fabricated date or house in GEDCOM.');

const historicalBirthParallelRows=birthParallelRows.filter(r=>!['TsDIAL 201/4a/7709 — Voloshcha original births','TsDIAL 201/4a/6360 — Voloshcha original births','TsDIAL 201/4a/7873 — Voloshcha Roman Catholic births'].includes(r.archive_ref));
assert.equal(historicalBirthParallelRows.length,1121);
assert.equal(new Set(d.record_equivalence.filter(x=>historicalBirthParallelRows.some(r=>r.id===x.comparison_record_id)).map(x=>x.original_record_id)).size,1120);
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
const explicitMidwives=d.relationships.filter(r=>r.predicate==='midwife_of'&&!ix.records.get(r.record_id).archive_ref.startsWith('TsDIAL 201/4a/955')&&!ix.records.get(r.record_id).archive_ref.startsWith('TsDIAL 201/4a/956')&&!ix.records.get(r.record_id).archive_ref.startsWith('TsDIAL 201/4a/7709')&&!ix.records.get(r.record_id).archive_ref.startsWith('TsDIAL 201/4a/6360')&&!ix.records.get(r.record_id).archive_ref.startsWith('TsDIAL 201/4a/7873'));
const contextualMidwives=d.relationships.filter(r=>r.predicate==='possible_midwife_of'&&!ix.records.get(r.record_id).archive_ref.startsWith('TsDIAL 201/4a/955')&&!ix.records.get(r.record_id).archive_ref.startsWith('TsDIAL 201/4a/956')&&!ix.records.get(r.record_id).archive_ref.startsWith('TsDIAL 201/4a/7709')&&!ix.records.get(r.record_id).archive_ref.startsWith('TsDIAL 201/4a/6360')&&!ix.records.get(r.record_id).archive_ref.startsWith('TsDIAL 201/4a/7873'));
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

const vol4rows=d.records.filter(r=>r.archive_ref==='Voloshcha school museum 2-24'&&!['document_issuance','historical_annotation_conflict'].includes(r.record_type));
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

const museumWeddings=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 2','PDF page 3','PDF page 4','PDF page 5'].includes(r.page_locator));
assert.equal(museumWeddings.length,16);
const wedding=(page,row)=>museumWeddings.find(r=>r.page_locator===page&&r.row_locator===row);
const weddingEvent=(page,row)=>d.events.find(e=>e.source_record_id===wedding(page,row).id&&e.event_type==='marriage');
const wPawluch=weddingEvent('PDF page 2','right row 1');
assert.equal(ix.roleRows.get(wPawluch.id).find(o=>o.role==='groom').person_id,'958c975a-6863-521b-9ddf-088cf600beec');
assert.equal(ix.roleRows.get(wPawluch.id).find(o=>o.role==='bride').person_id,'99c5a463-14c2-5d1f-b50a-4463020b66dc');
assert.equal(ix.roleRows.get(wPawluch.id).find(o=>o.role==='bride_prior_spouse').person_id,'24f6fa6d-3e36-59f8-b5e8-b5026aa336b2');
const wMichael=weddingEvent('PDF page 2','right row 2');
const hMichael=ix.eventHouses.get(wMichael.id);
assert.equal(hMichael.find(h=>h.role==='groom').number_literal,'75');
assert.equal(hMichael.find(h=>h.role==='bride').number_literal,'152');
assert.equal(ix.roleRows.get(wMichael.id).find(o=>o.role==='groom').person_id,'7c594f0c-bf50-56ce-8632-22d143be3752');
assert.equal(ix.roleRows.get(wMichael.id).find(o=>o.role==='bride').person_id,'ea113dab-9906-5ea9-b964-0e2d756454cf');
assert(!ix.roleRows.get(wMichael.id).some(o=>o.role==='groom_prior_spouse'));
const hTimeline=ix.houseTimeline(hMichael.find(h=>h.role==='groom').designation_id).timeline.find(o=>o.event_id===wMichael.id);
assert.deepEqual(hTimeline.associated_participants.map(o=>o.role),['groom']);
assert(hTimeline.participants.some(o=>o.role==='bride'));
assert.deepEqual(ix.profile('ea113dab-9906-5ea9-b964-0e2d756454cf').timeline.find(e=>e.id===wMichael.id).house_associations.map(h=>h.number_literal),['152']);
const w1836=weddingEvent('PDF page 4','right row 2'),w1837=weddingEvent('PDF page 5','right row 2');
assert.equal(ix.roleRows.get(w1836.id).find(o=>o.role==='bride').person_id,'fed2335e-323b-5188-a59d-3a438cdf5adf');
assert.equal(ix.roleRows.get(w1837.id).find(o=>o.role==='bride').person_id,'fed2335e-323b-5188-a59d-3a438cdf5adf');
assert.equal(ix.roleRows.get(w1837.id).find(o=>o.role==='bride_prior_spouse').person_id,'9fd4e768-d277-581b-bc27-204da4f41a0b');
assert.equal(ix.roleRows.get(w1837.id).find(o=>o.role==='groom').person_id,'d216d134-c99e-543c-bc69-e1d2f1402706');
assert.equal(ix.roleRows.get(weddingEvent('PDF page 5','left row 2').id).find(o=>o.role==='bride').person_id,'ee07ffc6-7e7f-5112-a4e8-d0de09f0141e');
assert.equal(ix.roleRows.get(weddingEvent('PDF page 4','left row 2').id).find(o=>o.role==='bride').person_id,'d67ad299-3ded-5ac9-8695-0f0bfc69c917');
assert.equal(ix.roleRows.get(weddingEvent('PDF page 4','left row 2').id).find(o=>o.role==='groom').person_id,'82c143be-7a99-52eb-bb37-73b062ca47ff');
console.log('1835–1836 original weddings complete, sequential spouses, birth-to-marriage identity, role-specific houses, and 1837 rollover verified.');
const weddingsLater=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 6','PDF page 7','PDF page 8'].includes(r.page_locator));
assert.equal(weddingsLater.length,22);
const cancelledWedding=weddingsLater.find(r=>r.record_type==='marriage_cancelled');
assert.equal(cancelledWedding.row_locator,'left row 2');
assert.equal(cancelledWedding.page_locator,'PDF page 8');
assert(!d.events.some(e=>e.source_record_id===cancelledWedding.id));
assert.equal(weddingsLater.filter(r=>r.record_type==='marriage').length,21);
assert.equal(d.events.filter(e=>e.event_type==='marriage'&&weddingsLater.some(r=>r.id===e.source_record_id)).length,21);
const laterWedding=(page,row)=>d.events.find(e=>e.event_type==='marriage'&&weddingsLater.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
const reginaWedding=laterWedding('PDF page 6','left row 2');
assert.equal(ix.roleRows.get(reginaWedding.id).find(o=>o.role==='groom').person_id,'cd9b8aef-4bdf-51f0-8dc3-102763fdd284');
assert.equal(ix.roleRows.get(reginaWedding.id).find(o=>o.role==='bride').person_id,'b57985fd-c04d-5629-a256-bba18827b5ba');
assert.equal(ix.roleRows.get(reginaWedding.id).find(o=>o.role==='bride_father').person_id,'d95a4742-ca05-5d9e-922c-c162a01d7f90');
assert.equal(ix.roleRows.get(reginaWedding.id).find(o=>o.role==='bride_mother').person_id,'c5ba5978-c6a8-58ce-a656-e331a8d7f16e');
const demitriusWedding=laterWedding('PDF page 6','right row 1');
assert(ix.roleRows.get(demitriusWedding.id).find(o=>o.role==='groom').name_as_written.includes('interlined above crossed Hrynyczyszyn'));
assert.equal(ix.roleRows.get(demitriusWedding.id).find(o=>o.role==='groom').person_id,'ce64574d-608e-5cf3-8cea-cc672d10092f');
assert.equal(ix.roleRows.get(demitriusWedding.id).find(o=>o.role==='groom_father').person_id,'50a175fd-6b02-5a07-8ebd-5317349787e7');
const kalamonWedding=laterWedding('PDF page 7','right row 2');
assert.equal(ix.roleRows.get(kalamonWedding.id).find(o=>o.role==='groom').person_id,'17010007-9872-5711-9302-424a24698c8b');
assert.equal(ix.roleRows.get(kalamonWedding.id).find(o=>o.role==='bride').person_id,'51f6b3a2-f5f7-533e-bcd4-f6510e193ad5');
assert.equal(ix.eventHouses.get(kalamonWedding.id).find(h=>h.role==='bride').number_literal,'31');
const teskaWedding=laterWedding('PDF page 7','left row 1');
assert.equal(ix.roleRows.get(teskaWedding.id).find(o=>o.role==='bride').person_id,'31623dce-e648-5b1a-90b0-e1b9e0746799');
assert.equal(ix.roleRows.get(teskaWedding.id).find(o=>o.role==='groom').person_id,'f8878196-751b-5c2d-930a-eaf3f46fe717');
assert(ix.roleRows.get(teskaWedding.id).find(o=>o.role==='bride_mother').name_as_written.includes('Nyczypor'));
const widowerWedding=laterWedding('PDF page 8','right row 3');
assert.equal(ix.roleRows.get(widowerWedding.id).find(o=>o.role==='groom').person_id,'3151c5b8-c052-542a-96a8-08aa8e74df08');
assert.equal(ix.roleRows.get(widowerWedding.id).find(o=>o.role==='bride').person_id,'b70fff7d-ea92-510a-adb6-1c420ddbea2a');
console.log('1837–1838 weddings, crossed-out row, four grandparents, surname correction, and separate conflicting parent observations verified.');
const w39to41=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 9','PDF page 10','PDF page 11','PDF page 12'].includes(r.page_locator));
assert.equal(w39to41.length,21);
assert.equal(d.events.filter(e=>e.event_type==='marriage'&&w39to41.some(r=>r.id===e.source_record_id)).length,21);
const w94=(page,row)=>d.events.find(e=>e.event_type==='marriage'&&w39to41.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
const annaCzaykaWedding=w94('PDF page 9','right row 2');
assert.equal(ix.roleRows.get(annaCzaykaWedding.id).find(o=>o.role==='bride').person_id,'fe01f2ed-275c-52b0-abf2-624717ad3fbe');
assert.equal(ix.roleRows.get(annaCzaykaWedding.id).find(o=>o.role==='bride_father').person_id,'d95a4742-ca05-5d9e-922c-c162a01d7f90');
assert.equal(ix.roleRows.get(annaCzaykaWedding.id).find(o=>o.role==='bride_mother').person_id,'c5ba5978-c6a8-58ce-a656-e331a8d7f16e');
assert.equal(ix.eventHouses.get(annaCzaykaWedding.id).find(h=>h.role==='bride').number_literal,'39');
assert(ix.profile('fe01f2ed-275c-52b0-abf2-624717ad3fbe').timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1820-09-26'));
assert.equal(ix.roleRows.get(w94('PDF page 12','left row 1').id).find(o=>o.role==='bride').person_id,'e6c50706-65ef-551a-8448-079d45e74038');
assert(ix.profile('e6c50706-65ef-551a-8448-079d45e74038').timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1813-08-29'));
const helenaWedding=w94('PDF page 11','left row 1');
assert.equal(ix.roleRows.get(helenaWedding.id).find(o=>o.role==='bride').person_id,'a08b62c2-faa2-52aa-820f-a6c360ca83a1');
assert(ix.profile('a08b62c2-faa2-52aa-820f-a6c360ca83a1').timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1821-02-12'));
assert.equal(ix.roleRows.get(w94('PDF page 9','right row 1').id).find(o=>o.role==='groom').person_id,'8c0eae4b-89f7-59e8-9c22-34cbd6a8ebc9');
assert.equal(ix.roleRows.get(w94('PDF page 10','left row 2').id).find(o=>o.role==='groom').person_id,'520dae7d-0f9f-5782-81f5-d014f40249aa');
const anastasiaK=ix.profile('e8f49346-d1bf-5f2e-8958-9744a34ade49');
assert.equal(anastasiaK.id,'73bdedd2-c8ff-54c9-b4f0-3dc90c661e4b');
assert(anastasiaK.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1816-01-20'));
assert(anastasiaK.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1837-02-26'));
assert(anastasiaK.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1840-05-24'));
assert(!ix.roleRows.get(w94('PDF page 11','left row 3').id).some(o=>o.role==='groom_mother'));
assert.equal(ix.roleRows.get(w94('PDF page 12','left row 2').id).find(o=>o.role==='groom_father').person_id,'9011107d-6831-525c-87cc-c5bb9d50fb0c');
console.log('1839–1840 and first 1841 weddings complete; Czayka siblings, two distinct Joannes, Helena birth-to-marriage, widowed Anastasia and crossed-out text verified.');
const w41to42=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 13','PDF page 14','PDF page 15','PDF page 16'].includes(r.page_locator));
assert.equal(w41to42.length,24);
assert.equal(d.events.filter(e=>e.event_type==='marriage'&&w41to42.some(r=>r.id===e.source_record_id)).length,24);
const w95=(page,row)=>d.events.find(e=>e.event_type==='marriage'&&w41to42.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
const mariaLew1=w95('PDF page 13','left row 2'),mariaLew2=w95('PDF page 13','right row 1');
assert.equal(mariaLew1.date_normalized,'1841-02-15');
assert.equal(mariaLew2.date_normalized,'1841-02-15');
assert.equal(ix.roleRows.get(mariaLew1.id).find(o=>o.role==='bride').person_id,'58bb8022-30c9-560e-89ad-673ef810d90d');
assert.equal(ix.roleRows.get(mariaLew2.id).find(o=>o.role==='bride').person_id,'dd550f42-5884-5b19-b898-30edf9fcbde2');
assert.equal(ix.roleRows.get(mariaLew1.id).find(o=>o.role==='groom').person_id,'d59e648a-496e-5d98-86ce-f63694d2f872');
assert.equal(ix.roleRows.get(mariaLew2.id).find(o=>o.role==='groom').person_id,'25eb8f0d-5e2e-5d81-8581-3bc62c5b5798');
assert.equal(ix.roleRows.get(mariaLew2.id).find(o=>o.role==='groom_father').person_id,'0527e726-a1d4-52c4-bbd3-b13917dae739');
assert(ix.profile('25eb8f0d-5e2e-5d81-8581-3bc62c5b5798').timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1820-01-15'));
assert.notEqual(ix.profile('0527e726-a1d4-52c4-bbd3-b13917dae739').id,ix.profile('76720c0b-806b-5217-ab35-22e909251177').id);
const bothNecypor=w95('PDF page 14','right row 3');
assert.equal(ix.roleRows.get(bothNecypor.id).find(o=>o.role==='groom').person_id,'0b81bf72-6db4-55cf-a111-989a74b9fb05');
assert.equal(ix.roleRows.get(bothNecypor.id).find(o=>o.role==='bride').person_id,'f893fe16-fd2f-5059-8cff-111029c98451');
assert.notEqual(ix.roleRows.get(bothNecypor.id).find(o=>o.role==='groom_father').person_id,ix.roleRows.get(bothNecypor.id).find(o=>o.role==='bride_father').person_id);
const harasymWedding=w95('PDF page 14','left row 1');
assert.equal(ix.roleRows.get(harasymWedding.id).find(o=>o.role==='groom').person_id,'ceba2a32-2297-5b0d-9726-75552ad66d61');
assert.equal(ix.roleRows.get(harasymWedding.id).find(o=>o.role==='bride_prior_spouse').person_id,'a884c3aa-01a4-5f57-a111-2518ccc1c218');
const aliasWedding=w95('PDF page 15','right row 2');
assert.equal(ix.roleRows.get(aliasWedding.id).find(o=>o.role==='groom').person_id,'693b7b2c-1cc7-5941-9319-774c55d86f42');
assert(ix.roleRows.get(aliasWedding.id).find(o=>o.role==='groom').name_as_written.includes('Woytow interlined'));
assert.equal(ix.roleRows.get(aliasWedding.id).find(o=>o.role==='groom_father').person_id,'b08875a8-6b05-58b6-a0ab-24bd0084b5e0');
const simeonWedding=w95('PDF page 15','left row 2');
assert.equal(ix.roleRows.get(simeonWedding.id).find(o=>o.role==='groom').person_id,'a0e817b2-3948-5b92-9d4c-314b5bcb9b4d');
assert.equal(ix.roleRows.get(simeonWedding.id).find(o=>o.role==='bride').person_id,'93bf70f1-aff1-5eca-a2c9-54846872d93e');
assert(!ix.roleRows.get(simeonWedding.id).some(o=>o.role==='groom_father'));
console.log('1841–1842 wedding volume coverage, two Maria Lew namesakes, distinct h65 households, explicit widow spouse, and surname variants verified.');
const w42to43=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 17','PDF page 18','PDF page 19','PDF page 20'].includes(r.page_locator));
assert.equal(w42to43.length,19);
assert.equal(d.events.filter(e=>e.event_type==='marriage'&&w42to43.some(r=>r.id===e.source_record_id)).length,19);
const w96=(page,row)=>d.events.find(e=>e.event_type==='marriage'&&w42to43.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
const peterLewWedding=w96('PDF page 19','right row 1');
const role96=(e,role)=>ix.roleRows.get(e.id).find(o=>o.role===role);
assert(role96(peterLewWedding,'groom').person_id.startsWith('a602b2e0'));
assert(role96(peterLewWedding,'bride').person_id.startsWith('9d10831b'));
for(const spouse of ['groom','bride']){
 const mother=role96(peterLewWedding,spouse+'_mother').person_id;
 for(const [kind,predicate] of [['grandfather','father_of'],['grandmother','mother_of']]){
  const gp=role96(peterLewWedding,spouse+'_maternal_'+kind+'_reference');
  assert(gp);
  assert(ix.profile(mother).relationships.some(r=>r.predicate===predicate&&r.subject_person_id===gp.person_id&&r.object_person_id===mother));
  assert(!ix.profile(role96(peterLewWedding,spouse).person_id).relationships.some(r=>r.predicate===predicate&&r.subject_person_id===gp.person_id&&r.object_person_id===role96(peterLewWedding,spouse).person_id));
 }
}
assert(!role96(w96('PDF page 19','right row 2'),'groom_father'));
assert(role96(w96('PDF page 19','right row 2'),'groom_maternal_grandfather_reference').name_as_written.includes('Szych'));
assert(role96(w96('PDF page 20','left row 2'),'groom_mother').name_as_written.includes('Eva'));
assert(role96(w96('PDF page 18','left row 1'),'bride').person_id.startsWith('55bafc4e'));
console.log('1842–1843 marriage rows, maternal-grandparent relationships, unknown father and birth-to-marriage identities verified.');
const w44to46=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 21','PDF page 22','PDF page 23','PDF page 24'].includes(r.page_locator));
assert.equal(w44to46.length,20);
assert.equal(d.events.filter(e=>e.event_type==='marriage'&&w44to46.some(r=>r.id===e.source_record_id)).length,20);
const w97=(page,row)=>d.events.find(e=>e.event_type==='marriage'&&w44to46.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
const baranWedding=w97('PDF page 24','left row 2');
assert.equal(baranWedding.date_normalized,'1846-02-16');
assert(role96(baranWedding,'bride_father').person_id.startsWith('5df8f4cf'));
assert(role96(baranWedding,'bride_mother').person_id.startsWith('e6100f51'));
assert(role96(baranWedding,'bride_maternal_grandfather_reference').name_as_written.includes('Hruszczak'));
assert(ix.profile(role96(baranWedding,'bride_father').person_id).relationships.some(r=>r.predicate==='father_of'&&r.object_person_id.startsWith('0cf5db01')));
assert(ix.eventHouses.get(baranWedding.id).find(h=>h.role==='bride').number_literal==='171');
const tatiana2=w97('PDF page 24','left row 3');
assert(role96(tatiana2,'bride').person_id.startsWith('11f693f0'));
assert(role96(tatiana2,'bride_prior_spouse').person_id.startsWith('473cbf1e'));
assert(ix.profile(role96(tatiana2,'bride').person_id).timeline.some(e=>e.date_normalized==='1840-05-24'&&e.event_type==='marriage'));
const priestDaughter97=w97('PDF page 24','right row 2');
assert(role96(priestDaughter97,'bride').person_id.startsWith('12a0c3b9'));
assert(role96(priestDaughter97,'bride_father').person_id.startsWith('44b59f11'));
assert(role96(priestDaughter97,'bride_maternal_grandfather_reference').name_as_written.includes('Pokorecki'));
const mariaStebelska=w97('PDF page 23','right row 1'),stefanStebelski=w97('PDF page 24','right row 1');
assert(role96(mariaStebelska,'bride').person_id.startsWith('322d63b9'));
assert(role96(stefanStebelski,'groom').person_id.startsWith('e858482d'));
assert.equal(role96(mariaStebelska,'bride_mother').person_id,role96(stefanStebelski,'groom_mother').person_id);
assert.notEqual(role96(mariaStebelska,'bride_maternal_grandfather_reference').person_id,role96(stefanStebelski,'groom_maternal_grandfather_reference').person_id);
console.log('1844–1846 weddings, Baran sibling, widow remarriage, Janowski priest daughter and conflicting maternal grandfather references verified.');
const w46to48=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 25','PDF page 26','PDF page 27'].includes(r.page_locator));
assert.equal(w46to48.length,23);
const w98Events=d.events.filter(e=>e.event_type==='marriage'&&w46to48.some(r=>r.id===e.source_record_id));
assert.equal(w98Events.length,23);
const w98=(page,row)=>w98Events.find(e=>w46to48.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
for(const event of w98Events){
 const p=role96(event,'marriage_officiant_reference');
 assert(p.person_id.startsWith('e431bf98'));
 assert(p.name_as_written.includes('Paulus Podluski'));
 assert(ix.records.get(event.source_record_id).fields.some(f=>f.field_key==='marriage_officiant_footer'&&f.value_as_written.includes('Copulavit Paulus Podluski')));
 assert(!ix.roleRows.get(event.id).some(o=>o.person_id===p.person_id&&o.role==='witness'));
}
const praxedaWidow98=w98('PDF page 25','right row 1');
assert(role96(praxedaWidow98,'bride').person_id.startsWith('d67ad299'));
assert(role96(praxedaWidow98,'bride_prior_spouse').person_id.startsWith('82c143be'));
assert(role96(praxedaWidow98,'groom').person_id.startsWith('02bf8eb5'));
assert(ix.profile(role96(praxedaWidow98,'bride').person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1812-11-23'));
assert(ix.profile(role96(praxedaWidow98,'bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1836-05-08'));
const wytrykusz98=w98('PDF page 26','left row 2');
assert(role96(wytrykusz98,'bride').person_id.startsWith('64967eef'));
assert(role96(wytrykusz98,'groom').person_id.startsWith('1c2d213c'));
assert(role96(wytrykusz98,'bride_maternal_grandmother_reference').name_as_written.includes('Wozniak'));
assert.notEqual(role96(wytrykusz98,'groom').person_id,ix.profile('ce00b340-6224-5564-949d-971dcd94aa0f')?.id);
const evaKaspis98=w98('PDF page 27','left row 1');
assert(role96(evaKaspis98,'bride').person_id.startsWith('f8fedd91'));
assert.equal(role96(evaKaspis98,'bride_father').person_id,role96(praxedaWidow98,'bride_father').person_id);
assert.equal(role96(evaKaspis98,'bride_mother').person_id,role96(praxedaWidow98,'bride_mother').person_id);
assert(role96(w98('PDF page 27','right row 2'),'bride').person_id.startsWith('d2198251'));
console.log('Complete 1846–1848 marriage rows, recurring named priest footer, Kaspis sisters, Wytrykusz and Necypor identities verified.');
const w49to50=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 28','PDF page 29','PDF page 30'].includes(r.page_locator));
assert.equal(w49to50.length,22);
const w99Events=d.events.filter(e=>e.event_type==='marriage'&&w49to50.some(r=>r.id===e.source_record_id));
assert.equal(w99Events.length,22);
const w99=(page,row)=>w99Events.find(e=>w49to50.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
for(const event of w99Events) assert(role96(event,'marriage_officiant_reference').person_id.startsWith('e431bf98'));
const thomas99=w99('PDF page 28','left row 1');
assert(role96(thomas99,'groom').person_id.startsWith('83b197cb'));
assert(role96(thomas99,'groom_father').person_id.startsWith('d95a4742'));
assert(role96(thomas99,'groom_mother').person_id.startsWith('c5ba5978'));
assert.equal(role96(thomas99,'groom_maternal_grandfather_reference').person_id,ix.profile('646e2a00-8d7a-5660-b347-df7c4e281163').id);
assert.equal(ix.profile('646e2a00-8d7a-5660-b347-df7c4e281163').id,'f2a25e2b-3ebe-559c-bf30-5f1c109a0d26');
assert.equal(role96(thomas99,'groom_maternal_grandmother_reference').person_id,ix.profile('cad2ed2d-3ddb-5f29-a4d9-87fb7dbb61a7').id);
assert.equal(ix.profile('cad2ed2d-3ddb-5f29-a4d9-87fb7dbb61a7').id,'3a331cbc-cad1-5ffb-83b4-613417fc34d8');
assert(role96(thomas99,'bride_father').person_id.startsWith('e1a5471d'));
assert(role96(thomas99,'bride_mother').person_id.startsWith('0110b153'));
const necyporWedding99=w99('PDF page 30','left row 3');
assert(role96(necyporWedding99,'groom').person_id.startsWith('e0f14c1d'));
assert(role96(necyporWedding99,'bride').person_id.startsWith('253830b7'));
assert.notEqual(role96(necyporWedding99,'groom_father').person_id,role96(necyporWedding99,'bride_father').person_id);
const widow99=w99('PDF page 30','left row 2');
assert(role96(widow99,'bride').person_id.startsWith('8cc6ad65'));
assert(ix.profile(role96(widow99,'bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1841-11-07'));
assert(role96(w99('PDF page 28','left row 3'),'groom').person_id.startsWith('bffebf98'));
assert(role96(w99('PDF page 29','right row 1'),'bride').person_id.startsWith('41bd9279'));
console.log('1849–1850 marriage coverage, Czayka maternal ancestry, distinct Necypor spouses and widow/remarriage continuity verified.');
const w51to53=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 31','PDF page 32','PDF page 33'].includes(r.page_locator));
assert.equal(w51to53.length,22);
const w100Events=d.events.filter(e=>e.event_type==='marriage'&&w51to53.some(r=>r.id===e.source_record_id));
assert.equal(w100Events.length,22);
const w100=(page,row)=>w100Events.find(e=>w51to53.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
for(const event of w100Events){
 const r=ix.records.get(event.source_record_id),off=role96(event,'marriage_officiant_reference');
 assert(off.person_id.startsWith(r.page_locator==='PDF page 33'?'b8eccfae':'e431bf98'));
}
const doubleMarriage100=w100('PDF page 31','right row 1');
assert(role96(doubleMarriage100,'groom').person_id.startsWith('0bca1ea8'));
assert(role96(doubleMarriage100,'bride').person_id.startsWith('752680b9'));
assert(role96(doubleMarriage100,'groom_father').person_id.startsWith('e1a5471d'));
assert(role96(doubleMarriage100,'groom_mother').person_id.startsWith('0110b153'));
assert(role96(doubleMarriage100,'bride_mother').person_id.startsWith('6d197576'));
assert(role96(doubleMarriage100,'bride_maternal_grandfather_reference').person_id.startsWith('d95a4742'));
assert(ix.roleRows.get(doubleMarriage100.id).some(o=>o.role==='witness'&&o.person_id.startsWith('83b197cb')));
const mariaCzajka100=w100('PDF page 31','left row 1');
assert(role96(mariaCzajka100,'bride').person_id.startsWith('cd6e49bb'));
assert(role96(mariaCzajka100,'bride_father').person_id.startsWith('ed9d8445'));
assert(role96(mariaCzajka100,'bride_mother').person_id.startsWith('08353ef8'));
assert(role96(w100('PDF page 31','left row 2'),'bride').person_id.startsWith('9ccea240'));
assert(role96(w100('PDF page 31','left row 3'),'bride').person_id.startsWith('f374fb53'));
assert(role96(w100('PDF page 32','left row 1'),'groom').person_id.startsWith('25eb8f0d'));
assert(role96(w100('PDF page 33','left row 2'),'groom').person_id.startsWith('0edd0604'));
console.log('1851–1853 weddings, double family connection with named witness, merged Czayka household and distinct named priests verified.');
const m54to56=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 34','PDF page 35','PDF page 36'].includes(r.page_locator));
assert.equal(m54to56.length,24);
const w101Events=d.events.filter(e=>e.event_type==='marriage'&&m54to56.some(r=>r.id===e.source_record_id));
assert.equal(w101Events.length,24);
const w101=(page,row)=>w101Events.find(e=>m54to56.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
for(const event of w101Events) assert(role96(event,'marriage_officiant_reference').person_id.startsWith('b8eccfae'));
const cosma101=w101('PDF page 36','right row 5');
assert(role96(cosma101,'groom').person_id.startsWith('204c23c4'));
assert(role96(cosma101,'groom_father').person_id.startsWith('76720c0b'));
assert(role96(cosma101,'groom_mother').person_id.startsWith('dbcf9684'));
const joachim101=w101('PDF page 34','right row 1');
assert(role96(joachim101,'groom').person_id.startsWith('d382f118'));
assert.equal(role96(joachim101,'groom_maternal_grandfather_reference').person_id,ix.profile('646e2a00-8d7a-5660-b347-df7c4e281163').id);
const fedeka101=w101('PDF page 35','right row 1');
assert(role96(fedeka101,'groom').person_id.startsWith('23e8db05'));
assert(role96(w99('PDF page 30','right row 2'),'groom').name_as_written.includes('Fedeka'));
assert(ix.records.get(w99('PDF page 30','right row 2').source_record_id).fields.some(f=>f.field_key==='groom'&&f.value_as_written.includes('Fedeka')&&!f.value_as_written.includes('Sedejko')));
assert(role96(w101('PDF page 36','right row 2'),'bride_father').person_id.startsWith('21a02588'));
const anna101=w101('PDF page 36','right row 4');
assert(role96(anna101,'bride').person_id.startsWith('f5b57c91'));
assert(role96(anna101,'bride_prior_spouse').person_id.startsWith('cae423d2'));
assert(role96(w99('PDF page 30','right row 4'),'bride').name_as_written.includes('Terlecki'));
const cath101=w101('PDF page 36','right row 3');
assert(role96(cath101,'bride').person_id.startsWith('adce9457'));
assert(role96(cath101,'bride_prior_spouse').person_id.startsWith('d9e22ea6'));
assert(role96(w100('PDF page 32','left row 3'),'groom').name_as_written.startsWith('Jacko'));
assert(role96(w101('PDF page 36','right row 1'),'groom').person_id.startsWith('3ac8c1b2'));
assert(ix.roleRows.get(w101('PDF page 36','right row 1').id).some(o=>o.role==='witness'&&o.person_id.startsWith('ed9d8445')));
console.log('1853–1856 marriages, Fedor sibling, Czayka maternal ancestor, two explicit widow histories and stable corrected observations verified.');
const m56to58=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 37','PDF page 38','PDF page 39'].includes(r.page_locator));
assert.equal(m56to58.length,20);
const w102Events=d.events.filter(e=>e.event_type==='marriage'&&m56to58.some(r=>r.id===e.source_record_id));
assert.equal(w102Events.length,20);
const w102=(page,row)=>w102Events.find(e=>m56to58.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
for(const event of w102Events) assert(role96(event,'marriage_officiant_reference').person_id.startsWith('b8eccfae'));
const bas102=w102('PDF page 37','left row 1'), ath102=w102('PDF page 37','right row 4');
assert(role96(bas102,'groom').person_id.startsWith('8c041b41'));
assert(role96(ath102,'groom').person_id.startsWith('6eb561bf'));
assert.equal(role96(bas102,'groom_father').person_id,role96(ath102,'groom_father').person_id);
assert.equal(role96(bas102,'groom_mother').person_id,role96(ath102,'groom_mother').person_id);
assert.notEqual(role96(bas102,'groom_father').person_id,role96(cosma101,'groom_father').person_id);
const cath102=w102('PDF page 37','right row 1');
assert(role96(cath102,'bride').person_id.startsWith('474a15d0'));
assert(role96(cath102,'bride_father').person_id.startsWith('33e8c00c'));
assert(role96(cath102,'bride_mother').person_id.startsWith('2a925dee'));
const anna102=w102('PDF page 37','right row 2');
assert(role96(anna102,'bride').person_id.startsWith('531227a9'));
assert(role96(anna102,'bride_prior_spouse').person_id.startsWith('23e8db05'));
const tat102=w102('PDF page 37','left row 4');
assert(role96(tat102,'groom').person_id.startsWith('852f2e14'));
assert(role96(tat102,'bride').person_id.startsWith('b1d43f6e'));
assert(role96(tat102,'bride_prior_spouse').person_id.startsWith('0edd0604'));
const tanc102=w102('PDF page 38','right row 2');
assert(role96(tanc102,'bride').person_id.startsWith('bcac524d'));
assert(role96(tanc102,'bride_maternal_grandfather_reference').person_id.startsWith('d95a4742'));
assert(ix.roleRows.get(tanc102.id).some(o=>o.role==='witness'&&o.person_id.startsWith('93049d40')));
const paw102=w102('PDF page 39','right row 1');
assert(role96(paw102,'bride').person_id.startsWith('9e4e0128'));
assert(role96(paw102,'bride_prior_spouse').person_id.startsWith('549f04fe'));
const pinc102=w102('PDF page 39','left row 3');
assert(role96(pinc102,'groom').person_id.startsWith('fc58d48d'));
assert(role96(pinc102,'bride').person_id.startsWith('32c75c2d'));
assert(role96(pinc102,'bride_maternal_grandfather_reference').person_id.startsWith('6c5d13c4'));
console.log('1856–1858 marriages, two same-house Necypor brothers, Terszak sister, explicit widow prior spouses and maternal family witness verified.');
const oldKiw102=d.records.find(r=>r.archive_ref==='Voloshcha museum 2-19'&&r.page_locator==='PDF page 22'&&r.row_locator==='right row 1');
const oldKiwEvent102=d.events.find(e=>e.source_record_id===oldKiw102.id&&e.event_type==='marriage');
assert(role96(oldKiwEvent102,'groom').person_id.startsWith('5713551c'));
assert(role96(oldKiwEvent102,'groom').name_as_written.includes('Kiwacki'));
assert(ix.records.get(oldKiw102.id).fields.some(f=>f.field_key==='groom'&&f.value_as_written.includes('Kiwacki')));
assert(role96(w102('PDF page 37','left row 3'),'groom').person_id.startsWith('7d53fa20'));
const m58to59=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 40','PDF page 41','PDF page 42'].includes(r.page_locator));
assert.equal(m58to59.length,17);
const w103Events=d.events.filter(e=>e.event_type==='marriage'&&m58to59.some(r=>r.id===e.source_record_id));
assert.equal(w103Events.length,17);
const w103=(page,row)=>w103Events.find(e=>m58to59.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
for(const event of w103Events) assert(role96(event,'marriage_officiant_reference').person_id.startsWith('b8eccfae'));
const dam103=w103('PDF page 40','left row 1');
assert(role96(dam103,'groom').person_id.startsWith('c34e4350'));
assert(role96(dam103,'groom_maternal_grandfather_reference').name_as_written.includes('Isidoro Czayka'));
assert(role96(dam103,'bride').person_id.startsWith('59db8abb'));
const ben103=w103('PDF page 41','left row 1');
assert(role96(ben103,'groom').person_id.startsWith('73e2f0a5'));
assert.equal(role96(ben103,'groom_father').person_id,role96(dam103,'bride_father').person_id);
assert(role96(ben103,'bride').person_id.startsWith('c6cde31c'));
const iso103=w103('PDF page 41','right row 2');
assert(role96(iso103,'groom').person_id.startsWith('b8065576'));
assert(role96(iso103,'bride').person_id.startsWith('ceea7f40'));
assert(role96(iso103,'bride_prior_spouse').person_id.startsWith('247dae2d'));
const wid103=w103('PDF page 42','left row 3');
assert(role96(wid103,'bride').person_id.startsWith('d8ec7bc2'));
assert(role96(wid103,'bride_prior_spouse').person_id.startsWith('c7a8a4fd'));
const max103=w103('PDF page 42','right row 1'), just103=w103('PDF page 41','right row 1');
assert(role96(max103,'groom').person_id.startsWith('b3c62be2'));
assert(role96(just103,'bride').person_id.startsWith('2ced7221'));
assert.equal(role96(max103,'groom_father').person_id,role96(just103,'bride_father').person_id);
const eva103=w103('PDF page 42','right row 2');
assert(role96(eva103,'bride').person_id.startsWith('ecec5e06'));
assert(role96(eva103,'bride_mother').person_id.startsWith('6d197576'));
assert(role96(eva103,'groom').person_id.startsWith('cf0396cb'));
assert(!role96(eva103,'bride').person_id.startsWith('eb1867bd'));
console.log('1858–1859 marriage coverage, named grandfather variants, two widow life histories, Fedeka siblings and separate Ewa births verified.');
const m59to60=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19'&&['PDF page 43','PDF page 44','PDF page 45'].includes(r.page_locator));
assert.equal(m59to60.length,18);
const w104Events=d.events.filter(e=>e.event_type==='marriage'&&m59to60.some(r=>r.id===e.source_record_id));
assert.equal(w104Events.length,18);
const w104=(page,row)=>w104Events.find(e=>m59to60.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
for(const event of w104Events) assert(role96(event,'marriage_officiant_reference').person_id.startsWith('b8eccfae'));
const baran104=w104('PDF page 43','left row 2');
assert(role96(baran104,'groom').person_id.startsWith('0cf5db01'));
assert(role96(baran104,'groom_father').person_id.startsWith('5df8f4cf'));
assert(role96(baran104,'groom_mother').person_id.startsWith('e6100f51'));
assert(role96(baran104,'bride').person_id.startsWith('9c91f6c1'));
assert(role96(baran104,'bride_father').person_id.startsWith('33e8c00c'));
assert(role96(baran104,'bride_mother').person_id.startsWith('2a925dee'));
const cath104=w104('PDF page 44','left row 2');
assert(role96(cath104,'bride').person_id.startsWith('7971f048'));
assert(role96(cath104,'bride_father').person_id.startsWith('e86a5acb'));
assert(role96(cath104,'bride_mother').person_id.startsWith('de3d1703'));
assert(role96(dam103,'groom_maternal_grandfather_reference').person_id.startsWith('bedb5b61'));
const john104=w104('PDF page 44','right row 3');
assert(role96(john104,'groom').person_id.startsWith('a6cffb50'));
const anna104=w104('PDF page 45','left row 1');
assert(role96(anna104,'bride').person_id.startsWith('9f4dcbb0'));
assert(role96(anna104,'bride_prior_spouse').person_id.startsWith('80a42c78'));
assert(role96(anna104,'groom').person_id.startsWith('2b6bc61e'));
const kop104=w104('PDF page 45','right row 3');
assert(role96(kop104,'groom').person_id.startsWith('102356c3'));
assert(role96(kop104,'bride_father').person_id.startsWith('39309dd0'));
const fed104=w104('PDF page 45','right row 4');
assert(role96(fed104,'bride').person_id.startsWith('8af02b43'));
assert(role96(fed104,'groom').person_id.startsWith('b98935af'));
console.log('1859–1860 marriage rows, Baran–Terszak ancestral couple, confirmed grandfather reference, distinct namesakes, and widow life histories verified.');
const whole105=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-19');
assert.equal(whole105.length,285);
assert.equal(new Set(whole105.map(r=>r.page_locator)).size,47);
const m60to62=whole105.filter(r=>['PDF page 46','PDF page 47','PDF page 48'].includes(r.page_locator));
assert.equal(m60to62.length,17);
const w105Events=d.events.filter(e=>e.event_type==='marriage'&&m60to62.some(r=>r.id===e.source_record_id));
assert.equal(w105Events.length,17);
const w105=(page,row)=>w105Events.find(e=>m60to62.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
for(const event of w105Events) assert(role96(event,'marriage_officiant_reference').person_id.startsWith('b8eccfae'));
const seed105=w105('PDF page 47','right row 2');
assert.equal(seed105.id,'19d18fd1-c5bf-5030-bfae-caafa3e5371f');
assert.equal(seed105.source_record_id,'94cf76a4-aed9-54ac-8235-d81e7139649a');
assert.equal(seed105.page_id,'e623d6f5-c99b-52f9-8c70-1b2f6977bd5c');
assert.equal(ix.roleRows.get(seed105.id).length,9);
assert.equal(role96(seed105,'groom').person_id,'ce00b340-6224-5564-949d-971dcd94aa0f');
assert.equal(role96(seed105,'bride').person_id,'807039d0-ef1f-550c-8b55-c17b48bd36c2');
assert.equal(role96(seed105,'groom').id,'9dae885e-1dee-5284-bd5c-e9e83f8c2c7b');
assert.equal(d.relationships.filter(r=>r.record_id===seed105.source_record_id).length,9);
assert(d.relationships.some(r=>r.record_id===seed105.source_record_id&&r.predicate==='mother_of'&&r.status==='hypothesis'));
assert(d.house_observations.some(h=>h.event_id===seed105.id&&h.role==='groom'&&h.number_literal==='101'));
assert(d.house_observations.some(h=>h.event_id===seed105.id&&h.role==='bride'&&h.number_literal==='70'));
const myk105=w105('PDF page 47','left row 3');
assert(role96(myk105,'groom').person_id.startsWith('c5d32337'));
assert.equal(role96(myk105,'groom_father').person_id,role96(seed105,'groom_father').person_id);
assert.notEqual(role96(myk105,'groom_mother').person_id,role96(seed105,'groom_mother').person_id);
const reg105=w105('PDF page 48','left row 3');
assert(role96(reg105,'bride').person_id.startsWith('b57985fd'));
assert(role96(reg105,'bride_prior_spouse').person_id.startsWith('cd9b8aef'));
const regMother105=role96(reg105,'bride_mother').person_id;
assert.equal(regMother105,d.redirects['81989bf1-573b-5e87-b14d-06536b0febae']);
assert.equal(regMother105,'c5ba5978-c6a8-58ce-a656-e331a8d7f16e');
assert(ix.people.get(regMother105).names.some(n=>n.kind==='as_written'&&n.name.includes('Badecka')));
assert(ix.people.get(regMother105).names.some(n=>n.kind==='as_written'&&n.name.includes('Wozniak')));
assert(ix.profile(role96(reg105,'bride').person_id).timeline.some(e=>e.date_normalized==='1818-06-25'));
assert(ix.profile(role96(reg105,'bride').person_id).timeline.some(e=>e.date_normalized==='1837-05-20'));
const ann105=w105('PDF page 48','left row 1');
assert(role96(ann105,'bride').person_id.startsWith('0386bef6'));
assert(role96(ann105,'bride_prior_spouse').person_id.startsWith('5bd38ebb'));
const and105=w105('PDF page 48','left row 2'),an105=w105('PDF page 48','right row 2');
assert.equal(role96(and105,'groom_father').person_id,role96(an105,'bride_father').person_id);
assert.equal(role96(and105,'groom_mother').person_id,role96(an105,'bride_mother').person_id);
assert(role96(an105,'groom').person_id.startsWith('05cf9848'));
assert.equal(role96(an105,'groom_father').person_id,role96(myk105,'bride_father').person_id);
console.log('Complete 1835–1862 marriage book, stable pilot seed UUIDs, Necypor siblings, two widow life histories and conflicting maternal name evidence verified.');
const bn106=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 3','PDF page 4'].includes(r.page_locator));
assert.equal(bn106.length,16);
const bne106=d.events.filter(e=>e.event_type==='marriage_banns'&&bn106.some(r=>r.id===e.source_record_id));
assert.equal(bne106.length,16);
assert.equal(d.events.filter(e=>e.event_type==='marriage'&&bn106.some(r=>r.id===e.source_record_id)).length,0);
assert(!d.relationships.some(r=>r.predicate==='spouse_of'&&bn106.some(b=>b.id===r.record_id)));
const bn106row=(page,row)=>bne106.find(e=>bn106.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
const just106=bn106row('PDF page 3','left row 2');
assert(role96(just106,'prospective_groom').person_id.startsWith('87eb0105'));
assert(role96(just106,'prospective_bride').person_id.startsWith('1bcf9164'));
assert(role96(just106,'bride_prior_spouse').name_as_written.includes('Kiwackiego'));
const dan106=bn106row('PDF page 4','left row 3');
assert.equal(ix.records.get(dan106.source_record_id).fields.find(f=>f.field_key==='banns_2').value_as_written,null);
assert(!ix.profile(role96(dan106,'prospective_groom').person_id).relationships.some(r=>r.predicate==='spouse_of'));
assert(ix.matchPeople('Daniel',{year:1817}).some(p=>p.id===role96(dan106,'prospective_groom').person_id));
const jak106=bn106row('PDF page 4','left row 2');
assert(role96(jak106,'prospective_groom').person_id.startsWith('8896bd97'));
assert(role96(jak106,'groom_father').name_as_written.includes('Iwaszka'));
assert(ix.records.get(jak106.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'&&f.value_normalized==='1817-11-25'));
const cantor106=ix.profile('a609298f-6626-582d-bb6e-39d1364e9585');
assert.equal(cantor106.timeline.filter(e=>e.role==='godfather').length,11);
assert(cantor106.timeline.some(e=>e.role==='father'&&e.date_normalized==='1837-01-13'));
assert(cantor106.timeline.some(e=>e.role==='godfather'&&e.date_normalized==='1840-03-29'));
assert(d.people.some(p=>p.id.startsWith('55c12f2f')));
console.log('Marriage banns remain separate from completed weddings; prior spouse, corroborated identities, non-marriage, and eleven documented cantor sponsor observations verified.');
const bn107=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 5','PDF page 6','PDF page 7'].includes(r.page_locator));
assert.equal(bn107.length,21);
const bne107=d.events.filter(e=>e.event_type==='marriage_banns'&&bn107.some(r=>r.id===e.source_record_id));
assert.equal(bne107.length,21);
assert(!d.relationships.some(r=>r.predicate==='spouse_of'&&bn107.some(b=>b.id===r.record_id)));
const bn107row=(page,row)=>bne107.find(e=>bn107.some(r=>r.id===e.source_record_id&&r.row_locator===row&&r.page_locator===page));
const bok107=bn107row('PDF page 5','left row 1'),bok2107=bn107row('PDF page 5','left row 2');
assert.equal(role96(bok107,'prospective_groom').person_id,role96(bok2107,'prospective_groom').person_id);
assert.equal(role96(bok107,'groom_father').person_id,role96(bok2107,'groom_father').person_id);
assert.notEqual(role96(bok107,'prospective_bride').person_id,role96(bok2107,'prospective_bride').person_id);
assert(ix.records.get(bok107.source_record_id).fields.some(f=>f.field_key==='annotation'&&f.value_as_written.includes('Nie zgodzili')));
assert(ix.records.get(bok2107.source_record_id).fields.some(f=>f.field_key==='reported_wedding_place'&&f.value_normalized==='Dublany'));
const and107=bn107row('PDF page 5','right row 2');
assert(role96(and107,'prospective_groom').person_id.startsWith('f870a234'));
assert(role96(and107,'prospective_bride').person_id.startsWith('c83a6030'));
assert(role96(and107,'bride_prior_spouse').person_id.startsWith('c6a4be24'));
const roman107=bn107row('PDF page 6','left row 2');
assert(role96(roman107,'prospective_bride').person_id.startsWith('259e5e59'));
assert(role96(roman107,'bride_prior_spouse').name_as_written.includes('Iwacha'));
const t107=bn107row('PDF page 7','right row 2');
assert(role96(t107,'prospective_groom').person_id.startsWith('2001a93b'));
assert.equal(role96(t107,'prospective_groom').age_literal,'36');
assert.equal(role96(t107,'prospective_bride').age_literal,'27');
const heryk107=bn107row('PDF page 7','right row 3');
assert(role96(heryk107,'prospective_groom').person_id.startsWith('8d39a061'));
assert(!role96(heryk107,'prospective_groom').person_id.startsWith('cf24bea3'));
console.log('1818–1820 banns: cancelled and subsequent proposals, named former spouses, original marriage corroboration, ages and conflicting namesakes verified.');
const bn108=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 8','PDF page 9','PDF page 10'].includes(r.page_locator));
assert.equal(bn108.length,23);
const bne108=d.events.filter(e=>e.event_type==='marriage_banns'&&bn108.some(r=>r.id===e.source_record_id));
const wed108=d.events.filter(e=>e.event_type==='marriage'&&bn108.some(r=>r.id===e.source_record_id));
assert.equal(bne108.length,23);assert.equal(wed108.length,8);
assert.equal(d.relationships.filter(r=>r.predicate==='spouse_of'&&bn108.some(b=>b.id===r.record_id)).length,8);
for(const e of wed108){assert(role96(e,'groom'));assert(role96(e,'bride'));assert(!role96(e,'prospective_groom'));}
for(const [rid,date] of [['8d93a93b-7bdf-5dca-b508-eac9b9cfedbf','1820-02-13'],['e885d133-d5b2-533b-bd49-9c1af0dec292','1820-11-12'],['5524aefa-1d69-5ca0-840a-a974e2a0d4a5','1820-11-12'],['9c8657f2-6730-5bd1-9918-15529219986a','1820-11-12']]){
 const e=d.events.find(e=>e.source_record_id===rid&&e.event_type==='marriage');assert.equal(e.date_normalized,date);assert(e.date_original.includes('obscur'));
 const r=ix.records.get(rid),second=r.fields.find(f=>f.field_key==='marriage_date_banns_record').value_normalized;
 assert(bn108.some(b=>b.id===second));assert(r.fields.some(f=>f.field_key==='marriage_date_banns_source'&&f.value_normalized.includes('#page=')));
 const g=gedcom(d,role96(e,'groom').person_id);assert(g.includes('Wedding date supplied by the explicitly recorded outcome in the banns register.'));
}
const ev108=wed108.find(e=>e.date_normalized==='1821-06-03');assert(role96(ev108,'bride').person_id.startsWith('59430b46'));assert(role96(ev108,'groom').person_id.startsWith('2420294e'));
const eva108=ix.profile(role96(ev108,'bride').person_id);assert(eva108.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized.startsWith('1815')));assert(eva108.timeline.some(e=>e.role==='mother'&&e.date_normalized?.startsWith('1836')));
const afia108=bne108.find(e=>bn108.some(r=>r.id===e.source_record_id&&r.page_locator==='PDF page 10'&&r.row_locator==='right row 3'));assert(role96(afia108,'prospective_bride').name_as_written.includes('Afia'));assert(!wed108.some(e=>e.source_record_id===afia108.source_record_id));
console.log('1820 recovered dates with dual citations, eight explicitly completed 1821–22 weddings, cancelled and unconfirmed proposals, and Eva Udiak’s two marriages verified.');
const bn109=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 11','PDF page 12','PDF page 13'].includes(r.page_locator));
assert.equal(bn109.length,26);
const bne109=d.events.filter(e=>e.event_type==='marriage_banns'&&bn109.some(r=>r.id===e.source_record_id));
const wed109=d.events.filter(e=>e.event_type==='marriage'&&bn109.some(r=>r.id===e.source_record_id));
assert.equal(bne109.length,26);assert.equal(wed109.length,6);
const row109=(page,row)=>bne109.find(e=>bn109.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const lew109=row109('PDF page 11','right row 2');
assert(role96(lew109,'prospective_groom').person_id.startsWith('33a9dcfd'));
assert(role96(lew109,'prospective_bride').person_id.startsWith('16119355'));
assert(!wed109.some(e=>e.source_record_id===row109('PDF page 11','left row 1').source_record_id));
const tym109=row109('PDF page 11','right row 3');
assert(role96(tym109,'prospective_groom').person_id.startsWith('e86a5acb'));
assert(role96(tym109,'prospective_bride').person_id.startsWith('de3d1703'));
assert(ix.profile(role96(tym109,'prospective_groom').person_id).timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1822-10-03'));
const steb109=row109('PDF page 11','right row 4');
assert(role96(steb109,'prospective_groom').person_id.startsWith('7b533253'));
assert(role96(steb109,'prospective_bride').person_id.startsWith('811a5d04'));
assert(role96(steb109,'groom_father').person_id.startsWith('519bf5fe'));
assert(role96(steb109,'bride_father').person_id.startsWith('2ed5a3df'));
const jan109=row109('PDF page 12','right row 1');
assert(role96(jan109,'prospective_bride').person_id.startsWith('6fa0138a'));
assert(role96(jan109,'bride_father').person_id.startsWith('44b59f11'));
assert(!wed109.some(e=>e.source_record_id===jan109.source_record_id));
const maria1806=d.people.find(p=>p.id.startsWith('65344765'));assert(ix.profile(maria1806.id).timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1806-12-19'));
const was109=row109('PDF page 13','left row 5');
assert(role96(was109,'prospective_groom').person_id.startsWith('473cbf1e'));
assert(role96(was109,'prospective_bride').person_id.startsWith('3556dc6d'));
assert(ix.profile(role96(was109,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1840-05-24'));
assert(ix.profile(role96(was109,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage_banns'&&e.date_normalized==='1820-05-21'));
assert(!wed109.some(e=>e.source_record_id===was109.source_record_id));
const panko109=row109('PDF page 13','right row 4');assert(role96(panko109,'prospective_groom').person_id.startsWith('442eb744'));assert(role96(panko109,'prospective_bride').person_id.startsWith('2b54b05d'));assert(!wed109.some(e=>e.source_record_id===panko109.source_record_id));
console.log('1822–1824 banns, six explicit wedding outcomes, priest’s two Maria daughters, widower life histories and Necypor household reconciliations verified.');
const bn110=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 14','PDF page 15','PDF page 16'].includes(r.page_locator));
assert.equal(bn110.length,27);
const bne110=d.events.filter(e=>e.event_type==='marriage_banns'&&bn110.some(r=>r.id===e.source_record_id));
const wed110=d.events.filter(e=>e.event_type==='marriage'&&bn110.some(r=>r.id===e.source_record_id));
assert.equal(bne110.length,27);assert.equal(wed110.length,1);
const row110=(page,row)=>bne110.find(e=>bn110.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const ray110=row110('PDF page 15','left row 3');
assert(role96(ray110,'prospective_bride').person_id.startsWith('c9d240b3'));
assert(role96(ray110,'prospective_groom').person_id.startsWith('fafdb4b1'));
assert(role96(ray110,'bride_father').person_id.startsWith('92672996'));
assert(role96(ray110,'groom_father').person_id.startsWith('f469f31a'));
const rayP110=ix.profile(role96(ray110,'prospective_bride').person_id);
assert(rayP110.timeline.some(e=>e.role==='child'&&e.date_normalized==='1807-06-11'));
assert(rayP110.timeline.some(e=>e.role==='mother'&&e.date_normalized==='1828-01-22'));
const nec110=wed110[0];assert.equal(nec110.date_normalized,'1826-02-12');
assert(role96(nec110,'groom').person_id.startsWith('b657dfb4'));
assert(role96(nec110,'bride').person_id.startsWith('c78cfdd0'));
const mi110=row110('PDF page 15','right row 2');
assert(role96(mi110,'prospective_bride').person_id.startsWith('84855cf3'));
assert(role96(mi110,'prospective_groom').person_id.startsWith('cbdb0f02'));
assert(ix.profile(role96(mi110,'prospective_bride').person_id).timeline.some(e=>e.role==='child'&&e.date_normalized==='1809-04-17'));
assert(ix.profile(role96(mi110,'prospective_bride').person_id).timeline.some(e=>e.role==='mother'&&e.date_normalized==='1840-01-27'));
const dr110=row110('PDF page 15','left row 4'),dr2110=row110('PDF page 15','right row 5');
assert.equal(role96(dr110,'prospective_groom').person_id,role96(dr2110,'prospective_groom').person_id);
assert.equal(role96(dr110,'prospective_bride').person_id,role96(dr2110,'prospective_bride').person_id);
assert.equal(row110('PDF page 14','right row 3').date_normalized,'1824');
assert(ix.records.get(row110('PDF page 14','right row 2').source_record_id).fields.some(f=>f.field_key==='reported_wedding_place'&&f.value_normalized==='Mosty'));
assert(!wed110.some(e=>e.source_record_id===row110('PDF page 16','right row 2').source_record_id));
assert(d.people.some(p=>p.id.startsWith('e4b668fa'))&&d.people.some(p=>p.id.startsWith('7c594f0c')));
console.log('1824–1826 banns, direct Pinczak sibling, third Necypor marriage, interrupted proposals, unresolved dates and distinct Necypor households verified.');
const bn111=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 17','PDF page 18','PDF page 19'].includes(r.page_locator));
assert.equal(bn111.length,23);
const bne111=d.events.filter(e=>e.event_type==='marriage_banns'&&bn111.some(r=>r.id===e.source_record_id));
assert.equal(bne111.length,23);assert(!d.events.some(e=>e.event_type==='marriage'&&bn111.some(r=>r.id===e.source_record_id)));
const row111=(page,row)=>bne111.find(e=>bn111.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const bas111=row111('PDF page 19','right row 3');
assert(role96(bas111,'prospective_groom').person_id.startsWith('3eabe87d'));
assert(role96(bas111,'prospective_bride').person_id.startsWith('6d197576'));
assert(role96(bas111,'groom_father').person_id.startsWith('f6d58b24'));
assert(role96(bas111,'bride_father').person_id.startsWith('d95a4742'));
const bi111=row111('PDF page 18','left row 2');
assert(role96(bi111,'prospective_groom').person_id.startsWith('e32c4294'));
assert(role96(bi111,'prospective_bride').person_id.startsWith('76908bf1'));
const biP111=ix.profile(role96(bi111,'prospective_bride').person_id);
assert(biP111.timeline.some(e=>e.house_number_original==='173'&&e.date_normalized==='1833-02-16'));
assert(biP111.timeline.some(e=>e.house_number_original==='113'&&e.date_normalized==='1839-02-23'));
assert(biP111.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1844-05-28'));
const kas111=row111('PDF page 18','left row 3');
assert(role96(kas111,'prospective_groom').person_id.startsWith('bb85a9f0'));
assert(role96(kas111,'prospective_bride').person_id.startsWith('c302efbc'));
assert(role96(kas111,'groom_father').person_id.startsWith('96048a5b'));
const kal111=row111('PDF page 17','right row 3');
assert(role96(kal111,'prospective_groom').person_id.startsWith('95118694'));
assert(ix.profile(role96(kal111,'prospective_groom').person_id).timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1826-09-02'));
const tan111=row111('PDF page 17','left row 3');assert(role96(tan111,'prospective_bride').person_id.startsWith('0158eea7'));
assert(ix.profile(role96(tan111,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage_banns'&&e.date_normalized==='1826-02-05'));
const woy111=row111('PDF page 19','left row 2');assert(role96(woy111,'prospective_groom').person_id.startsWith('e1a2bdd4'));assert(role96(woy111,'prospective_bride').person_id.startsWith('77bba0f2'));
console.log('1826–1828 banns, h81 ancestral family, documented cross-house moves, Kalamon widower sequence and prospective relationships verified.');
const bn112=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 20','PDF page 21','PDF page 22'].includes(r.page_locator));
assert.equal(bn112.length,26);
const bne112=d.events.filter(e=>e.event_type==='marriage_banns'&&bn112.some(r=>r.id===e.source_record_id));
assert.equal(bne112.length,26);assert(!d.events.some(e=>e.event_type==='marriage'&&bn112.some(r=>r.id===e.source_record_id)));
const row112=(page,row)=>bne112.find(e=>bn112.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const lew112=row112('PDF page 20','left row 2');
assert(role96(lew112,'prospective_groom').person_id.startsWith('dfab1136'));
assert(role96(lew112,'prospective_bride').person_id.startsWith('be12ba83'));
assert(role96(lew112,'bride_father').person_id.startsWith('ad0f23c2'));
const tek112=ix.profile(role96(lew112,'prospective_bride').person_id);
assert(tek112.timeline.some(e=>e.role==='child'&&e.date_normalized==='1807-11-29'));
assert(tek112.timeline.some(e=>e.role==='mother'&&e.date_normalized==='1841-11-21'&&e.house_number_original==='41'));
const pel112=ix.profile('e6100f51-2e29-5b0a-a2a5-01d3329cb0e9');
assert(pel112.timeline.some(e=>e.role==='child'&&e.date_normalized==='1799-04-18'&&e.house_number_original==='11'));
assert(pel112.timeline.some(e=>e.role==='mother'&&e.date_normalized==='1831-06-20'));
const bar112=row112('PDF page 21','left row 1');
assert(!role96(bar112,'prospective_bride').person_id.startsWith('e6100f51'));
assert(!role96(bar112,'prospective_groom').person_id.startsWith('5df8f4cf'));
const pin112=row112('PDF page 21','left row 4');
assert(role96(pin112,'prospective_groom').person_id.startsWith('8be3deee'));
assert(role96(pin112,'prospective_bride').person_id.startsWith('fed2335e'));
assert(ix.profile(role96(pin112,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1837-02-26'));
assert(d.people.some(p=>p.id.startsWith('295aa15d'))&&d.people.some(p=>p.id.startsWith('2253855e')));
const ter112=row112('PDF page 22','left row 3');assert(role96(ter112,'prospective_groom').person_id.startsWith('58d25ae1'));assert(role96(ter112,'prospective_bride').person_id.startsWith('efac32b7'));
const cancelled112=row112('PDF page 22','right row 2');assert(ix.records.get(cancelled112.source_record_id).fields.some(f=>f.field_key==='annotation'&&f.value_as_written.includes('Niezgodzili')));
console.log('1829–1831 banns, Pelagia and Tekla Hruszczak siblings, cross-house records, explicit cancellation and widower history verified.');
const bn113=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 23','PDF page 24','PDF page 25'].includes(r.page_locator));
assert.equal(bn113.length,31);
const bne113=d.events.filter(e=>e.event_type==='marriage_banns'&&bn113.some(r=>r.id===e.source_record_id));
assert.equal(bne113.length,31);assert(!d.events.some(e=>e.event_type==='marriage'&&bn113.some(r=>r.id===e.source_record_id)));
const row113=(page,row)=>bne113.find(e=>bn113.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const ray113=row113('PDF page 23','right row 4');
assert(role96(ray113,'prospective_bride').person_id.startsWith('c9d240b3'));
assert(role96(ray113,'bride_prior_spouse').person_id.startsWith('fafdb4b1'));
const pelD113=ix.profile('ad0f23c2-f0e3-55e8-ab56-32ae8c0761fd');
assert(pelD113.timeline.some(e=>e.role==='deceased'&&e.date_normalized==='1825-01-04'&&e.house_number_original==='11'));
const pelM113=ix.profile('0231eee0-e07f-5c12-8b4c-fd7c6750b8d0');
assert(pelM113.timeline.some(e=>e.role==='deceased'&&e.date_normalized==='1828-12-08'&&e.house_number_original==='11'));
assert(d.people.some(p=>p.id.startsWith('ea1bd6d0'))); // h15 maiden-name lead is still separate
const har113=row113('PDF page 23','right row 3');
assert(role96(har113,'prospective_groom').person_id.startsWith('3338048b'));
assert(role96(har113,'prospective_bride').person_id.startsWith('14e26953'));
assert(role96(har113,'bride_father').person_id.startsWith('d95a4742'));
const and113=row113('PDF page 23','right row 2');assert(role96(and113,'prospective_groom').person_id.startsWith('32d0bae9'));
assert(d.people.some(p=>p.id.startsWith('4e5c746b'))); // earlier Andrus son Fedka
const reg113=row113('PDF page 25','right row 4');
assert(role96(reg113,'prospective_bride').person_id.startsWith('5648cc35'));
assert(role96(reg113,'bride_father').person_id.startsWith('f6d58b24'));
const eva113=row113('PDF page 25','right row 5');
assert(role96(eva113,'prospective_bride').person_id.startsWith('4b97067f'));
assert(ix.records.get(eva113.source_record_id).fields.some(f=>f.field_key==='bride'&&f.value_as_written.includes('continued on PDF page 26')));
console.log('1831–1833 banns, Hruszczak parental deaths, Jaryna widowhood, ancestral sibling households and continuation across pages verified.');
const bn114=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 26','PDF page 27','PDF page 28'].includes(r.page_locator));
assert.equal(bn114.length,25);
const bne114=d.events.filter(e=>e.event_type==='marriage_banns'&&bn114.some(r=>r.id===e.source_record_id));
assert.equal(bne114.length,25);assert(!d.events.some(e=>e.event_type==='marriage'&&bn114.some(r=>r.id===e.source_record_id)));
const row114=(page,row)=>bne114.find(e=>bn114.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const direct114=row114('PDF page 27','right row 2');
assert.equal(direct114.date_normalized,'1833-11-07');
assert(role96(direct114,'prospective_groom').person_id.startsWith('93049d40'));
assert(role96(direct114,'prospective_bride').person_id.startsWith('122a63b2'));
assert(role96(direct114,'groom_father').person_id.startsWith('92672996'));
assert(role96(direct114,'bride_father').person_id.startsWith('d95a4742'));
assert(ix.profile(role96(direct114,'prospective_bride').person_id).timeline.some(e=>e.role==='child'&&e.date_normalized==='1816-01-01'&&e.house_number_original==='39'));
const af114=d.people.find(p=>p.id.startsWith('14e26953'));
assert(ix.profile(af114.id).timeline.some(e=>e.role==='child'&&e.date_normalized==='1810-03-01'));
const bok114=row114('PDF page 26','right row 1');
assert(role96(bok114,'prospective_bride').person_id.startsWith('463fea85'));
assert(ix.profile(role96(bok114,'prospective_bride').person_id).timeline.some(e=>e.role==='child'&&e.date_normalized==='1817-11-23'));
const fr114=row114('PDF page 26','left row 1');
assert(role96(fr114,'prospective_bride').person_id.startsWith('33373848'));
assert(role96(fr114,'bride_father').person_id.startsWith('147bb8df'));
assert.equal(ix.profile('646e2a00-8d7a-5660-b347-df7c4e281163').id,'f2a25e2b-3ebe-559c-bf30-5f1c109a0d26'); // 1850 birth pedigrees corroborate this exact Wozniak identity; old URL resolves
assert.notEqual(row114('PDF page 27','left row 2').source_record_id,row114('PDF page 27','left row 3').source_record_id);
const hru114=row114('PDF page 28','left row 4'),hru114b=row114('PDF page 28','left row 5');
assert.notEqual(role96(hru114,'prospective_bride').person_id,role96(hru114b,'prospective_bride').person_id);
const cancel114=row114('PDF page 28','right row 4');assert.equal(cancel114.date_normalized,'1834');assert(ix.records.get(cancel114.source_record_id).fields.some(f=>f.field_key==='annotation'&&f.value_as_written.includes('Niezgodzili')));
console.log('1833–1834 banns, direct Pinczak–Czayka marriage announcement, h39 birth continuity, Xenia birth, and distinct cancelled proposals verified.');
const bn116=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 29','PDF page 30','PDF page 31'].includes(r.page_locator));
assert.equal(bn116.length,21);
const bne116=d.events.filter(e=>e.event_type==='marriage_banns'&&bn116.some(r=>r.id===e.source_record_id));
assert.equal(bne116.length,21);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn116.some(r=>r.id===e.source_record_id)));
const row116=(page,row)=>bne116.find(e=>bn116.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const kry116=row116('PDF page 29','right row 1'),and116=row116('PDF page 30','right row 3');
assert(role96(kry116,'prospective_groom').person_id.startsWith('34a625be'));
assert(role96(kry116,'prospective_bride').person_id.startsWith('339affef'));
assert(role96(and116,'prospective_groom').person_id.startsWith('3bdff899'));
assert.equal(role96(kry116,'bride_father').person_id,role96(and116,'groom_father').person_id);
const anna116=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-12-19'&&e.house_number_original==='172');
const john116=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-03-29'&&e.house_number_original==='77');
assert.equal(role96(anna116,'maternal_grandfather_reference').person_id,role96(john116,'paternal_grandfather_reference').person_id);
assert.equal(role96(anna116,'maternal_grandmother_reference').person_id,role96(john116,'paternal_grandmother_reference').person_id);
const johnBap116=d.events.find(e=>e.source_record_id===john116.source_record_id&&e.event_type==='baptism');
assert.equal(role96(johnBap116,'godmother').name_as_written,'Martha Hudyma');
assert.notEqual(role96(johnBap116,'godmother').person_id,role96(kry116,'prospective_bride').person_id); // plausible but not proven sponsor identification
const cancel116=row114('PDF page 28','right row 4'),anton116=row116('PDF page 29','left row 1'),kaska116=row116('PDF page 29','right row 3');
assert.equal(role96(cancel116,'prospective_groom').person_id,role96(anton116,'prospective_groom').person_id);
assert.equal(role96(cancel116,'prospective_bride').person_id,role96(kaska116,'prospective_bride').person_id);
assert.notEqual(role96(anton116,'prospective_bride').person_id,role96(kaska116,'prospective_bride').person_id);
assert.notEqual(role96(anton116,'prospective_groom').person_id,role96(kaska116,'prospective_groom').person_id);
const paw116=row116('PDF page 30','right row 4');
assert(role96(paw116,'prospective_groom').person_id.startsWith('958c975a'));
assert(role96(paw116,'prospective_bride').person_id.startsWith('99c5a463'));
assert(role96(paw116,'bride_prior_spouse').person_id.startsWith('24f6fa6d'));
assert(ix.profile(role96(paw116,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1835-05-28'));
const myk116=row116('PDF page 31','left row 2');
assert(role96(myk116,'prospective_groom').person_id.startsWith('7c594f0c'));
assert(role96(myk116,'prospective_bride').person_id.startsWith('ea113dab'));
assert(ix.profile(role96(myk116,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1835-11-22'));
const woy116=row116('PDF page 31','left row 4');
assert(!role96(woy116,'prospective_groom').person_id.startsWith('4d8fa1b5'));
assert(!role96(woy116,'prospective_bride').person_id.startsWith('77f739d3'));
assert.equal(and116.date_normalized,'1835-02');
console.log('1834–1835 banns, h77/h172 sibling kinship, distinct likely godparent, cancelled proposals, widow remarriage history and conflicting namesakes verified.');
const bn117=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 32','PDF page 33','PDF page 34'].includes(r.page_locator));
assert.equal(bn117.length,19);
const bne117=d.events.filter(e=>e.event_type==='marriage_banns'&&bn117.some(r=>r.id===e.source_record_id));
assert.equal(bne117.length,19);assert(!d.events.some(e=>e.event_type==='marriage'&&bn117.some(r=>r.id===e.source_record_id)));
const row117=(page,row)=>bne117.find(e=>bn117.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const soldier117=row117('PDF page 33','left row 4'),widow117=row117('PDF page 34','right row 2');
assert(role96(soldier117,'prospective_groom').person_id.startsWith('9fd4e768'));
assert(role96(soldier117,'bride_prior_spouse').person_id.startsWith('8be3deee'));
assert.equal(role96(soldier117,'prospective_bride').person_id,role96(widow117,'prospective_bride').person_id);
assert.equal(role96(widow117,'prospective_bride').age_literal,'34');assert.equal(role96(widow117,'prospective_groom').age_literal,'26');
const wHome117=d.house_observations.filter(h=>h.event_id===widow117.id);
assert.equal(wHome117.length,2);
const gHome117=wHome117.find(h=>h.role==='prospective_groom'),bHome117=wHome117.find(h=>h.role==='prospective_bride');
assert.equal(gHome117.number_literal,'168');assert.equal(bHome117.number_literal,'50');
assert.equal(ix.houses.get(gHome117.designation_id).locality_scope,'Voloshcha');
assert.deepEqual(ix.profile(role96(widow117,'prospective_groom').person_id).timeline.find(e=>e.id===widow117.id).house_associations.map(h=>h.number_literal),['168']);
assert.deepEqual(ix.profile(role96(widow117,'prospective_bride').person_id).timeline.find(e=>e.id===widow117.id).house_associations.map(h=>h.number_literal),['50']);
const gTimeline117=ix.houseTimeline(gHome117.designation_id).timeline.find(o=>o.event_id===widow117.id);
assert.equal(gTimeline117.associated_participants.length,1);assert.equal(gTimeline117.associated_participants[0].role,'prospective_groom');
const may117=row117('PDF page 34','right row 4');
const mh117=d.house_observations.filter(h=>h.event_id===may117.id).map(h=>[h.role,h.number_literal,ix.houses.get(h.designation_id).locality_scope]);
assert(mh117.some(([r,n,l])=>r==='prospective_groom'&&n==='8'&&l==='Maynicza'));
assert(mh117.some(([r,n,l])=>r==='prospective_bride'&&n==='151'&&l==='Voloshcha'));
assert.notEqual(role96(may117,'bride_father').person_id, d.people.find(p=>p.id.startsWith('1b5559c3')).id);
const skr117=row117('PDF page 34','left row 3');
assert(role96(skr117,'prospective_groom').person_id.startsWith('76aa1c5c'));
assert(role96(skr117,'prospective_bride').person_id.startsWith('ee07ffc6'));
assert(role96(skr117,'bride_mother').person_id.startsWith('f24949e1'));
assert.equal(role96(skr117,'prospective_groom').age_literal,'26');assert.equal(role96(skr117,'prospective_bride').age_literal,'20');
const tan117=row117('PDF page 34','right row 5');
assert(role96(tan117,'prospective_bride').person_id.startsWith('b57985fd'));
assert(ix.records.get(tan117.source_record_id).fields.some(f=>f.field_key==='banns_3'&&f.value_as_written==='21 May'));
assert(ix.profile(role96(tan117,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1837-05-20'));
console.log('1835–1837 banns, age fields, role-specific houses/localities, distinct conflicting father and widow remarriage chronology verified.');
const bn118=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 35','PDF page 36','PDF page 37'].includes(r.page_locator));
assert.equal(bn118.length,23);
const bne118=d.events.filter(e=>e.event_type==='marriage_banns'&&bn118.some(r=>r.id===e.source_record_id));
assert.equal(bne118.length,23);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn118.some(r=>r.id===e.source_record_id)));
const row118=(page,row)=>bne118.find(e=>bn118.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const cop118=row118('PDF page 35','left row 2');
assert(ix.records.get(cop118.source_record_id).fields.some(f=>f.field_key==='reported_wedding_outcome'&&f.value_normalized==='married_date_not_stated'));
assert(!ix.records.get(cop118.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
assert(role96(cop118,'prospective_groom').person_id.startsWith('d8fd6f6c'));
assert(role96(cop118,'prospective_bride').person_id.startsWith('d55388d4'));
assert.notEqual(row118('PDF page 35','left row 3').source_record_id,row118('PDF page 35','left row 4').source_record_id);
const alias118=row118('PDF page 35','left row 3');
assert(role96(alias118,'prospective_groom').person_id.startsWith('ce64574d'));
assert.notEqual(role96(alias118,'bride_father').person_id,d.people.find(p=>p.id.startsWith('a425dd2f')).id);
const kas118=row118('PDF page 35','right row 2');
assert(role96(kas118,'prospective_bride').person_id.startsWith('31623dce'));
assert.equal(role96(kas118,'bride_father').person_id,role96(row117('PDF page 33','left row 2'),'bride_father').person_id);
const eva118=row118('PDF page 36','right row 2'),onuf118=row118('PDF page 36','right row 3');
assert.equal(role96(eva118,'bride_father').person_id,role96(onuf118,'groom_father').person_id);
assert(role96(eva118,'prospective_bride').person_id.startsWith('157aaae1'));
assert(d.house_observations.some(h=>h.event_id===eva118.id&&h.role==='prospective_bride'&&h.number_literal==='89'));
const ter118=row118('PDF page 37','right row 4');
assert.equal(role96(ter118,'prospective_bride').age_literal,'20');
assert.equal(role96(ter118,'prospective_groom').age_literal,'22');
assert(role96(ter118,'prospective_groom').person_id.startsWith('39309dd0'));
assert(ix.profile(role96(ter118,'prospective_groom').person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1839-08-09'));
assert(ix.profile(role96(ter118,'prospective_groom').person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1842-08-09'));
const damaged118=row118('PDF page 37','left row 1');
assert(!role96(damaged118,'prospective_groom').person_id.startsWith('5132e2d8'));
assert(!role96(damaged118,'prospective_bride').person_id.startsWith('54f43f85'));
console.log('1837–1838 banns, undated explicit married outcomes, exact age/house links, repeated ordinals, sibling father evidence and two birth households verified.');
const bn119=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 38','PDF page 39','PDF page 40'].includes(r.page_locator));
assert.equal(bn119.length,20);
const bne119=d.events.filter(e=>e.event_type==='marriage_banns'&&bn119.some(r=>r.id===e.source_record_id));
assert.equal(bne119.length,20);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn119.some(r=>r.id===e.source_record_id)));
const row119=(page,row)=>bne119.find(e=>bn119.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const hel119=row119('PDF page 40','left row 2');
assert(role96(hel119,'prospective_bride').person_id.startsWith('a08b62c2'));
assert(role96(hel119,'bride_father').person_id.startsWith('33e8c00c'));
assert.equal(role96(hel119,'prospective_bride').age_literal,'19');
assert.equal(role96(hel119,'prospective_groom').age_literal,'25');
assert(ix.records.get(hel119.source_record_id).fields.some(f=>f.field_key==='reported_wedding_outcome'&&f.value_normalized==='married_date_not_stated'));
assert(!ix.records.get(hel119.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
const hehomes119=d.house_observations.filter(h=>h.event_id===hel119.id);
assert(hehomes119.some(h=>h.role==='prospective_bride'&&h.number_literal==='99'));
assert(hehomes119.some(h=>h.role==='prospective_groom'&&h.number_literal==='126'));
const helprof119=ix.profile(role96(hel119,'prospective_bride').person_id);
assert(helprof119.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1821-02-12'));
assert(helprof119.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1840-02-23'));
const anna119=row119('PDF page 38','right row 4');
assert(role96(anna119,'prospective_bride').person_id.startsWith('fe01f2ed'));
assert(ix.profile(role96(anna119,'prospective_bride').person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1820-09-26'));
assert(ix.profile(role96(anna119,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1839-02-10'));
const crossed119=row119('PDF page 39','right row 1');
assert.equal(crossed119.date_normalized,'1839');
assert(!d.house_observations.some(h=>h.event_id===crossed119.id));
assert(!ix.records.get(crossed119.source_record_id).fields.some(f=>f.field_key==='reported_wedding_outcome'||f.field_key==='reported_wedding_date'));
console.log('1838–1840 banns, Helena Terszak and Anna Czayka linked to documented births and marriages, uncertain crossed-out row preserved without invented date, outcome or house verified.');
const bn120=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 41','PDF page 42','PDF page 43'].includes(r.page_locator));
assert.equal(bn120.length,19);
const bne120=d.events.filter(e=>e.event_type==='marriage_banns'&&bn120.some(r=>r.id===e.source_record_id));
assert.equal(bne120.length,19);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn120.some(r=>r.id===e.source_record_id)));
const row120=(page,row)=>bne120.find(e=>bn120.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const wid120=row120('PDF page 41','right row 2');
assert(role96(wid120,'prospective_bride').person_id.startsWith('73bdedd2'));
assert(role96(wid120,'bride_prior_spouse').person_id.startsWith('27cc667e'));
assert(ix.profile(role96(wid120,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1837-02-26'));
assert(ix.profile(role96(wid120,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1840-05-24'));
const jawAnna120=row120('PDF page 41','right row 3'),jawMaria120=row120('PDF page 42','left row 3');
assert.equal(role96(jawAnna120,'bride_father').person_id,role96(jawMaria120,'bride_father').person_id);
assert.notEqual(role96(jawAnna120,'prospective_bride').person_id,role96(jawMaria120,'prospective_bride').person_id);
const h65120=row120('PDF page 43','right row 2');
assert(role96(h65120,'prospective_groom').person_id.startsWith('25eb8f0d'));
assert(ix.profile(role96(h65120,'prospective_groom').person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1820-01-15'));
assert(ix.profile(role96(h65120,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1841-02-15'));
const sameSurname120=row120('PDF page 43','left row 2');
assert.notEqual(role96(sameSurname120,'groom_father').person_id,role96(sameSurname120,'bride_father').person_id);
const correction120=row120('PDF page 43','right row 1');
assert(d.house_observations.some(h=>h.event_id===correction120.id&&h.number_literal==='106'&&h.role==='prospective_groom'));
assert(!d.house_observations.some(h=>h.event_id===correction120.id&&h.role==='prospective_bride'));
console.log('1840–1841 banns: explicit prior spouse, two sisters with same father, distinct 1820 Necypor at h65, same-surname proposal without inferred kinship, and uncertain corrected house verified.');
const bn121=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 44','PDF page 45','PDF page 46'].includes(r.page_locator));
assert.equal(bn121.length,22);
const bne121=d.events.filter(e=>e.event_type==='marriage_banns'&&bn121.some(r=>r.id===e.source_record_id));
assert.equal(bne121.length,22);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn121.some(r=>r.id===e.source_record_id)));
const row121=(page,row)=>bne121.find(e=>bn121.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
for(const b of [row121('PDF page 46','left row 1'),row121('PDF page 46','right row 2')]){
 assert(ix.records.get(b.source_record_id).fields.some(f=>f.field_key==='reported_wedding_outcome'&&f.value_normalized==='married_date_not_stated'));
 assert(!ix.records.get(b.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
}
const cancelled121=row121('PDF page 44','right row 1'),later121=row121('PDF page 46','right row 3');
assert.equal(role96(cancelled121,'prospective_groom').person_id,role96(later121,'prospective_groom').person_id);
assert.notEqual(role96(cancelled121,'prospective_bride').person_id,role96(later121,'prospective_bride').person_id);
assert.notEqual(role96(cancelled121,'bride_father').person_id,role96(later121,'bride_father').person_id);
assert(!ix.records.get(cancelled121.source_record_id).fields.some(f=>f.field_key==='reported_wedding_outcome'));
assert(ix.profile(role96(later121,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1842-11-17'));
const widow121=row121('PDF page 46','left row 2');
assert(role96(widow121,'bride_prior_spouse').person_id.startsWith('b6f37e27'));
assert(role96(widow121,'prospective_bride').person_id.startsWith('8e79e886'));
assert(ix.profile(role96(widow121,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1842-06-19'));
const n121=row121('PDF page 44','right row 3');
assert.notEqual(role96(n121,'groom_father').person_id,role96(n121,'bride_father').person_id);
console.log('1841–1842 banns, alternate undated marriage annotations, crossed-out proposal and later marriage, distinct conflicting fathers, named deceased spouses, and same-surname separate households verified.');
const bn122=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 47','PDF page 48','PDF page 49'].includes(r.page_locator));
assert.equal(bn122.length,22);
const bne122=d.events.filter(e=>e.event_type==='marriage_banns'&&bn122.some(r=>r.id===e.source_record_id));
assert.equal(bne122.length,22);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn122.some(r=>r.id===e.source_record_id)));
const row122=(page,row)=>bne122.find(e=>bn122.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const pinc122=row122('PDF page 49','right row 3');
assert(role96(pinc122,'prospective_groom').person_id.startsWith('3e16202a'));
assert(role96(pinc122,'groom_father').person_id.startsWith('92672996'));
assert(!role96(pinc122,'prospective_groom').person_id.startsWith('c2accc2c'));
assert(ix.profile(role96(pinc122,'prospective_groom').person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1818-10-20'));
assert(ix.records.get(pinc122.source_record_id).fields.some(f=>f.field_key==='reported_wedding_outcome'&&f.value_normalized==='married_date_not_stated'));
const man122=row122('PDF page 48','right row 3');
assert(ix.records.get(man122.source_record_id).fields.some(f=>f.field_key==='reported_wedding_place'&&f.value_normalized==='Manastyrec'));
assert(ix.records.get(man122.source_record_id).fields.some(f=>f.field_key==='reported_wedding_outcome'&&f.value_normalized==='married_date_not_stated'));
assert(!ix.records.get(man122.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
const old122=row122('PDF page 48','left row 1');
assert(!role96(old122,'prospective_groom').person_id.startsWith('b0b73a86'));
assert(role96(old122,'prospective_bride').person_id.startsWith('0873f629'));
const mak122=row122('PDF page 48','left row 3');
assert(role96(mak122,'prospective_bride').person_id.startsWith('360794b6'));
assert(!role96(mak122,'groom_father').person_id.startsWith('1ecd46c9'));
assert(ix.roleRows.get(mak122.id).some(p=>p.role==='bride_mother'));
assert(!ix.roleRows.get(mak122.id).some(p=>p.role==='bride_father'));
const pew122=row122('PDF page 49','left row 2');
assert(role96(pew122,'prospective_groom').person_id.startsWith('a602b2e0'));
assert(role96(pew122,'groom_father').person_id.startsWith('c76c9218'));
console.log('1842–1843 banns: Pinczak birth and h57 lineage, distinct namesakes, explicit undated church outcome, bride mother only, and conflicting groom names/fathers kept separate verified.');
const bn123=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 50','PDF page 51','PDF page 52'].includes(r.page_locator));
assert.equal(bn123.length,24);
const bne123=d.events.filter(e=>e.event_type==='marriage_banns'&&bn123.some(r=>r.id===e.source_record_id));
assert.equal(bne123.length,24);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn123.some(r=>r.id===e.source_record_id)));
const row123=(page,row)=>bne123.find(e=>bn123.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const bar123=row123('PDF page 52','right row 3');
assert(role96(bar123,'prospective_bride').person_id.startsWith('bbd1acf9'));
assert(role96(bar123,'bride_father').person_id.startsWith('5df8f4cf'));
assert(role96(bar123,'prospective_groom').person_id.startsWith('12e0d1fc'));
assert(ix.profile(role96(bar123,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1846-02-16'));
const wid123=row123('PDF page 52','right row 5');
assert(role96(wid123,'prospective_bride').person_id.startsWith('11f693f0'));
assert(role96(wid123,'bride_prior_spouse').person_id.startsWith('473cbf1e'));
assert(ix.records.get(wid123.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'&&f.value_normalized==='1846-05-17'));
assert(ix.profile(role96(wid123,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1840-05-24'));
const pinc123=row123('PDF page 50','left row 4');
assert(role96(pinc123,'groom_mother').person_id.startsWith('b6b1f39f'));
assert(role96(pinc123,'bride_mother').person_id.startsWith('1bc5d7a7'));
assert(ix.records.get(pinc123.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'&&f.value_normalized==='1844-02-11'));
const conflict123=row123('PDF page 50','left row 3');
assert(ix.records.get(conflict123.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'&&f.value_normalized==='1844-05-11'));
assert(ix.profile(role96(conflict123,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1844-05-14'));
const mom123=row123('PDF page 52','left row 2');
assert(role96(mom123,'bride_mother').person_id.startsWith('723facf9'));
assert(!ix.roleRows.get(mom123.id).some(p=>p.role==='bride_father'));
const paw123=row123('PDF page 51','right row 1');
assert(role96(paw123,'groom_father').person_id.startsWith('a30dd3b1'));
assert(!ix.records.get(paw123.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
const church123=row123('PDF page 51','right row 2');
assert(ix.records.get(church123.source_record_id).fields.some(f=>f.field_key==='reported_wedding_outcome'&&f.value_normalized==='married_date_not_stated'));
console.log('1843–1846 banns: Feuronia Baran confirmed, Terszak widow remarriage and former spouse, four named parents, conflicting event dates, mother-only record and undated church outcome verified.');
const bn124=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 53','PDF page 54'].includes(r.page_locator));
assert.equal(bn124.length,19);
const bne124=d.events.filter(e=>e.event_type==='marriage_banns'&&bn124.some(r=>r.id===e.source_record_id));
assert.equal(bne124.length,19);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn124.some(r=>r.id===e.source_record_id)));
const row124=(page,row)=>bne124.find(e=>bn124.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const anna1846=row124('PDF page 53','right row 1'),anna1848=row124('PDF page 54','right row 4');
assert.equal(role96(anna1846,'prospective_bride').person_id,role96(anna1848,'prospective_bride').person_id);
assert.notEqual(role96(anna1846,'prospective_groom').person_id,role96(anna1848,'prospective_groom').person_id);
assert.equal(role96(anna1846,'bride_maternal_grandfather_reference').person_id,role96(anna1848,'bride_maternal_grandfather_reference').person_id);
assert(ix.profile(role96(anna1848,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1848-02-14'));
const w124=row124('PDF page 54','left row 4');
assert(role96(w124,'bride_prior_spouse').person_id.startsWith('82c143be'));
assert(role96(w124,'groom_maternal_grandfather_reference').person_id.startsWith('fdccd6d6'));
assert(ix.records.get(w124.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'&&f.value_normalized==='1847-04-25'));
for(const row of ['left row 1','left row 6','right row 5']){
 const e=row124('PDF page 54',row);assert(ix.records.get(e.source_record_id).fields.some(f=>f.field_key==='reported_wedding_outcome'&&f.value_normalized==='married_date_not_stated'));
}
console.log('1846–1848 banns: repeated bride, distinct proposal, explicit maternal grandparents, widow continuity and undated wedding outcomes verified.');
const few124=row124('PDF page 54','left row 3');
assert(role96(few124,'prospective_bride').person_id.startsWith('fbea3263'));
assert(role96(few124,'bride_prior_spouse').person_id.startsWith('42bd23fb'));
const fewprofile124=ix.profile(role96(few124,'prospective_bride').person_id);
assert(fewprofile124.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1822-07-10'));
assert(fewprofile124.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1841-11-28'));
assert(fewprofile124.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1847-02-11'));
const bn125=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 55','PDF page 56'].includes(r.page_locator));
assert.equal(bn125.length,27);
const bne125=d.events.filter(e=>e.event_type==='marriage_banns'&&bn125.some(r=>r.id===e.source_record_id));
assert.equal(bne125.length,27);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn125.some(r=>r.id===e.source_record_id)));
const row125=(page,row)=>bne125.find(e=>bn125.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const t125=row125('PDF page 56','left row 2');
assert(role96(t125,'prospective_groom').person_id.startsWith('83b197cb'));
assert.equal(role96(t125,'groom_maternal_grandfather_reference').person_id,ix.profile('646e2a00-8d7a-5660-b347-df7c4e281163').id);
const tprofile125=ix.profile(role96(t125,'prospective_groom').person_id);
assert(tprofile125.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1825-04-17'));
assert(tprofile125.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1849-02-05'));
const stef125=row125('PDF page 56','left row 4');
assert(role96(stef125,'prospective_groom').person_id.startsWith('bffebf98'));
assert(ix.profile(role96(stef125,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1846-10-15'));
const tesk125=row125('PDF page 55','left row 7');
assert(role96(tesk125,'prospective_bride').person_id.startsWith('f8fedd91'));
assert(role96(row125('PDF page 55','right row 1'),'prospective_groom').person_id.startsWith('181a5150'));
const cnt125=row125('PDF page 56','left row 1');
assert(ix.records.get(cnt125.source_record_id).fields.some(f=>f.field_key==='annotation'&&f.value_as_written==='Rozeszli się'));
assert(role96(cnt125,'prospective_groom').person_id.startsWith('16ce5454'));
assert(!ix.records.get(cnt125.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
const mat125=row125('PDF page 56','right row 4');
assert(role96(mat125,'prospective_groom').person_id.startsWith('65e5bf40'));
assert(role96(mat125,'groom_father').person_id.startsWith('19700c60'));
const m125=row125('PDF page 55','left row 2');
assert(!ix.roleRows.get(m125.id).some(p=>p.role==='groom_father'));
assert(ix.records.get(m125.source_record_id).fields.some(f=>f.field_key==='reported_wedding_outcome'&&f.value_normalized==='married_date_not_stated'));
assert(!ix.records.get(row125('PDF page 56','left row 7').source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
console.log('1848–1849 banns: linked Thomas Czayka from baptism to marriage, repeated proposals, widower continuity, Matwij h65, unknown father and qualified dates verified.');
const bn126=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 57','PDF page 58'].includes(r.page_locator));
assert.equal(bn126.length,24);
const bne126=d.events.filter(e=>e.event_type==='marriage_banns'&&bn126.some(r=>r.id===e.source_record_id));
assert.equal(bne126.length,24);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn126.some(r=>r.id===e.source_record_id)));
const row126=(page,row)=>bne126.find(e=>bn126.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const bas126=row126('PDF page 57','left row 3');
assert(role96(bas126,'prospective_groom').person_id.startsWith('16ce5454'));
assert(role96(bas126,'prospective_bride').person_id.startsWith('c788352b'));
assert(role96(bas126,'groom_maternal_grandfather_reference').person_id.startsWith('baea6f1b'));
assert(ix.profile(role96(bas126,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1849-11-12'));
const pw126=row126('PDF page 57','right row 6');
assert(role96(pw126,'prospective_groom').person_id.startsWith('958c975a'));
assert(role96(pw126,'bride_prior_spouse').person_id.startsWith('9604bf9c'));
const pp126=ix.profile(role96(pw126,'prospective_groom').person_id);
assert(pp126.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1809-02-05'));
assert(pp126.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1835-05-28'));
assert(pp126.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1850-02-03'));
assert(role96(row126('PDF page 57','left row 1'),'bride_maternal_grandfather_reference').person_id.startsWith('d2649ed0'));
assert.notEqual(role96(row126('PDF page 58','left row 1'),'groom_father').person_id,role96(row126('PDF page 58','left row 1'),'bride_father').person_id);
for(const row of ['left row 4','left row 5','left row 6']){
 const e=row126('PDF page 58',row);assert(ix.records.get(e.source_record_id).fields.some(f=>f.field_key==='reported_wedding_outcome'&&f.value_normalized==='married_date_not_stated'));
}
assert(!ix.records.get(row126('PDF page 58','left row 3').source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
console.log('1849–1850 banns: repeated Lew–Hrynyk proposal, Pawluch life history, explicitly named previous spouse, maternal ancestors, same-surname distinct households and undated locality weddings verified.');
const bn127=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 59','PDF page 60'].includes(r.page_locator));
assert.equal(bn127.length,24);
const bne127=d.events.filter(e=>e.event_type==='marriage_banns'&&bn127.some(r=>r.id===e.source_record_id));
assert.equal(bne127.length,24);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn127.some(r=>r.id===e.source_record_id)));
const row127=(page,row)=>bne127.find(e=>bn127.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const cancelled127=row127('PDF page 59','left row 5'),married127=row127('PDF page 59','right row 6');
assert.equal(role96(cancelled127,'prospective_groom').person_id,role96(married127,'prospective_groom').person_id);
assert.notEqual(role96(cancelled127,'prospective_bride').person_id,role96(married127,'prospective_bride').person_id);
assert(ix.records.get(cancelled127.source_record_id).fields.some(f=>f.field_key==='annotation'&&f.value_as_written==='Rozeszli się'));
assert(!ix.records.get(cancelled127.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
const np127=ix.profile(role96(married127,'prospective_groom').person_id);
assert(np127.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1820-01-15'));
assert(np127.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1841-02-15'));
assert(np127.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1851-11-24'));
const widow127=row127('PDF page 60','left row 4');
assert(role96(widow127,'prospective_bride').person_id.startsWith('53a1e198'));
assert(role96(widow127,'bride_prior_spouse').person_id.startsWith('71b698b8'));
const wp127=ix.profile(role96(widow127,'prospective_bride').person_id);
assert(wp127.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1852-02-12'));
assert(wp127.timeline.some(e=>e.role==='mother'&&e.date_normalized==='1840-12-11'));
const cy127=bn127.filter(r=>r.source_script==='Cyrl');
assert.equal(cy127.length,5);
assert(cy127.every(r=>/[А-Яа-я]/.test(r.exact_transcription)));
const gr127=row127('PDF page 60','right row 3');
assert(role96(gr127,'prospective_groom').person_id.startsWith('a231ce63'));
assert(role96(gr127,'prospective_bride').person_id.startsWith('aa9bf9b5'));
assert(role96(gr127,'prospective_groom').source_script==='Cyrl');
assert(ix.profile(role96(gr127,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1852-06-01'));
assert(!ix.records.get(gr127.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
assert(bn127.filter(r=>r.source_script==='Latn').length===19);
console.log('1851–1852 banns: h65 remarriage, Sanocka widow and child, distinct cancelled bride, Cyrillic records with original script and independently corroborated marriage verified.');
const bn128=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 61','PDF page 62'].includes(r.page_locator));
assert.equal(bn128.length,23);
assert(bn128.every(r=>r.source_script==='Cyrl'));
const bne128=d.events.filter(e=>e.event_type==='marriage_banns'&&bn128.some(r=>r.id===e.source_record_id));
assert.equal(bne128.length,23);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn128.some(r=>r.id===e.source_record_id)));
const row128=(page,row)=>bne128.find(e=>bn128.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const teacher128=row128('PDF page 61','left row 3');
assert(role96(teacher128,'prospective_groom').person_id.startsWith('56beb52c'));
assert(role96(teacher128,'groom_father').person_id.startsWith('39662710'));
assert(role96(teacher128,'groom_mother').person_id.startsWith('cd450b4a'));
const tp128=ix.profile(role96(teacher128,'prospective_groom').person_id);
assert(tp128.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1815-01-01'));
assert(tp128.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1852-11-21'));
assert(role96(row128('PDF page 62','left row 5'),'bride_father').person_id.startsWith('39662710'));
const dual128=row128('PDF page 62','left row 1');
assert.equal(dual128.date_normalized,'1853-09-18');
assert(dual128.date_original.includes('6 / 18'));
assert(dual128.date_calendar?.includes('Gregorian')||dual128.calendar?.includes('Gregorian')||JSON.stringify(dual128).includes('Gregorian (explicit paired Julian date retained)'));
assert(ix.profile(role96(dual128,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1853-10-02'));
const wid128a=row128('PDF page 62','left row 6'),wid128b=row128('PDF page 62','right row 4');
assert.equal(role96(wid128a,'prospective_groom').person_id,role96(wid128b,'prospective_groom').person_id);
assert(role96(wid128a,'prospective_groom').person_id.startsWith('58d25ae1'));
assert.notEqual(role96(wid128a,'prospective_bride').person_id,role96(wid128b,'prospective_bride').person_id);
assert(ix.records.get(wid128a.source_record_id).fields.some(f=>f.field_key==='annotation'&&f.value_as_written==='Розвели ся'));
assert(!ix.records.get(wid128b.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
const gp128=ix.profile(role96(wid128a,'prospective_groom').person_id);
assert(gp128.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1846-02-15'));
assert(gp128.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1855-11-20'));
console.log('1852–1854 Cyrillic banns: teacher birth/marriage continuity, repeated h101 widow proposals, dual Gregorian/Julian source dates verified.');
const bn129=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 63','PDF page 64'].includes(r.page_locator));
assert.equal(bn129.length,23);
const bne129=d.events.filter(e=>e.event_type==='marriage_banns'&&bn129.some(r=>r.id===e.source_record_id));
assert.equal(bne129.length,23);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn129.some(r=>r.id===e.source_record_id)));
const row129=(page,row)=>bne129.find(e=>bn129.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const juv129=row129('PDF page 63','left row 2'),wid129=row129('PDF page 64','left row 5');
assert(role96(juv129,'prospective_groom').person_id.startsWith('58fa2917'));
assert.equal(role96(juv129,'prospective_groom').person_id,role96(wid129,'prospective_groom').person_id);
assert.notEqual(role96(juv129,'prospective_bride').person_id,role96(wid129,'prospective_bride').person_id);
const i129=ix.profile(role96(wid129,'prospective_groom').person_id);
assert(i129.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1818-07-05'));
assert(i129.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1855-11-25'));
const k129=row129('PDF page 64','right row 2'), v129=row129('PDF page 64','right row 6');
assert.notEqual(role96(k129,'prospective_groom').person_id,role96(v129,'prospective_groom').person_id);
assert.notEqual(role96(k129,'groom_father').person_id,role96(v129,'groom_father').person_id);
assert(ix.profile(role96(k129,'prospective_groom').person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1821-11-11'));
assert(ix.profile(role96(v129,'prospective_groom').person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1825-02-04'));
assert.equal(role96(row129('PDF page 64','left row 2'),'prospective_groom').person_id,role96(wid128a,'prospective_groom').person_id);
assert.equal(role96(row129('PDF page 64','left row 1'),'prospective_bride').person_id,role96(wid128a,'prospective_bride').person_id);
console.log('1854–1856 banns: mother-only birth and later marriages, two distinct h65 grooms, cancelled proposal and subsequent weddings verified.');
const bn130=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 65','PDF page 66'].includes(r.page_locator));
assert.equal(bn130.length,20);
const bne130=d.events.filter(e=>e.event_type==='marriage_banns'&&bn130.some(r=>r.id===e.source_record_id));
assert.equal(bne130.length,20);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn130.some(r=>r.id===e.source_record_id)));
const row130=(page,row)=>bne130.find(e=>bn130.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const widow130=row130('PDF page 65','left row 6');
const previous130=row129('PDF page 63','left row 1');
assert.equal(role96(widow130,'prospective_bride').person_id,role96(previous130,'prospective_bride').person_id);
assert.equal(role96(widow130,'bride_prior_spouse').person_id,role96(previous130,'prospective_groom').person_id);
const widprofile130=ix.profile(role96(widow130,'prospective_bride').person_id);
assert(widprofile130.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1854-05-14'));
assert(widprofile130.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1856-09-15'));
const c130=row130('PDF page 65','left row 5');
assert(role96(c130,'prospective_bride').person_id.startsWith('474a15d0'));
assert(role96(c130,'bride_mother').person_id.startsWith('2a925dee'));
assert(ix.profile(role96(c130,'prospective_bride').person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1828-01-16'));
const a130=row130('PDF page 65','right row 2');
assert(role96(a130,'prospective_groom').person_id.startsWith('6eb561bf'));
assert.equal(role96(a130,'groom_father').person_id,role96(v129,'groom_father').person_id);
assert.notEqual(role96(a130,'prospective_groom').person_id,role96(v129,'prospective_groom').person_id);
assert(ix.profile(role96(a130,'prospective_groom').person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1828-05-14'));
const brother130a=row130('PDF page 65','right row 4'),brother130b=row130('PDF page 66','left row 2');
assert.notEqual(role96(brother130a,'prospective_groom').person_id,role96(brother130b,'prospective_groom').person_id);
assert.equal(role96(brother130a,'groom_father').person_id,role96(brother130b,'groom_father').person_id);
assert.equal(role96(brother130a,'groom_mother').person_id,role96(brother130b,'groom_mother').person_id);
const soldier130=row130('PDF page 66','right row 1');
assert(ix.records.get(soldier130.source_record_id).fields.some(f=>f.field_key==='groom'&&f.value_as_written.includes('жовнѣръ')));
assert.equal(soldier130.date_normalized,'1857-01-25');
assert(soldier130.date_original.includes('13 / 25'));
console.log('1856–1857 banns: widow identity, original birth-to-marriage, sibling households, military occupation and paired calendar provenance verified.');
const bn131=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 67','PDF page 68'].includes(r.page_locator));
assert.equal(bn131.length,18);
const bne131=d.events.filter(e=>e.event_type==='marriage_banns'&&bn131.some(r=>r.id===e.source_record_id));
assert.equal(bne131.length,18);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn131.some(r=>r.id===e.source_record_id)));
const row131=(page,row)=>bne131.find(e=>bn131.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const ref131a=row131('PDF page 68','left row 4'),ref131b=row131('PDF page 68','right row 1');
assert.equal(role96(ref131a,'prospective_groom').person_id,role96(row131('PDF page 67','left row 1'),'prospective_groom').person_id);
assert.equal(role96(ref131b,'prospective_groom').person_id,role96(row130('PDF page 66','right row 4'),'prospective_groom').person_id);
assert(!role96(ref131a,'prospective_bride'));
assert(!role96(ref131b,'prospective_bride'));
assert(ix.profile(role96(ref131b,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1858-08-29'));
const sh131=row131('PDF page 67','right row 2');
assert(role96(sh131,'prospective_groom').person_id.startsWith('fe7ab5dd'));
const shprofile131=ix.profile(role96(sh131,'prospective_groom').person_id);
assert(shprofile131.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1825-12-30'));
assert(ix.records.get(sh131.source_record_id).fields.some(f=>f.field_key==='groom'&&f.value_as_written.includes('175')&&f.value_as_written.includes('164')));
const pw131=row131('PDF page 67','left row 3');
assert(role96(pw131,'prospective_bride').person_id.startsWith('9e4e0128'));
assert(role96(pw131,'bride_prior_spouse').person_id.startsWith('549f04fe'));
const pwprofile131=ix.profile(role96(pw131,'prospective_bride').person_id);
assert(pwprofile131.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1849-10-28'));
assert(pwprofile131.timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1857-11-15'));
console.log('1857–1858 banns: explicit prior-entry referrals, no fabricated spouses, migration from natal house, widow continuity verified.');
const bn132=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 69','PDF page 70'].includes(r.page_locator));
assert.equal(bn132.length,17);
const bne132=d.events.filter(e=>e.event_type==='marriage_banns'&&bn132.some(r=>r.id===e.source_record_id));
assert.equal(bne132.length,17);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn132.some(r=>r.id===e.source_record_id)));
const row132=(page,row)=>bne132.find(e=>bn132.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const ev132old=row131('PDF page 67','right row 3'),ev132new=row132('PDF page 70','right row 3');
assert.equal(role96(ev132old,'prospective_bride').person_id,role96(ev132new,'prospective_bride').person_id);
assert.equal(role96(ev132old,'prospective_groom').person_id,role96(ev132new,'bride_prior_spouse').person_id);
assert.notEqual(role96(ev132old,'prospective_groom').person_id,role96(ev132new,'prospective_groom').person_id);
assert(!ix.profile(role96(ev132new,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized?.startsWith('1858')));
const conflict132=row132('PDF page 70','left row 1');
assert(role96(conflict132,'prospective_bride').person_id.startsWith('5a1642ac'));
assert(role96(conflict132,'bride_father').person_id.startsWith('3b8c9e1f'));
assert(ix.profile(role96(conflict132,'prospective_bride').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1859-06-19'));
const bart132=row132('PDF page 70','left row 3');
assert.equal(role96(bart132,'groom_father').person_id,role96(row131('PDF page 67','right row 2'),'groom_father').person_id);
assert(ix.profile(role96(bart132,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1859-10-10'));
assert(ix.records.get(bart132.source_record_id).fields.some(f=>f.field_key==='annotation'&&f.value_as_written.includes('9 Октября')));
console.log('1859 banns: widow prior-spouse corroboration, separate conflicting father identities, Terszak household and discrepant wedding dates verified.');
const bn133=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 71','PDF page 72'].includes(r.page_locator));
assert.equal(bn133.length,18);
const bne133=d.events.filter(e=>e.event_type==='marriage_banns'&&bn133.some(r=>r.id===e.source_record_id));
assert.equal(bne133.length,18);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn133.some(r=>r.id===e.source_record_id)));
const row133=(page,row)=>bne133.find(e=>bn133.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const cancelled133=row133('PDF page 71','right row 3'),newGroom133=row133('PDF page 72','left row 3'),newBride133=row133('PDF page 72','left row 5');
const cg133=role96(cancelled133,'prospective_groom').person_id,cb133=role96(cancelled133,'prospective_bride').person_id;
assert.equal(cg133,role96(newGroom133,'prospective_groom').person_id);
assert.equal(cb133,role96(newBride133,'prospective_bride').person_id);
assert.notEqual(cb133,role96(newGroom133,'prospective_bride').person_id);
assert.notEqual(cg133,role96(newBride133,'prospective_groom').person_id);
assert.equal(role96(cancelled133,'bride_prior_spouse').person_id,role96(newBride133,'bride_prior_spouse').person_id);
assert.equal(role96(cancelled133,'bride_father').person_id,role96(newBride133,'bride_father').person_id);
assert(ix.records.get(cancelled133.source_record_id).fields.some(f=>f.field_key==='annotation'&&f.value_as_written.includes('перечеркнута')));
assert(!ix.records.get(cancelled133.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
assert(ix.profile(cg133).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1860-02-19'));
assert(ix.profile(cb133).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1860-05-27'));
assert(ix.records.get(newGroom133.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'&&f.value_normalized==='1860-02-20'));
const baran133=row133('PDF page 71','left row 1');
assert(role96(baran133,'prospective_groom').person_id.startsWith('0cf5db01'));
assert(role96(baran133,'prospective_bride').person_id.startsWith('9c91f6c1'));
assert(ix.profile(role96(baran133,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1859-10-23'));
const mother133=row133('PDF page 72','right row 4');
assert(role96(mother133,'bride_mother').person_id.startsWith('37d2c8fb'));
assert(!mother133.participants?.some(p=>p.role==='bride_father'));
console.log('1859–1860 banns: cancelled couple later marries separate spouses, independent wedding dates, Baran grandparents and mother-only parent corroboration verified.');
const bn134=d.records.filter(r=>r.archive_ref==='Voloshcha museum 2-20'&&['PDF page 73','PDF page 74'].includes(r.page_locator));
assert.equal(bn134.length,22);
const bne134=d.events.filter(e=>e.event_type==='marriage_banns'&&bn134.some(r=>r.id===e.source_record_id));
assert.equal(bne134.length,22);
assert(!d.events.some(e=>e.event_type==='marriage'&&bn134.some(r=>r.id===e.source_record_id)));
const row134=(page,row)=>bne134.find(e=>bn134.some(r=>r.id===e.source_record_id&&r.page_locator===page&&r.row_locator===row));
const fedorOld134=row134('PDF page 73','right row 6'),fedorNew134=row134('PDF page 74','right row 4'),mykola134=row134('PDF page 74','right row 1');
assert.equal(role96(fedorOld134,'prospective_groom').person_id,role96(fedorNew134,'prospective_groom').person_id);
assert.equal(role96(fedorOld134,'prospective_bride').person_id,role96(fedorNew134,'prospective_bride').person_id);
assert.equal(role96(fedorOld134,'groom_father').person_id,role96(mykola134,'groom_father').person_id);
assert.notEqual(role96(fedorNew134,'prospective_groom').person_id,role96(mykola134,'prospective_groom').person_id);
assert(ix.profile(role96(fedorNew134,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1861-06-23'));
assert(ix.profile(role96(mykola134,'prospective_groom').person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1861-03-10'));
assert(!ix.records.get(fedorOld134.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'));
assert(ix.records.get(fedorNew134.source_record_id).fields.some(f=>f.field_key==='reported_wedding_date'&&f.value_normalized==='1861-06-23'));
const kopach134=row134('PDF page 73','left row 2');
assert.equal(role96(kopach134,'groom_father').person_id,role96(newBride133,'bride_father').person_id);
const matsei134=row134('PDF page 74','left row 1');
assert(role96(matsei134,'groom_mother').person_id.startsWith('0e17128a'));
assert(!matsei134.participants?.some(p=>p.role==='groom_father'));
console.log('1860–1861 banns: Fedor and Maria repeated announcements, soldier brothers and shared father, Kopach household and mother-only parent verified.');

// First full 1843 copy page: six distinct births, separate baptism events, exact provenance.
const copy955Rows=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851'&&r.page_locator==='Image 4587');
assert.equal(copy955Rows.length,6);
const copy955Births=d.events.filter(e=>e.event_type==='birth'&&copy955Rows.some(r=>r.id===e.source_record_id));
assert.equal(copy955Births.length,6);
assert.equal(d.events.filter(e=>e.event_type==='baptism'&&copy955Rows.some(r=>r.id===e.source_record_id)).length,6);
assert(copy955Rows.every(r=>r.citation==='https://archium.tsdial.archives.gov.ua/file-viewer/138214#file-1007318'));
const borys955=copy955Births.find(e=>e.house_number_original==='31');
assert(!ix.roleRows.get(borys955.id).some(o=>o.role==='father'));
const oldMariaLew=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1839-03-24'&&e.house_number_original==='31');
assert.equal(ix.roleRows.get(borys955.id).find(o=>o.role==='mother').person_id,ix.roleRows.get(oldMariaLew.id).find(o=>o.role==='mother').person_id);
const basilii955=copy955Births.filter(e=>['60','164'].includes(e.house_number_original));
assert.equal(new Set(basilii955.map(e=>ix.roleRows.get(e.id).find(o=>o.role==='child').person_id)).size,2);
console.log('1843 archival copy: all six rows, separate dates, parent-only identity joins, illegitimate child has no fabricated father.');
const second955Rows=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851'&&r.page_locator==='Image 4588');
assert.equal(second955Rows.length,13);
const second955Births=d.events.filter(e=>e.event_type==='birth'&&second955Rows.some(r=>r.id===e.source_record_id));
assert.equal(second955Births.length,13);
assert.equal(d.events.filter(e=>e.event_type==='baptism'&&second955Rows.some(r=>r.id===e.source_record_id)).length,13);
const twins1843=second955Births.filter(e=>e.date_normalized==='1843-03-18'&&e.house_number_original==='187');
assert.equal(twins1843.length,2);
for(const role of ['child','father','mother','paternal_grandfather_reference','maternal_grandfather_reference'])assert.equal(new Set(twins1843.map(e=>ix.roleRows.get(e.id).find(o=>o.role===role).person_id)).size,role==='child'?2:1);
const twinBap1843=d.events.filter(e=>e.event_type==='baptism'&&twins1843.some(r=>r.source_record_id===e.source_record_id));
for(const role of ['godfather','godmother'])assert.equal(new Set(twinBap1843.map(e=>ix.roleRows.get(e.id).find(o=>o.role===role).person_id)).size,1);
const catharina955=second955Births.find(e=>e.house_number_original==='80');
const h80prior=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1842-01-14'&&e.house_number_original==='80');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(catharina955.id).find(o=>o.role===role).person_id,ix.roleRows.get(h80prior.id).find(o=>o.role===role).person_id);
assert.notEqual(ix.roleRows.get(catharina955.id).find(o=>o.role==='paternal_grandfather_reference').person_id,ix.roleRows.get(h80prior.id).find(o=>o.role==='paternal_grandfather_reference').person_id);
const mag955=second955Births.find(e=>e.house_number_original==='15');
assert(!ix.roleRows.get(mag955.id).some(o=>o.role==='father'));
console.log('March 1843 twin births preserve distinct children, shared household, same parents and sponsors; conflicting h80 grandfathers distinct; no invented father.');
const third955Rows=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851'&&r.page_locator==='Image 4589');
assert.equal(third955Rows.length,10);
assert(third955Rows.every(r=>r.citation==='https://archium.tsdial.archives.gov.ua/file-viewer/138214#file-1007335'));
const third955Births=d.events.filter(e=>e.event_type==='birth'&&third955Rows.some(r=>r.id===e.source_record_id));
assert.equal(third955Births.length,10);
assert.equal(d.events.filter(e=>e.event_type==='baptism'&&third955Rows.some(r=>r.id===e.source_record_id)).length,10);
const longin955=third955Births.find(e=>e.house_number_original==='26');
assert(!ix.roleRows.get(longin955.id).some(o=>o.role==='father'));
const andreas955=third955Births.find(e=>e.house_number_original==='9');
const priorKalamon=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1836-03-06'&&e.house_number_original==='9');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(andreas955.id).find(o=>o.role===role).person_id,ix.roleRows.get(priorKalamon.id).find(o=>o.role===role).person_id);
const h23Alexius=third955Births.find(e=>e.house_number_original==='23');
const h5Nycolaus=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1840-05-28'&&e.house_number_original==='5');
for(const role of ['father','mother','paternal_grandfather_reference','maternal_grandfather_reference'])assert.equal(ix.roleRows.get(h23Alexius.id).find(o=>o.role===role).person_id,ix.roleRows.get(h5Nycolaus.id).find(o=>o.role===role).person_id);
console.log('March–May 1843 births: all ten rows, distinct birth and baptism, mother-only illegitimate birth and evidence-backed family continuity across houses.');
const fourth955Rows=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851'&&r.page_locator==='Image 4590');
assert.equal(fourth955Rows.length,9);
assert(fourth955Rows.every(r=>r.citation==='https://archium.tsdial.archives.gov.ua/file-viewer/138214#file-1007367'));
const fourth955Births=d.events.filter(e=>e.event_type==='birth'&&fourth955Rows.some(r=>r.id===e.source_record_id));
assert.equal(fourth955Births.length,9);
assert.equal(d.events.filter(e=>e.event_type==='baptism'&&fourth955Rows.some(r=>r.id===e.source_record_id)).length,9);
for(const e of fourth955Births.filter(e=>e.house_number_original==='15'||e.date_normalized==='1843-06-05'))assert(!ix.roleRows.get(e.id).some(o=>o.role==='father'));
const petrusCzayka=fourth955Births.find(e=>e.date_normalized==='1843-06-06'&&e.house_number_original==='23');
const annaCzayka=d.events.find(e=>e.event_type==='birth'&&e.date_normalized==='1841-12-07'&&e.house_number_original==='23');
for(const role of ['father','mother','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(ix.roleRows.get(petrusCzayka.id).find(o=>o.role===role).person_id,ix.roleRows.get(annaCzayka.id).find(o=>o.role===role).person_id);
assert.notEqual(ix.roleRows.get(petrusCzayka.id).find(o=>o.role==='paternal_grandmother_reference').person_id,ix.roleRows.get(annaCzayka.id).find(o=>o.role==='paternal_grandmother_reference').person_id);
console.log('May–June 1843: nine distinct records, two mother-only children, documented Czayka sibling and competing grandmother references preserved.');
const fifth955Rows=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851'&&r.page_locator==='Image 4591');
assert.equal(fifth955Rows.length,9);
const fifth955Births=d.events.filter(e=>e.event_type==='birth'&&fifth955Rows.some(r=>r.id===e.source_record_id));
assert.equal(fifth955Births.length,9);
assert.equal(d.events.filter(e=>e.event_type==='baptism'&&fifth955Rows.some(r=>r.id===e.source_record_id)).length,9);
const catharinaBaran=fifth955Births.find(e=>e.house_number_original==='191');
const cyrillusBaran=d.events.find(e=>e.date_normalized==='1831-06-20'&&e.house_number_original==='11'&&e.event_type==='birth');
for(const role of ['father','mother'])assert.equal(ix.roleRows.get(catharinaBaran.id).find(o=>o.role===role).person_id,ix.roleRows.get(cyrillusBaran.id).find(o=>o.role===role).person_id);
assert(ix.roleRows.get(catharinaBaran.id).some(o=>o.role==='paternal_grandfather_reference'));
assert(!ix.roleRows.get(catharinaBaran.id).some(o=>o.role==='paternal_grandmother_reference'));
assert.notEqual(ix.roleRows.get(catharinaBaran.id).find(o=>o.role==='child').person_id,ix.roleRows.get(cyrillusBaran.id).find(o=>o.role==='child').person_id);
console.log('1843 Catharina Baran links to Cyrillus parents, names paternal grandfather, leaves unstated grandmother absent.');
const sixth955Rows=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851'&&r.page_locator==='Image 4592');
assert.equal(sixth955Rows.length,9);
assert(sixth955Rows.every(r=>r.citation==='https://archium.tsdial.archives.gov.ua/file-viewer/138214#file-1007267'));
const sixth955Births=d.events.filter(e=>e.event_type==='birth'&&sixth955Rows.some(r=>r.id===e.source_record_id));
assert.equal(sixth955Births.length,9);
assert.equal(d.events.filter(e=>e.event_type==='baptism'&&sixth955Rows.some(r=>r.id===e.source_record_id)).length,9);
const role145=(e,r)=>ix.roleRows.get(e.id).find(o=>o.role===r)?.person_id;
const at145=(date,house)=>d.events.find(e=>e.event_type==='birth'&&e.date_normalized===date&&e.house_number_original===house);
const joannesH114=at145('1843-10-09','114'), annaH114=at145('1820-12-17','114');
assert.equal(role145(joannesH114,'father'),undefined);
assert.equal(role145(joannesH114,'mother'),role145(annaH114,'child'));
const lucasH155=at145('1843-10-15','155'), alexiusH155=at145('1820-03-29','155');
assert.equal(role145(lucasH155,'father'),role145(alexiusH155,'child'));
const andreasH160=at145('1843-10-18','160'), priorAndreasH160=at145('1841-09-13','160');
assert.notEqual(role145(andreasH160,'child'),role145(priorAndreasH160,'child'));
for(const role of ['father','mother','paternal_grandfather_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(andreasH160,role),role145(priorAndreasH160,role));
const magdalenaH154=at145('1843-09-11','154'), thomasH154=at145('1840-10-18','154');
for(const role of ['father','mother','paternal_grandfather_reference','maternal_grandfather_reference'])assert.equal(role145(magdalenaH154,role),role145(thomasH154,role));
console.log('September–October 1843: nine births, two documented children become parents, repeated Andreas names remain distinct, no fabricated father.');
const seventh955Rows=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851'&&r.page_locator==='Image 4593');
assert.equal(seventh955Rows.length,7);
assert(seventh955Rows.every(r=>r.citation==='https://archium.tsdial.archives.gov.ua/file-viewer/138214#file-1007356'));
const seventh955Births=d.events.filter(e=>e.event_type==='birth'&&seventh955Rows.some(r=>r.id===e.source_record_id));
assert.equal(seventh955Births.length,7);
assert.equal(d.events.filter(e=>e.event_type==='baptism'&&seventh955Rows.some(r=>r.id===e.source_record_id)).length,7);
const tanczyn1843=at145('1843-12-07','26'), tanczyn1842=at145('1842-08-09','26');
for(const role of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(tanczyn1843,role),role145(tanczyn1842,role));
assert.notEqual(role145(tanczyn1843,'child'),role145(tanczyn1842,'child'));
const paw146=at145('1843-12-02','146'), prevPaw146=at145('1840-10-19','146');
assert.notEqual(role145(paw146,'paternal_grandmother_reference'),role145(paw146,'maternal_grandmother_reference'));
assert.notEqual(role145(paw146,'paternal_grandfather_reference'),role145(prevPaw146,'paternal_grandfather_reference'));
const h147new=at145('1843-12-23','147'),h147old=at145('1835-10-12','147');
// Reconciled only after certified 1843 marriage copy was inspected.
assert.equal(role145(h147new,'father'),role145(h147old,'father'));
assert.notEqual(role145(h147new,'mother'),role145(h147old,'mother'));
console.log('Final 1843 births: seven records, Tanczyn siblings and all grandparents linked, same-name grandmothers and different spouses retained as separate identities.');

const m955=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/955 — Voloshcha marriages 1843–1851');
assert.equal(m955.length,80);
assert(m955.every(r=>!d.events.some(e=>e.source_record_id===r.id)));
assert.equal(new Set(d.record_equivalence.filter(x=>m955.some(r=>r.id===x.comparison_record_id)&&x.relationship==='certified_copy_of').map(x=>x.original_record_id)).size,80);
const m955const=d.events.find(e=>e.event_type==='marriage'&&e.source_record_id==='41217d9d-119e-5414-b37e-4162bab3af2a');
assert.equal(role145(m955const,'groom'),role145(h147new,'father'));
assert.equal(role145(m955const,'bride'),role145(h147new,'mother'));
assert.equal(role145(m955const,'bride_father'),role145(h147new,'maternal_grandfather_reference'));
assert.notEqual(role145(m955const,'bride_mother'),role145(h147new,'maternal_grandmother_reference'));
assert(ix.records.get(ix.records.get(m955const.source_record_id).comparison_record_ids[0]).exact_transcription.includes('Anna Stoyko'));
console.log('Eight visually matched 1843 marriage copies cite existing events; h147 remarriage links proven, conflicting maternal-grandmother references kept distinct.');

const death955=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/955 — Voloshcha deaths 1843–1851');
assert.equal(death955.length,445);
assert.equal(d.events.filter(e=>e.event_type==='death'&&death955.some(r=>r.id===e.source_record_id)).length,445);
assert(death955.every(r=>r.citation.startsWith('https://archium.tsdial.archives.gov.ua/file-viewer/138214#file-')));
const death148=(date,house)=>d.events.find(e=>e.event_type==='death'&&e.date_normalized===date&&e.house_number_original===house&&death955.some(r=>r.id===e.source_record_id));
for(const [date,h,birth] of [['1843-03-25','108','1842-05-11'],['1843-08-25','60','1843-01-10'],['1843-10-10','118','1829-09-21'],['1843-10-18','118','1825-04-19'],['1843-10-30','155','1843-10-15'],['1843-01-05','20','1840-02-13']]){
 const de=death148(date,h),be=at145(birth,h);
 assert.equal(role145(de,'deceased'),role145(be,'child'));
 assert.equal(role145(de,'father'),role145(be,'father'));
}
assert.equal(role145(death148('1843-09-10','15'),'father'),undefined);
assert.equal(role145(death148('1843-10-10','118'),'father'),role145(death148('1843-10-18','118'),'father'));
assert.notEqual(role145(death148('1843-10-10','118'),'deceased'),role145(death148('1843-10-18','118'),'deceased'));
assert.equal(death148('1843-10-10','118').locality_normalized,'Zady');
assert.equal(death148('1843-01-30','11').locality_normalized,'Mainych');
console.log('Complete 1843 death copy: 32 entries, six independently matched births, distinct siblings, named mother only, locality-specific house observations preserved.');

const births1844=d.events.filter(e=>e.event_type==='birth'&&e.date_normalized?.startsWith('1844-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851');
assert.equal(births1844.length,52);
const lud=at145('1844-01-03','177');
for(const side of ['paternal','maternal']){
 const grandma=role145(lud,`${side}_grandmother_reference`); assert(grandma);
 for(const parent of ['father','mother']){
  const gp=role145(lud,`${side}_grandmother_${parent}_reference`); assert(gp);
  assert(d.relationships.some(r=>r.record_id===lud.source_record_id&&r.subject_person_id===gp&&r.predicate===`${parent}_of`&&r.object_person_id===grandma));
 }
}
assert.equal(role145(at145('1844-02-01','114'),'father'),undefined);
assert(d.events.some(e=>e.source_record_id===lud.source_record_id&&e.event_type==='baptism'&&e.date_normalized==='1844-02-18'));
console.log('1844 births: nine transcriptions, explicit great-grandparents linked to the correct grandmother, separate baptism date and no invented father.');
const anna1844h119=at145('1844-03-30','119');
assert.notEqual(role145(anna1844h119,'paternal_grandfather_reference'),role145(anna1844h119,'maternal_grandfather_reference'));
assert.equal(role145(at145('1844-04-01','148'),'father'),role145(at145('1842-02-05','148'),'father'));
assert.equal(role145(at145('1844-04-02','172'),'mother'),role145(at145('1840-12-19','172'),'mother'));
assert.notEqual(role145(at145('1844-04-02','172'),'paternal_grandmother_reference'),role145(at145('1840-12-19','172'),'paternal_grandmother_reference'));
console.log('Six spring 1844 births: matching earlier parents, two same-name grandfathers remain distinct and conflicting grandmother claims preserved.');
const ambros1844=at145('1844-04-06','21'), maria1844mainych=at145('1844-04-10','21');
assert.notEqual(role145(ambros1844,'father'),role145(maria1844mainych,'father'));
assert.equal(role145(ambros1844,'mother'),role145(at145('1841-05-10','21'),'mother'));
assert.equal(role145(at145('1844-04-21','2'),'father'),role145(at145('1841-11-27','2'),'father'));
const catharina1844=at145('1844-04-11','25');
assert.equal(role145(catharina1844,'paternal_grandfather_reference'),role145(at145('1842-08-09','25'),'paternal_grandfather_reference'));
assert.notEqual(role145(catharina1844,'father'),role145(at145('1842-08-09','25'),'father'));
assert.equal(role145(catharina1844,'maternal_grandmother_father_reference'),undefined);
assert.equal(d.records.filter(r=>r.citation?.includes('file-1007331')).length,0);
console.log('Six April 1844 births: distinct parental localities and siblings, explicit ancestors, refilmed duplicate excluded.');
const bas1844=at145('1844-07-29','60'), bas1843=at145('1843-01-10','60');
assert.notEqual(role145(bas1844,'child'),role145(bas1843,'child'));
assert.equal(role145(bas1844,'father'),role145(bas1843,'father'));
assert.equal(role145(bas1843,'child'),role145(death148('1843-08-25','60'),'deceased'));
assert.equal(role145(at145('1844-06-09','83'),'father'),undefined);
assert.equal(at145('1844-09-01','102').date_original,'1 7bris');
assert.equal(role145(at145('1844-09-01','102'),'father'),role145(at145('1841-05-07','102'),'father'));
console.log('Six summer 1844 births: sibling name reuse after documented infant death, mother-only entry, September abbreviated month, and explicit cantor-related sponsors.');

const medievalEvents=d.events.filter(e=>['charter_grant','charter_law','charter_confirmation','court_appearance'].includes(e.event_type));
assert.equal(medievalEvents.length,15);
const grant1425=medievalEvents.find(e=>e.event_type==='charter_grant');
assert.equal(grant1425.date_normalized,'1425-03-21');
assert(grant1425.citation.startsWith('https://polona.pl/item-view/'));
assert(grant1425.calendar.startsWith('Julian'));
assert.equal(grant1425.id,'c6aeb573-9378-5fae-956b-0cd929a2baec');
assert.equal(grant1425.source_record_id,'9648d122-88a7-59c1-90d0-d84a844e5b27');
assert(grant1425.date_original.includes('feria quarta post dominicam letare'));
const copies297=ix.records.get(grant1425.source_record_id).comparison_record_ids.map(r=>ix.records.get(r));
assert.equal(copies297.length,2);assert(copies297.some(r=>r.record_type==='charter_transcript'));assert(copies297.some(r=>r.record_type==='charter_endorsement'));
assert.equal(new Set(ix.roleRows.get(grant1425.id).map(o=>o.person_id)).size,14);
assert.equal(ix.roleRows.get(grant1425.id).length,25);
assert(!d.events.some(e=>copies297.some(r=>e.source_record_id===r.id)));
for(const l of ['en','uk','pl','ru'])assert(translations[l].charterTranscript);

const drobysz1442=ix.find('Drobysz').find(p=>p.latin_name==='Drobysz');assert(drobysz1442);
assert.equal(ix.profile(drobysz1442.id).timeline.filter(e=>e.event_type==='court_appearance').length,7);
assert(ix.searchMatches('Drobysz',{year:1442}).direct.some(p=>p.id===drobysz1442.id));
assert(!ix.searchMatches('Drobysz',{year:1942}).direct.length);
const law1443=medievalEvents.find(e=>e.event_type==='charter_law'), confirmation1530=medievalEvents.find(e=>e.event_type==='charter_confirmation');
assert.equal(law1443.id,'0ea57ab2-b3ed-55b4-a769-7ee9954d8bb7');assert.equal(law1443.source_record_id,'15e95a2e-7d64-5025-b4fa-07197d52ed76');assert.notEqual(law1443.page_id,confirmation1530.page_id);assert.notEqual(law1443.source_record_id,confirmation1530.source_record_id);
const charterCopies296=ix.records.get(law1443.source_record_id).comparison_record_ids.map(r=>ix.records.get(r));
assert.equal(charterCopies296.length,2);const charterTransumpt296=charterCopies296.find(r=>r.archive_ref.includes('792 Perg.')),charterVerso296=charterCopies296.find(r=>r.record_type==='charter_endorsement');
assert(charterTransumpt296&&charterVerso296);assert.equal(charterTransumpt296.page_id,confirmation1530.page_id);assert(!d.events.some(e=>e.source_record_id===charterTransumpt296.id||e.source_record_id===charterVerso296.id));
assert(law1443.citation.includes('026f127c-3a82-4c29-8e29-4e37d80e774d'));assert.equal(new Set(ix.roleRows.get(law1443.id).map(o=>o.person_id)).size,9);
const vice296=ix.profile('37ebfb94-e6ca-5f0f-b0d1-a5ae636f1d15');
assert.equal(vice296.timeline.filter(e=>e.id===law1443.id).length,1);
assert(gedcom(d,vice296.id).includes('2 DATE JULIAN 25 JUN 1443'));
for(const l of ['en','uk','pl','ru'])assert(translations[l].charter_vice_chancellor);
assert(!d.relationships.some(r=>r.subject_person_id===drobysz1442.id||r.object_person_id===drobysz1442.id));
assert(gedcom(d,drobysz1442.id).includes('2 DATE JULIAN 19 MAR 1442'));
console.log('Medieval attestations: direct archive citations, same physical parchment distinct historical events, exact historical calendar, search by 1442, no invented kinship.');

const twins1844=births1844.filter(e=>e.date_normalized==='1844-09-04'&&e.house_number_original==='8');
assert.equal(twins1844.length,2);
assert.equal(twins1844[0].locality_normalized,'Voloshcha parish (individual village not established)');
for (const e of twins1844) assert(d.fields.some(f=>f.record_id===e.source_record_id&&f.field_key==='parents_condition'&&f.value_as_written==='Agric. Maynicz'));
assert.notEqual(role145(twins1844[0],'child'),role145(twins1844[1],'child'));
for (const role of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(twins1844[0],role),role145(twins1844[1],role));
const tb=twins1844.map(e=>d.events.find(b=>b.event_type==='baptism'&&b.source_record_id===e.source_record_id));
assert(tb.every(e=>role145(e,'godmother')));assert.notEqual(role145(tb[0],'godmother'),role145(tb[1],'godmother'));
const elias1844=at145('1844-09-03','107'), joannes1840=at145('1840-02-04','107');
assert.equal(role145(elias1844,'father'),role145(joannes1840,'father'));
assert.equal(role145(elias1844,'mother'),role145(joannes1840,'mother'));
const mag1844=at145('1844-09-08','22'),mag1839=at145('1839-09-06','22');
assert.equal(role145(mag1844,'mother'),role145(mag1839,'mother'));
assert.notEqual(role145(mag1844,'child'),role145(mag1839,'child'));
assert.notEqual(role145(mag1844,'paternal_grandmother_reference'),role145(mag1839,'paternal_grandmother_reference'));
const simeon1844=at145('1844-09-12','103'),marya1839=at145('1839-09-29','103');
assert.equal(role145(simeon1844,'father'),role145(marya1839,'father'));
assert.equal(role145(simeon1844,'mother'),role145(marya1839,'mother'));
assert.equal(role145(simeon1844,'maternal_grandfather_reference'),undefined);
console.log('Six September 1844 births: evidence-linked twin household, sibling identities separately retained, conflicting ancestral claims preserved and no invented maternal grandfather.');

const court1688=medievalEvents.filter(e=>e.date_normalized==='1688-02-26');
assert.equal(court1688.length,2);
assert(court1688.every(e=>e.calendar.startsWith('Gregorian')));
assert(court1688.every(e=>e.citation.startsWith('https://archium.tsdial.archives.gov.ua/file-viewer/220703#file-')));
const korytkos1688=ix.find('Franciszek Korytko').filter(p=>p.latin_name==='Franciszek Korytko'&&d.observations.some(o=>o.person_id===p.id&&court1688.some(e=>e.id===o.event_id)));assert.equal(korytkos1688.length,2);
assert(d.relationships.some(r=>r.predicate==='father_of'&&korytkos1688.some(p=>p.id===r.subject_person_id)&&korytkos1688.some(p=>p.id===r.object_person_id)&&r.subject_person_id!==r.object_person_id&&court1688.some(e=>e.source_record_id===r.record_id)));
assert(gedcom(d,korytkos1688[0].id).includes('2 DATE 26 FEB 1688'));
console.log('1688 original court records: two same-named father and son estate holders, named witnesses, distinct Gregorian court dates, exact source anchors, no invented Voloshcha residents.');

const b174=at145('1844-09-27','174'),s103=at145('1844-09-12','103');
assert(b174&&s103);
assert.equal(role145(b174,'maternal_grandmother_reference'),role145(s103,'maternal_grandmother_reference'));
assert.notEqual(role145(b174,'mother'),role145(s103,'mother'));
assert.equal(role145(b174,'maternal_grandfather_reference'),undefined);
const baptism174=d.events.find(e=>e.event_type==='baptism'&&e.source_record_id===b174.source_record_id);
const baptism103=d.events.find(e=>e.event_type==='baptism'&&e.source_record_id===s103.source_record_id);
const sponsorIds=(e)=>d.observations.filter(o=>o.source_record_id===e.source_record_id&&['sponsor','godfather','godmother'].includes(o.role));
assert.equal(sponsorIds(baptism174).find(o=>o.name_as_written==='Josaphatus Kuspis').person_id,role145(s103,'father'));
assert.equal(sponsorIds(baptism103).find(o=>o.name_as_written==='Machryna Necypor').person_id,role145(b174,'mother'));
assert.notEqual(sponsorIds(baptism103).find(o=>o.name_as_written==='Harasym Hruszczak').person_id,role145(b174,'mother'));
assert.equal(role145(at145('1844-10-20','96'),'father'),role145(at145('1842-08-20','96'),'father'));
assert.notEqual(role145(at145('1844-10-20','96'),'child'),role145(at145('1839-08-29','96'),'child'));
console.log('September–October 1844: exact-name reciprocal godparent links to Fevronia Szych family, three separate names, and cantor’s children distinct across births.');

const town1637=medievalEvents.find(e=>e.date_normalized==='1637-12-10');assert(town1637);
assert(town1637.calendar.startsWith('Gregorian'));
assert(town1637.citation.includes('18dc2fb339a0337e8d0272f61dbc8ddb4fc756de073483815e906960b979b7ae'));
const townSource=d.records.find(r=>r.id===town1637.source_record_id);assert(townSource.exact_transcription.includes('Navim rubri coloris in campo ceruleo'));
assert(d.relationships.some(r=>r.record_id===town1637.source_record_id&&r.predicate==='spouse_of'));
console.log('1637 original town charter: explicit spouses, original folios, civic emblem, Gregorian date and quoted legal grant distinct from implementation.');

const jul1844=at145('1844-10-21','99'),hel1821=at145('1821-02-12','99'),par1839=at145('1839-11-06','99');
assert.equal(role145(jul1844,'mother'),role145(hel1821,'child'));
assert.equal(role145(jul1844,'maternal_grandfather_reference'),role145(hel1821,'father'));
assert.equal(role145(jul1844,'maternal_grandmother_reference'),role145(par1839,'mother'));
assert.equal(role145(jul1844,'maternal_grandmother_father_reference'),role145(par1839,'maternal_grandfather_reference'));
assert.notEqual(role145(jul1844,'maternal_grandmother_mother_reference'),role145(par1839,'maternal_grandmother_reference'));
assert(jul1844.citation.endsWith('#file-1007328'));
const dem1844=at145('1844-11-07','129'),the1840=at145('1840-01-29','129');
for(const role of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(dem1844,role),role145(the1840,role));
const mic1844=at145('1844-11-21','29'),isi1816=at145('1816-02-27','29');
assert.equal(role145(mic1844,'father'),role145(isi1816,'child'));
assert.notEqual(role145(mic1844,'mother'),role145(at145('1839-08-29','29'),'mother'));
console.log('Six October–November baptisms: direct Matik/Malik ancestor independently corroborated, conflicting mother preserved, and 1816 child later father.');

const novtwins=births1844.filter(e=>e.date_normalized==='1844-11-27'&&e.house_number_original==='14');
assert.equal(novtwins.length,2);
assert.notEqual(role145(novtwins[0],'child'),role145(novtwins[1],'child'));
const earlier14=at145('1842-07-22','14');
for(const role of ['father','mother','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference']){
 assert.equal(role145(novtwins[0],role),role145(novtwins[1],role));
 assert.equal(role145(novtwins[0],role),role145(earlier14,role));
}
assert.notEqual(role145(novtwins[0],'paternal_grandfather_reference'),role145(earlier14,'paternal_grandfather_reference'));
for(const role of ['paternal_grandfather_reference','paternal_grandmother_father_reference','paternal_grandmother_mother_reference','maternal_grandmother_father_reference','maternal_grandmother_mother_reference'])assert.equal(role145(novtwins[0],role),role145(novtwins[1],role));
const novbapt=novtwins.map(e=>d.events.find(b=>b.event_type==='baptism'&&b.source_record_id===e.source_record_id));
for(const role of ['godfather','godmother','midwife'])assert.equal(role145(novbapt[0],role),role145(novbapt[1],role));
for(const role of ['father','mother'])assert.equal(role145(at145('1844-11-24','52'),role),role145(at145('1834-07-19','52'),role));
const dec155=at145('1844-12-13','155');assert.equal(role145(dec155,'maternal_grandfather_reference'),undefined);
assert.equal(role145(dec155,'mother'),role145(at145('1843-10-15','155'),'mother'));
const dec77=at145('1844-12-14','77');assert.equal(role145(dec77,'father'),role145(at145('1842-08-24','77'),'father'));
assert.notEqual(role145(dec77,'maternal_grandmother_reference'),role145(at145('1842-08-24','77'),'maternal_grandmother_reference'));
console.log('November–December births: two h14 twins remain distinct with shared grandparents/sponsors, h52 parents independently corroborated, and uncertain maternal kinship preserved.');
const last1844=at145('1844-12-16','26'),and1839=at145('1839-12-08','26');
assert(last1844.citation.endsWith('#file-1007352'));
assert.equal(births1844.filter(e=>e.date_normalized>'1844-12-16').length,0);
for(const role of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(last1844,role),role145(and1839,role));
assert.notEqual(role145(last1844,'child'),role145(and1839,'child'));
console.log('Complete 1844 certified births: 52 events, final signed page with one row, same h26 family independently corroborated.');
const copy1844=m955.filter(r=>['Image 4611','Image 4612'].includes(r.page_locator));
assert.equal(copy1844.length,8);
for(const r of copy1844){
 const eq=d.record_equivalence.find(x=>x.comparison_record_id===r.id&&x.relationship==='certified_copy_of');
 assert(eq);assert.equal(d.events.filter(e=>e.source_record_id===eq.original_record_id&&e.event_type==='marriage').length,1);
}
const lanowy1844=copy1844.find(r=>r.page_locator==='Image 4612'&&r.row_locator==='right row 2');
assert(lanowy1844.exact_transcription.includes('Romani Lanowy'));
assert(lanowy1844.exact_transcription.includes('house_literal: 162'));
assert.equal(d.events.find(e=>e.source_record_id===d.record_equivalence.find(x=>x.comparison_record_id===lanowy1844.id).original_record_id).house_number_original,'153');
console.log('Complete 1844 marriage copy: 8 records linked to original events, new surname reading and conflicting house designation retained.');
const deaths1844copy=death955.filter(r=>r.page_locator==='Image 4613');assert.equal(deaths1844copy.length,10);
for(const r of deaths1844copy){const f=d.fields.find(f=>f.record_id===r.id&&f.field_key==='burial_literal');assert(f&&f.value_normalized.startsWith('1844-'));}
for(const [date,h,birth] of [['1844-01-04','102','1810-01-22'],['1844-01-14','147','1843-12-23'],['1844-02-04','6','1840-03-23'],['1844-04-04','63','1821-08-31']]){
 const de=death148(date,h),be=at145(birth,h);assert.equal(role145(de,'deceased'),role145(be,'child'));assert.equal(role145(de,'father'),role145(be,'father'));assert.notEqual(role145(de,'deceased'),role145(de,'father'));
}
assert.equal(death148('1844-02-04','6').locality_normalized,'Mainych');
assert.equal(death148('1844-04-09','11').locality_normalized,'Mainych');
console.log('Ten 1844 death records: distinct burial dates retained, four birth-to-death identifications, same-name father and son separate, Mainych locality explicit.');
const death1844last=death955.filter(r=>r.page_locator==='Image 4614');assert.equal(death1844last.length,11);
for(const r of death1844last){const f=d.fields.find(f=>f.record_id===r.id&&f.field_key==='burial_literal');assert(f&&f.value_normalized.startsWith('1844-'));}
for(const [date,h,birth] of [['1844-06-10','118','1839-10-25'],['1844-09-20','172','1844-04-02'],['1844-10-17','13','1819-05-23'],['1844-11-25','116','1833-02-07']]){
 const de=death148(date,h),be=at145(birth,h);assert.equal(role145(de,'deceased'),role145(be,'child'));assert.equal(role145(de,'father'),role145(be,'father'));
}
const xeniaTwin=twins1844.find(e=>d.observations.some(o=>o.source_record_id===e.source_record_id&&o.role==='child'&&o.name_as_written==='Xenia'));
assert.equal(role145(death148('1844-11-13','8'),'deceased'),role145(xeniaTwin,'child'));
assert.notEqual(role145(death148('1844-11-13','8'),'deceased'),role145(twins1844.find(e=>e!==xeniaTwin),'child'));
console.log('Complete 1844 certified death copy: 21 deaths, separate burial dates, evidence-linked birth-to-death identities, one twin dies without merging sibling.');
const birth1845start=d.events.filter(e=>e.event_type==='birth'&&e.date_normalized?.startsWith('1845-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851');
assert.equal(birth1845start.length,40);
const eva1845=at145('1845-01-07','41'),julianna1845=at145('1845-01-24','101'),longin1845=at145('1845-01-25','31');
for(const e of [eva1845,julianna1845,longin1845])assert(e.citation.endsWith('#file-1007293'));
assert.equal(role145(longin1845,'father'),undefined);
assert(role145(longin1845,'maternal_grandmother_father_reference'));
assert(role145(longin1845,'maternal_grandmother_mother_reference'));
const wedding1843=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1843-11-07'&&e.house_number_original==='29'&&e.archive_ref==='Voloshcha museum 2-19');
assert.equal(role145(eva1845,'father'),role145(wedding1843,'groom'));
assert.equal(role145(eva1845,'mother'),role145(wedding1843,'bride'));
assert.notEqual(role145(eva1845,'paternal_grandmother_father_reference'),role145(wedding1843,'groom_maternal_grandfather_reference'));
console.log('1845 register begins: two marriages corroborate new parents, conflicting great-grandparent names remain separate; no invented father for Longin.');
assert.equal(birth1845start.filter(e=>e.citation.endsWith('#file-1007355')).length,6);
assert.equal(d.records.filter(r=>r.page_locator==='Image 4617').length,0);
const new1845=at145('1845-02-19','147'),dec1843=at145('1843-12-23','147');
assert.equal(role145(new1845,'father'),role145(dec1843,'father'));
assert.equal(role145(new1845,'mother'),role145(dec1843,'mother'));
assert.notEqual(role145(new1845,'child'),role145(dec1843,'child'));
const and1845=at145('1845-02-26','39'),prax1844=at145('1844-11-10','81');
assert.equal(role145(and1845,'paternal_grandmother_father_reference'),role145(prax1844,'maternal_grandmother_father_reference'));
assert.notEqual(role145(and1845,'paternal_grandmother_mother_reference'),role145(prax1844,'maternal_grandmother_mother_reference'));
console.log('Six February 1845 baptisms: refilmed duplicate excluded, Matias Wozniak independently corroborated and competing grandmother names preserved.');
assert.equal(birth1845start.filter(e=>e.citation.endsWith('#file-1007349')).length,6);
const cath1845=at145('1845-02-28','65'),anna1842=at145('1842-09-25','65');
for(const r of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(cath1845,r),role145(anna1842,r));
const jul1845=at145('1845-03-27','55'),anna1841=at145('1841-08-03','55');
for(const r of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(jul1845,r),role145(anna1841,r));
const evaMarch1845=at145('1845-03-15','32');
assert.equal(role145(evaMarch1845,'father'),undefined);assert(role145(evaMarch1845,'maternal_grandmother_father_reference'));
console.log('Six February–March births: 1842 and 1841 siblings exactly corroborated, father unnamed where not stated.');
assert.equal(birth1845start.filter(e=>e.citation.endsWith('#file-1007334')).length,6);
const eva86=at145('1845-03-29','86'),jul86=at145('1842-12-14','86');
for(const r of ['father','mother','paternal_grandfather_reference','maternal_grandfather_reference','sponsor','godmother'])assert.equal(role145(eva86,r),role145(jul86,r));
const pet148=at145('1845-06-03','148'),dem148=at145('1841-11-08','148');
for(const r of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(pet148,r),role145(dem148,r));
assert.notEqual(role145(pet148,'father'),role145(at145('1844-04-01','148'),'father'));
console.log('Six March–August births: exact siblings and named sponsors, distinct Czerewko households.');
assert.equal(birth1845start.filter(e=>e.citation.endsWith('#file-1007329')).length,6);
const cosmas1845=at145('1845-03-28','33'),damian1845=at145('1845-09-27','54');
for(const r of ['paternal_grandfather_reference','paternal_grandmother_reference','paternal_grandmother_father_reference','paternal_grandmother_mother_reference'])assert.equal(role145(cosmas1845,r),role145(damian1845,r));
assert.notEqual(role145(cosmas1845,'father'),role145(damian1845,'father'));
assert.equal(role145(at145('1845-09-29','69'),'father'),undefined);
const prax1845=at145('1845-10-19','81');
assert.notEqual(role145(prax1845,'child'),role145(prax1844,'child'));
assert.notEqual(role145(prax1845,'father'),role145(prax1844,'father'));
console.log('September–October births: Matyk sibling parents corroborated across households, distinct same-name children, unnamed father preserved.');
assert.equal(birth1845start.filter(e=>e.citation.endsWith('#file-1007338')).length,7);
const and46=at145('1845-10-26','46'),joach46=at145('1839-08-28','46');
for(const r of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','godfather'])assert.equal(role145(and46,r),role145(joach46,r));
assert.notEqual(role145(and46,'maternal_grandmother_reference'),role145(joach46,'maternal_grandmother_reference'));
const john1=at145('1845-12-01','1'),john13=at145('1845-12-02','13');
assert.equal(john1.locality_normalized,'Mainych');assert.equal(john13.locality_normalized,'Mainych');
assert.notEqual(role145(john1,'child'),role145(john13,'child'));
assert.equal(role145(john13,'father'),role145(at145('1841-08-12','13'),'father'));
console.log('Seven October–December births: two Mainych same-named newborns distinct, Matyk lineage corroborated and differing grandmother claims preserved.');
assert.equal(birth1845start.filter(e=>e.citation.endsWith('#file-1007258')).length,6);
const and50=at145('1845-12-07','50'),anna54=at145('1845-09-27','54');
for(const r of ['maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(and50,r),role145(anna54,r));
assert.equal(d.observations.find(o=>o.source_record_id===and50.source_record_id&&o.role==='godmother').person_id,role145(anna54,'mother'));
assert.equal(d.observations.find(o=>o.source_record_id===and50.source_record_id&&o.role==='sponsor_spouse_reference').person_id,role145(anna54,'father'));
assert.notEqual(role145(and50,'mother'),role145(anna54,'mother'));
const maria11=at145('1845-12-28','11'),oldMaria11=at145('1839-01-30','11');
assert.equal(maria11.locality_normalized,'Mainych');assert.equal(at145('1845-12-20','21').locality_normalized,'Mainych');assert.equal(role145(maria11,'father'),role145(oldMaria11,'father'));assert.notEqual(role145(maria11,'child'),role145(oldMaria11,'child'));
console.log('Complete 1845 births: all 40 rows, Fedeka sisters and marriage corroborated by godparent, Mainych explicit, children distinct.');
const death1845=d.events.filter(e=>e.event_type==='death'&&e.date_normalized.startsWith('1845-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha deaths 1843–1851');
assert.equal(death1845.length,46);
for(const e of death1845)assert(d.fields.find(f=>f.record_id===e.source_record_id&&f.field_key==='burial_literal').value_normalized);
assert.equal(d.fields.find(f=>f.record_id===death148('1845-12-31','52').source_record_id&&f.field_key==='burial_literal').value_normalized,'1846-01-02');
for(const [dd,h,bd] of [['1845-02-06','72','1842-12-12'],['1845-03-01','123','1825-05-09'],['1845-03-15','121','1842-11-10'],['1845-04-06','121','1835-08-26'],['1845-06-01','178','1843-02-16'],['1845-07-20','146','1843-12-02'],['1845-07-29','187','1843-03-18'],['1845-08-05','52','1844-11-24'],['1845-08-10','147','1844-10-11'],['1845-09-07','29','1844-09-14'],['1845-09-11','5','1843-07-22'],['1845-09-11','26','1844-12-16'],['1845-10-14','119','1819-09-19'],['1845-11-03','36','1843-06-17']]){
 const de=death148(dd,h),be=(h==='187'?d.events.find(e=>e.event_type==='birth'&&e.date_normalized===bd&&e.house_number_original===h&&e.row_locator==='right row 5'):at145(bd,h));assert.equal(role145(de,'deceased'),role145(be,'child'));assert.equal(role145(de,'father'),role145(be,'father'));
}
for(const [dd,h,bd] of [['1845-03-19','32','1845-03-15'],['1845-03-20','31','1845-01-25']]){
 const de=death148(dd,h),be=at145(bd,h);assert.equal(role145(de,'deceased'),role145(be,'child'));assert.equal(role145(de,'mother'),role145(be,'mother'));assert.equal(role145(de,'father'),undefined);
}
assert.notEqual(role145(death148('1845-02-02','32'),'deceased'),role145(death148('1845-04-05','32'),'deceased'));
assert.equal(death148('1845-09-11','5').locality_normalized,'Mainych');
assert.equal(death148('1845-11-30','10').locality_normalized,'Mainych');
assert.equal(role145(death148('1845-11-23','161'),'deceased'),role145(at145('1845-10-05','161'),'paternal_grandmother_reference'));
console.log('Complete 1845 death register: 46 deaths, burial rollover, 18 life-history matches, Mainych explicit, distinct namesakes.');
const birth1846=d.events.filter(e=>e.event_type==='birth'&&e.date_normalized?.startsWith('1846-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851');
assert.equal(birth1846.length,60);
for(const e of birth1846)assert(d.events.some(b=>b.event_type==='baptism'&&b.source_record_id===e.source_record_id));
for(const [h,n] of [['1007319',7],['1007321',14],['1007284',16],['1007300',15],['1007266',8]])assert.equal(birth1846.filter(e=>e.citation.endsWith('#file-'+h)).length,n);
const twins1846=(date,house)=>birth1846.filter(e=>e.date_normalized===date&&e.house_number_original===house);
for(const [date,house] of [['1846-04-11','85'],['1846-12-08','145']]){
 const t=twins1846(date,house);assert.equal(t.length,2);assert.notEqual(role145(t[0],'child'),role145(t[1],'child'));for(const r of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(t[0],r),role145(t[1],r));
}
assert.equal(role145(at145('1846-06-27','63'),'father'),role145(at145('1820-01-02','68'),'child'));
assert.equal(role145(at145('1846-06-21','26'),'father'),role145(at145('1816-11-06','25'),'child'));
assert.equal(role145(at145('1846-12-10','165'),'father'),role145(at145('1828-05-24','165'),'child'));
assert.equal(role145(at145('1846-07-17','6'),'maternal_grandfather_reference'),role145(at145('1846-06-23','170'),'paternal_grandfather_reference'));
assert.equal(role145(at145('1846-07-17','6'),'maternal_grandmother_reference'),role145(at145('1846-06-23','170'),'paternal_grandmother_reference'));
assert.equal(role145(at145('1846-04-01','114'),'father'),undefined);
assert.equal(role145(at145('1846-11-29','175'),'father'),undefined);
assert.equal(at145('1846-03-10','34').locality_normalized,'Mainych');assert.equal(at145('1846-06-18','5').locality_normalized,'Mainych');assert.equal(at145('1846-10-02','1').locality_normalized,'Mainych');
assert.equal(d.fields.find(f=>f.record_id===at145('1846-12-16','73').source_record_id&&f.field_key==='sex').value_as_written,'M');
console.log('1846 certified births complete: 60 events, both twin pairs distinct, birth-to-parent identities, sibling links, Mainych and contradictory source sex mark preserved.');
const copy1846=m955.filter(r=>['Image 4631','Image 4632'].includes(r.page_locator));
assert.equal(copy1846.length,8);
const orig1846=r=>d.events.find(e=>e.event_type==='marriage'&&e.source_record_id===d.record_equivalence.find(q=>q.comparison_record_id===r.id).original_record_id);
const copyFeuronia=copy1846.find(r=>r.page_locator==='Image 4631'&&r.row_locator==='right row 2');
assert(copyFeuronia.exact_transcription.includes('Feuronia Baran'));assert(copyFeuronia.exact_transcription.includes('Joanne Hruszczak'));assert.equal(orig1846(copyFeuronia).date_normalized,'1846-02-16');
for(const [page,loc,copyDate,origDate] of [['Image 4631','right row 5','1846-06-11','1846-06-14'],['Image 4632','left row 1','1846-10-18','1846-10-15']]){
 const r=copy1846.find(r=>r.page_locator===page&&r.row_locator===loc);assert.equal(orig1846(r).date_normalized,origDate);assert.equal(d.fields.find(f=>f.record_id===r.id&&f.field_key==='date_literal').value_normalized,copyDate);
}
assert(copy1846.find(r=>r.page_locator==='Image 4632'&&r.row_locator==='left row 3').exact_transcription.includes('Danielis Stebelski'));
console.log('1846 marriages: eight certified comparison records, Feuronia Baran corroborated, source date and parent conflicts retained with no duplicate weddings.');
const death1846=d.events.filter(e=>e.event_type==='death'&&e.date_normalized.startsWith('1846-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha deaths 1843–1851');
assert.equal(death1846.length,54);
assert.equal(death1846.filter(e=>e.citation.endsWith('#file-1007366')).length,34);
assert.equal(death1846.filter(e=>e.citation.endsWith('#file-1007314')).length,20);
assert.equal(d.records.filter(r=>r.page_locator==='Image 4633').length,0);
for(const e of death1846)assert(d.fields.find(f=>f.record_id===e.source_record_id&&f.field_key==='burial_literal').value_normalized);
const at1846death=(dd,h)=>death1846.find(e=>e.date_normalized===dd&&e.house_number_original===h);
for(const [dd,h,bd,bh,rloc] of [['1846-01-05','6','1845-12-18','6'],['1846-01-10','21','1844-04-10','21'],['1846-02-02','182','1830-08-18','182'],['1846-02-11','120','1840-11-18','120'],['1846-03-12','85','1845-02-23','85'],['1846-04-15','85','1846-04-11','85','left row 5, twin 2'],['1846-09-12','167','1844-07-26','167'],['1846-10-09','49','1846-10-03','49'],['1846-10-17','59','1846-09-26','59'],['1846-10-25','150','1846-01-08','150'],['1846-11-30','26','1846-11-25','26'],['1846-12-08','145','1846-12-08','145','left row 2, twin 2'],['1846-12-11','72','1846-07-07','72'],['1846-12-16','187','1846-07-14','187']]){
 const de=at1846death(dd,h),be=rloc?birth1846.find(e=>e.date_normalized===bd&&e.house_number_original===bh&&e.row_locator===rloc):at145(bd,bh);
 assert.equal(role145(de,'deceased'),role145(be,'child'));assert.equal(role145(de,'father'),role145(be,'father'));
 if(dd>='1846-10-09') {
 assert.equal(role145(de,'mother'),role145(be,'mother'));assert.equal(role145(de,'maternal_grandmother_reference'),role145(be,'maternal_grandmother_reference'));
 if(dd==='1846-12-08')assert.notEqual(role145(de,'maternal_grandfather_reference'),role145(be,'maternal_grandfather_reference'));else assert.equal(role145(de,'maternal_grandfather_reference'),role145(be,'maternal_grandfather_reference'));
 }
}
assert.equal(at1846death('1846-01-10','21').locality_normalized,'Mainych');
const uncertainNicolaus=at1846death('1846-12-11','17');
assert.notEqual(role145(uncertainNicolaus,'deceased'),role145(at145('1829-05-19','17'),'child'));
assert.notEqual(role145(uncertainNicolaus,'deceased'),role145(at145('1829-11-19','17'),'child'));
console.log('1846 death register complete: 54 deaths with burial dates; twins distinguished; multigeneration death pedigrees linked and conflicting grandparents retained.');
const birth1847=d.events.filter(e=>e.event_type==='birth'&&e.date_normalized?.startsWith('1847-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851');
assert.equal(birth1847.length,47);
const b1847=(page,row)=>birth1847.find(e=>d.records.find(r=>r.id===e.source_record_id).page_locator===page&&e.row_locator===row);
const still1847=birth1847.filter(e=>d.records.find(r=>r.id===e.source_record_id).record_type==='stillbirth');
assert.equal(still1847.length,2);assert.notEqual(role145(still1847[0],'child'),role145(still1847[1],'child'));
for(const e of still1847){
 assert.equal(e.locality_normalized,'Mainych');assert.equal(d.events.filter(q=>q.source_record_id===e.source_record_id).length,1);
 assert.equal(d.fields.find(f=>f.record_id===e.source_record_id&&f.field_key==='birth_outcome').value_as_written,'stillborn');
 assert(!ix.roleRows.get(e.id).some(o=>['godfather','godmother','sponsor','baptizing_priest'].includes(o.role)));
 assert(role145(e,'father'));assert(role145(e,'mother'));
}
const twins1847=[b1847('Image 4637','right row 3'),b1847('Image 4637','right row 4')];
assert(twins1847.every(e=>e.house_number_original==='21'&&e.date_normalized==='1847-07-27'));
assert.notEqual(role145(twins1847[0],'child'),role145(twins1847[1],'child'));
for(const r of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(twins1847[0],r),role145(twins1847[1],r));
assert.notEqual(role145(twins1847[0],'father'),role145(at145('1844-04-06','21'),'father'));
const podluski1847=b1847('Image 4636','right row 5');assert(d.records.find(r=>r.id===podluski1847.source_record_id).exact_transcription.includes('Michael Janowski'));
const podBaptism1847=d.events.find(e=>e.source_record_id===podluski1847.source_record_id&&e.event_type==='baptism');assert(role145(podBaptism1847,'baptizing_priest'));
const gab1847=b1847('Image 4638','right row 5'),gab1844=at145('1844-10-21','99');
for(const r of ['father','mother','maternal_grandfather_reference','maternal_grandmother_reference','maternal_grandmother_father_reference'])assert.equal(role145(gab1847,r),role145(gab1844,r));
assert.notEqual(role145(gab1847,'child'),role145(gab1844,'child'));
assert.equal(d.events.filter(e=>e.event_type==='baptism'&&e.date_normalized?.startsWith('1847-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851').length,45);
console.log('Complete 1847 births: 47 entries, 45 baptisms, two explicitly recorded stillbirths, distinct twins, documented clergy and direct Terszak/Matyk corroboration.');
assert.equal(role145(podBaptism1847,'baptizing_priest'),role145(podluski1847,'maternal_grandfather_reference'));
assert.equal(role145(podBaptism1847,'sponsor_spouse_reference'),role145(podluski1847,'maternal_grandfather_reference'));
assert.equal(role145(podBaptism1847,'godmother'),role145(podluski1847,'maternal_grandmother_reference'));
console.log('Clergy genealogy: same named maternal grandfather officiated and maternal grandmother sponsored the baptism.');
const death1847=d.events.filter(e=>e.event_type==='death'&&e.date_normalized?.startsWith('1847-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha deaths 1843–1851');
assert.equal(death1847.length,84);
const d1847=(p,r)=>death1847.find(e=>d.records.find(x=>x.id===e.source_record_id).page_locator===p&&e.row_locator===r);
const deathRoleMatches1847=[['Image 4635','right row 1','Image 4641','right row 3'],['Image 4637','left row 2','Image 4641','right row 23'],['Image 4636','right row 5','Image 4642','left row 6'],['Image 4637','right row 3','Image 4642','right row 6'],['Image 4637','right row 4','Image 4642','right row 10'],['Image 4636','left row 2','Image 4642','right row 12'],['Image 4638','left row 2','Image 4642','right row 16'],['Image 4639','left row 2','Image 4643','left row 11']];
for(const [bp,br,dp,dr] of deathRoleMatches1847){const b=b1847(bp,br),e=d1847(dp,dr);assert.equal(role145(b,'child'),role145(e,'deceased'));assert.equal(role145(b,'father'),role145(e,'father'));assert.equal(role145(b,'mother'),role145(e,'mother'));}
assert.notEqual(role145(d1847('Image 4642','right row 6'),'deceased'),role145(d1847('Image 4642','right row 10'),'deceased'));
const elderCath1847=d1847('Image 4642','left row 20'),infantCath1847=d1847('Image 4643','left row 11');assert.notEqual(role145(elderCath1847,'deceased'),role145(infantCath1847,'deceased'));assert.equal(role145(elderCath1847,'father'),role145(infantCath1847,'father'));
const motherOnly1847=d1847('Image 4641','right row 1');assert(role145(motherOnly1847,'mother'));assert(role145(motherOnly1847,'maternal_grandfather_reference'));assert(!role145(motherOnly1847,'father'));
const pairEpidemic1847=[d1847('Image 4643','right row 2'),d1847('Image 4643','right row 3')];assert(pairEpidemic1847.every(e=>e.date_normalized==='1847-12-24'&&e.house_number_original==='163'));assert.equal(role145(pairEpidemic1847[0],'deceased'),role145(pairEpidemic1847[1],'spouse'));assert.notEqual(role145(pairEpidemic1847[0],'deceased'),role145(pairEpidemic1847[1],'deceased'));
const conflictingEva1847=d1847('Image 4643','left row 13');assert.notEqual(role145(conflictingEva1847,'deceased'),role145(at145('1840-02-13','20'),'child'));
const marriageCopy1847=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/955 — Voloshcha marriages 1843–1851'&&r.page_locator==='Image 4640');assert.equal(marriageCopy1847.length,4);
assert(marriageCopy1847.every(r=>d.record_equivalence.some(x=>x.comparison_record_id===r.id)));
console.log('Complete 1847 death and marriage registers: 84 deaths, 4 corroborating marriage records, two twins distinct, name reuse, mother-only pedigree, simultaneous spouse epidemic deaths, conflicting death candidates retained.');
const birth1848=d.events.filter(e=>e.event_type==='birth'&&e.date_normalized?.startsWith('1848-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851');
assert.equal(birth1848.length,31);
const b1848=(page,row)=>birth1848.find(e=>d.records.find(r=>r.id===e.source_record_id).page_locator===page&&e.row_locator===row);
for(const [page,count] of [['Image 4648',4],['Image 4649',7],['Image 4650',7],['Image 4651',9],['Image 4652',4]])assert.equal(birth1848.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator===page).length,count);
const twins1848=[b1848('Image 4649','left row 3'),b1848('Image 4649','left row 4')];assert(twins1848.every(e=>e.date_normalized==='1848-03-17'&&e.house_number_original==='26'));assert.notEqual(role145(twins1848[0],'child'),role145(twins1848[1],'child'));
for(const r of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(twins1848[0],r),role145(twins1848[1],r));
for(const x of [b1848('Image 4649','left row 1'),b1848('Image 4649','right row 2')]){assert(!role145(x,'father'));assert(role145(x,'mother'));}
for(const x of [b1848('Image 4649','right row 2'),b1848('Image 4649','right row 3')])assert(x.date_original.includes('month unstated'));
assert.equal(b1848('Image 4648','right row 2').locality_normalized,'Mainych');assert.equal(b1848('Image 4650','left row 2').locality_normalized,'Mainych');
const julian1848=b1848('Image 4650','left row 1');const julianBap1848=d.events.find(e=>e.source_record_id===julian1848.source_record_id&&e.event_type==='baptism');
assert.equal(role145(julian1848,'maternal_grandfather_reference'),role145(julianBap1848,'baptizing_priest'));assert(role145(julianBap1848,'godfather'));assert(role145(julianBap1848,'godmother'));assert(role145(julianBap1848,'sponsor_spouse_reference'));
assert.equal(role145(julian1848,'father'),role145(podluski1847,'father'));assert.equal(role145(julian1848,'mother'),role145(podluski1847,'mother'));assert.notEqual(role145(julian1848,'child'),role145(podluski1847,'child'));
const pin1848=b1848('Image 4648','right row 1'),nec1848=b1848('Image 4650','left row 3');assert.equal(role145(pin1848,'maternal_grandfather_reference'),role145(nec1848,'maternal_grandfather_reference'));assert.equal(role145(pin1848,'maternal_grandmother_reference'),role145(nec1848,'maternal_grandmother_reference'));assert.notEqual(role145(pin1848,'mother'),role145(nec1848,'mother'));
assert.equal(role145(pin1848,'maternal_grandmother_father_reference'),role145(nec1848,'maternal_grandmother_father_reference'));
console.log('1848 birth register complete: 31 rows, distinct twins and sponsor roles, mother-only births, stated and inferred dates, original clergy and Czayka relationships.');
const death1848=d.events.filter(e=>e.event_type==='death'&&e.date_normalized?.startsWith('1848-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha deaths 1843–1851');
assert.equal(death1848.length,84);
const d1848=(page,row)=>death1848.find(e=>d.records.find(r=>r.id===e.source_record_id).page_locator===page&&e.row_locator===row);
const match1848=(date,house)=>death1848.find(e=>e.date_normalized===date&&e.house_number_original===house);
const tDeath1848=[d1848('Image 4657','left row 5'),d1848('Image 4657','left row 6')];
for(let i=0;i<2;i++){assert.equal(role145(tDeath1848[i],'deceased'),role145(twins1848[i],'child'));assert.equal(tDeath1848[i].date_normalized,'1848-03-22');assert.equal(role145(tDeath1848[i],'father'),role145(twins1848[i],'father'));}
assert.notEqual(role145(tDeath1848[0],'deceased'),role145(tDeath1848[1],'deceased'));
const epidemic1848=[d1848('Image 4655','right row 7'),d1848('Image 4655','right row 8')];
for(const r of ['father','mother','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(epidemic1848[0],r),role145(epidemic1848[1],r));
assert.notEqual(role145(epidemic1848[0],'deceased'),role145(epidemic1848[1],'deceased'));
const regina1848=d1848('Image 4655','right row 6');assert.notEqual(role145(regina1848,'deceased'),role145(epidemic1848[0],'mother'));
const czayka1848=d1848('Image 4657','right row 2');assert.equal(czayka1848.date_normalized,'1848-05-01');assert.equal(czayka1848.house_number_original,'39');assert.equal(role145(czayka1848,'deceased'),role145(at145('1820-09-26','39'),'father'));
const marriageCopy1848=m955.filter(r=>['Image 4652','Image 4654','Image 4655'].includes(r.page_locator));assert.equal(marriageCopy1848.length,16);assert(marriageCopy1848.every(r=>d.record_equivalence.some(x=>x.comparison_record_id===r.id)));
for(const [dd,dh,bd,bh] of [['1848-09-11','184','1843-09-15','143'],['1848-09-16','149','1844-03-30','119'],['1848-09-24','88','1845-01-24','101'],['1848-10-01','17','1839-01-27','17'],['1848-10-02','9','1843-04-25','9'],['1848-10-14','201','1836-10-28','22'],['1848-10-24','114','1838-07-27','114']]){
 const de=dd==='1848-09-16'?d1848('Image 4658','left row 10'):match1848(dd,dh),be=at145(bd,bh);assert.equal(role145(de,'deceased'),role145(be,'child'));assert.equal(role145(de,'father'),role145(be,'father'));assert.equal(role145(de,'mother'),role145(be,'mother'));
}
console.log('1848 deaths and marriage copies complete: 84 deaths, 16 certified comparisons, twins, epidemic family, documented adult death and birth-to-death identities.');
const birth1849=d.events.filter(e=>e.event_type==='birth'&&e.date_normalized?.startsWith('1849-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851');assert.equal(birth1849.length,78);
const b1849=(image,row)=>birth1849.find(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+image&&e.row_locator===row);
const serials1849=birth1849.filter(e=>d.fields.some(f=>f.record_id===e.source_record_id&&f.field_key==='serial_number'&&f.value_as_written));
assert.equal(serials1849.length,72);
assert.equal(new Set(serials1849.map(e=>d.fields.find(f=>f.record_id===e.source_record_id&&f.field_key==='serial_number').value_as_written)).size,72);
assert(serials1849.every(e=>!e.house_number_original&&!d.house_observations.some(h=>h.event_id===e.id)));
const numbered1849=birth1849.filter(e=>e.house_number_original);
assert.equal(numbered1849.length,6);assert.deepEqual(numbered1849.map(e=>e.house_number_original).sort(),['123','25','27','33','8','94']);
assert.equal(b1849(4668,'left row 2').date_normalized,'1849-04-30');
const ack1849=b1849(4667,'left row 2');assert(role145(ack1849,'father'));assert(d.fields.find(f=>f.record_id===ack1849.source_record_id&&f.field_key==='paternity_note').value_as_written.includes('Simeon Sakalec'));
assert(d.relationships.some(r=>r.predicate==='father_of'&&r.subject_person_id===role145(ack1849,'father')&&r.object_person_id===role145(ack1849,'child')&&r.record_id===ack1849.source_record_id));
assert.equal(d.fields.find(f=>f.record_id===ack1849.source_record_id&&f.field_key==='legitimacy').value_as_written,'Illegitimi');
for(const [image,row] of [[4662,'left row 4'],[4664,'left row 1'],[4664,'right row 4'],[4668,'left row 3'],[4669,'left row 2']])assert(!role145(b1849(image,row),'father'));
const widow1849=b1849(4668,'left row 3');assert(role145(widow1849,'mother_former_spouse_reference'));assert(d.relationships.some(r=>r.predicate==='former_spouse_of'&&r.subject_person_id===role145(widow1849,'mother_former_spouse_reference')&&r.object_person_id===role145(widow1849,'mother')&&r.record_id===widow1849.source_record_id));
const s1849=b1849(4662,'left row 4');const cath1856=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1856-07-27'&&d.records.find(r=>r.id===e.source_record_id).page_locator==='PDF page 37'&&e.row_locator==='right row 1');
assert.equal(role145(s1849,'mother'),role145(cath1856,'bride'));assert.equal(role145(s1849,'maternal_grandfather_reference'),role145(cath1856,'bride_father'));assert.equal(role145(s1849,'maternal_grandmother_reference'),role145(cath1856,'bride_mother'));
const bornJune1849=[b1849(4664,'left row 3'),b1849(4664,'left row 4')];assert.notEqual(role145(bornJune1849[0],'child'),role145(bornJune1849[1],'child'));assert.notEqual(role145(bornJune1849[0],'father'),role145(bornJune1849[1],'father'));
const newTwinSibling=b1849(4663,'left row 2');assert.notEqual(role145(newTwinSibling,'child'),role145(twins1848[0],'child'));assert.equal(role145(newTwinSibling,'father'),role145(twins1848[0],'father'));assert.equal(role145(newTwinSibling,'mother'),role145(twins1848[0],'mother'));
const newBokato=b1849(4668,'right row 1');assert.equal(role145(newBokato,'father'),role145(b1847('Image 4639','left row 3'),'father'));assert.notEqual(role145(newBokato,'child'),role145(b1847('Image 4639','left row 3'),'child'));
console.log('1849 births complete: all 78 entries, explicit serial/house distinction, acknowledged father, widow relationships and distinct children with reconciled parents.');
const death1849=d.events.filter(e=>e.event_type==='death'&&e.date_normalized?.startsWith('1849-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha deaths 1843–1851');
assert.equal(death1849.length,44);
const d1849=(image,row)=>death1849.find(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+image&&e.row_locator===row);
for(const [image,n] of [[4672,14],[4674,23],[4675,7]])assert.equal(death1849.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+image).length,n);
const copy1849=m955.filter(r=>['Image 4669','Image 4671','Image 4672'].includes(r.page_locator));assert.equal(copy1849.length,15);
assert(copy1849.every(r=>d.record_equivalence.some(x=>x.comparison_record_id===r.id)));
for(const event of death1849)assert(d.fields.find(f=>f.record_id===event.source_record_id&&f.field_key==='burial_literal').value_normalized);
for(const [bi,br,di,dr] of [[4661,'left row 1',4672,'right row 11'],[4661,'left row 2',4674,'left row 1'],[4663,'left row 4',4674,'left row 11'],[4660,'right row 2',4674,'right row 2'],[4662,'right row 3',4674,'right row 3'],[4663,'right row 4',4674,'right row 5'],[4663,'left row 1',4674,'right row 9'],[4665,'right row 3',4674,'right row 10'],[4666,'right row 5',4674,'right row 11'],[4667,'right row 2',4675,'left row 1'],[4666,'right row 1',4675,'left row 3'],[4663,'right row 2',4675,'left row 4'],[4668,'right row 3',4675,'left row 6'],[4662,'right row 1',4675,'left row 7']]){
 const be=b1849(bi,br),de=d1849(di,dr);assert.equal(role145(be,'child'),role145(de,'deceased'));assert.equal(role145(be,'father'),role145(de,'father'));assert.equal(role145(be,'mother'),role145(de,'mother'));
 if(bi<4668)assert(!be.house_number_original&&de.house_number_original);
}
assert.equal(b1849(4668,'right row 3').house_number_original,'123');assert.equal(d1849(4675,'left row 6').house_number_original,'182');
const longinus1849=b1849(4664,'right row 4'),longDeath1849=d1849(4675,'left row 2');assert.equal(role145(longinus1849,'child'),role145(longDeath1849,'deceased'));assert.equal(role145(longinus1849,'mother'),role145(longDeath1849,'mother'));assert(!role145(longDeath1849,'father'));
const reginaDeath1849=d1849(4674,'left row 6'),mariaDeath1849=d1849(4674,'right row 6'),maria1848=b1848('Image 4648','right row 4');assert.equal(role145(reginaDeath1849,'deceased'),role145(maria1848,'mother'));assert.equal(role145(mariaDeath1849,'deceased'),role145(maria1848,'child'));assert.equal(role145(mariaDeath1849,'mother'),role145(reginaDeath1849,'deceased'));
const julianDeath1849=d1849(4674,'left row 7');assert.equal(role145(julianDeath1849,'deceased'),role145(at145('1844-10-21','99'),'child'));assert.equal(role145(julianDeath1849,'maternal_grandfather_reference'),role145(at145('1844-10-21','99'),'maternal_grandfather_reference'));
const pinDeath1849=d1849(4674,'right row 7');assert.equal(role145(pinDeath1849,'father'),role145(pin1848,'father'));assert.equal(role145(pinDeath1849,'mother'),role145(pin1848,'mother'));assert.notEqual(role145(pinDeath1849,'deceased'),role145(pin1848,'child'));
const h65s=[d1849(4672,'right row 10'),d1849(4672,'right row 14')];assert.equal(role145(h65s[0],'father'),role145(h65s[1],'father'));assert.notEqual(role145(h65s[0],'deceased'),role145(h65s[1],'deceased'));
console.log('1849 death and marriage register complete: 44 deaths and 15 comparison records, explicit birth/death house history, distinct namesakes and parent-only relationships.');
const b1850s=d.events.filter(e=>e.event_type==='birth'&&e.date_normalized?.startsWith('1850-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851');
assert.equal(b1850s.length,65);
const b1850=(image,row)=>b1850s.find(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+image&&e.row_locator===row);
for(const [page,n] of [[4677,5],[4678,10],[4679,9],[4680,12],[4681,12],[4682,12],[4683,5]])assert.equal(b1850s.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+page).length,n);
assert(b1850s.every(e=>e.house_number_original));
const twins1850=[b1850(4682,'right row 3 twin 1'),b1850(4682,'right row 3 twin 2')];assert.notEqual(role145(twins1850[0],'child'),role145(twins1850[1],'child'));assert.equal(role145(twins1850[0],'father'),role145(twins1850[1],'father'));assert.equal(role145(twins1850[0],'mother'),role145(twins1850[1],'mother'));
const paulina1850=b1850(4678,'right row 4'),paulinaBap=d.events.find(e=>e.source_record_id===paulina1850.source_record_id&&e.event_type==='baptism'),paulinaRites=d.events.find(e=>e.source_record_id===paulina1850.source_record_id&&e.event_type==='supplemental_baptism_confirmation');
assert.equal(paulinaBap.date_normalized,'1850-03-11');assert.equal(paulinaRites.date_normalized,'1850-06-18');assert(!role145(paulinaBap,'baptizing_priest'));assert.equal(role145(paulinaRites,'supplemental_ceremony_officiant'),role145(paulina1850,'paternal_grandfather_reference'));assert.equal(role145(paulinaRites,'child'),role145(paulina1850,'child'));
const boy1850=b1850(4680,'left row 2');assert(d.fields.find(f=>f.record_id===boy1850.source_record_id&&f.field_key==='paternity_note')?.value_as_written.includes('Hryn Dilajko'));assert(role145(boy1850,'father'));
const maria1850=b1850(4678,'left row 2'),maria1848b=b1848('Image 4649','right row 2');assert.equal(role145(maria1850,'mother'),role145(maria1848b,'mother'));assert.notEqual(role145(maria1850,'child'),role145(maria1848b,'child'));
assert.equal(b1850(4683,'left row 4').house_number_original,'188');
const elias1850=b1850(4681,'left row 5'),ben1850=b1850(4680,'left row 3');assert.equal(role145(elias1850,'paternal_grandfather_reference'),role145(ben1850,'maternal_grandfather_reference'));assert.equal(role145(elias1850,'paternal_grandmother_reference'),role145(ben1850,'maternal_grandmother_reference'));
console.log('Complete 1850 births: 65 entries, 65 baptisms and separately dated supplementary rite, distinct twins, named acknowledged father and source-backed family ties.');
const d1850s=d.events.filter(e=>e.event_type==='death'&&e.date_normalized?.startsWith('1850-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha deaths 1843–1851');
assert.equal(d1850s.length,34);
const d1850=(image,row)=>d1850s.find(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+image&&e.row_locator===row);
for(const [image,n] of [[4685,8],[4686,18],[4687,8]])assert.equal(d1850s.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+image).length,n);
assert(d1850s.every(e=>d.fields.find(f=>f.record_id===e.source_record_id&&f.field_key==='burial_literal')?.value_normalized));
const copy1850=m955.filter(r=>['Image 4683','Image 4684'].includes(r.page_locator));assert.equal(copy1850.length,7);
assert(copy1850.every(r=>d.record_equivalence.some(x=>x.comparison_record_id===r.id)));
const directOstap=d1850(4686,'right row 9');assert.equal(role145(directOstap,'deceased'),'33e8c00c-bba4-525b-b3e2-ff9499d4ea0c');assert.equal(directOstap.date_normalized,'1850-07-03');assert.equal(directOstap.house_number_original,'99');assert.notEqual(role145(directOstap,'deceased'),'e4e4bdc0-97b6-59fa-b2e0-9c1cdb36ef08');
for(const [bi,br,di,dr] of [[4678,'right row 3',4686,'left row 7'],[4679,'left row 3',4686,'right row 4'],[4680,'left row 4',4686,'right row 5'],[4680,'right row 2',4686,'right row 6'],[4678,'left row 6',4686,'right row 8'],[4681,'left row 5',4687,'left row 2'],[4681,'right row 5',4687,'left row 3'],[4677,'right row 2',4687,'left row 4'],[4682,'right row 1',4687,'left row 5'],[4682,'right row 3 twin 1',4687,'left row 6']])assert.equal(role145(b1850(bi,br),'child'),role145(d1850(di,dr),'deceased'));
assert.notEqual(role145(d1850(4687,'left row 6'),'deceased'),role145(twins1850[1],'child'));
assert.notEqual(role145(d1850(4685,'right row 2'),'deceased'),role145(b1850(4677,'right row 5'),'child'));
assert.equal(role145(d1850(4686,'right row 10'),'deceased'),role145(d1850(4687,'left row 1'),'mother'));
const nicolausFirstMarriage=d.events.find(e=>e.event_type==='marriage'&&e.archive_ref==='Voloshcha museum 2-19'&&e.row_locator==='right row 1'&&d.records.find(r=>r.id===e.source_record_id).page_locator==='PDF page 13');assert.equal(role145(d1850(4686,'right row 7'),'deceased'),role145(nicolausFirstMarriage,'bride'));assert.equal(role145(d1850(4686,'right row 7'),'spouse'),role145(nicolausFirstMarriage,'groom'));
console.log('Complete 1850 death register, seven certified marriage copies, Eustachius Terszak lifespan and separate namesake, linked children including deceased twin and mother/child deaths.');
const b1851s=d.events.filter(e=>e.event_type==='birth'&&e.date_normalized?.startsWith('1851-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha births 1843–1851');
assert.equal(b1851s.length,52);
const b1851=(image,row)=>b1851s.find(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+image&&e.row_locator===row);
for(const [page,n] of [[4689,7],[4690,14],[4691,11],[4692,14],[4693,6]])assert.equal(b1851s.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+page).length,n);
const serial1851=b1851s.map(e=>Number(d.fields.find(f=>f.record_id===e.source_record_id&&f.field_key==='serial_number')?.value_as_written)).sort((a,b)=>a-b);assert.deepEqual(serial1851,Array.from({length:52},(_,i)=>i+1));assert(b1851s.every(e=>e.house_number_original));
const twins1851=[b1851(4692,'right row 4'),b1851(4692,'right row 5')];assert.notEqual(role145(twins1851[0],'child'),role145(twins1851[1],'child'));assert.equal(role145(twins1851[0],'father'),role145(twins1851[1],'father'));assert.equal(role145(twins1851[0],'mother'),role145(twins1851[1],'mother'));assert.equal(role145(twins1851[0],'mother_former_spouse_reference'),role145(twins1851[1],'mother_former_spouse_reference'));assert.notEqual(role145(twins1851[0],'father'),role145(twins1851[0],'mother_former_spouse_reference'));for(const e of twins1851)assert(d.fields.find(f=>f.record_id===e.source_record_id&&f.field_key==='paternity_note')?.value_as_written.includes('Lucae et Sophiae'));
const twinbap1851=twins1851.map(e=>d.events.find(x=>x.source_record_id===e.source_record_id&&x.event_type==='baptism'));assert.equal(role145(twinbap1851[0],'godmother'),role145(twinbap1851[1],'godmother'));assert.notEqual(role145(twinbap1851[0],'godfather'),role145(twinbap1851[1],'godfather'));
const regina1851=b1851(4693,'left row 5'),reginaBap1851=d.events.find(e=>e.source_record_id===regina1851.source_record_id&&e.event_type==='baptism');
assert.equal(role145(regina1851,'paternal_grandfather_reference'),role145(thomas99,'bride_father'));assert.equal(role145(regina1851,'maternal_grandmother_father_reference'),role145(thomas99,'groom_father'));assert.equal(role145(reginaBap1851,'godmother'),role145(thomas99,'bride'));assert.equal(role145(reginaBap1851,'sponsor_spouse_reference'),role145(thomas99,'groom'));assert.notEqual(role145(regina1851,'mother'),role145(reginaBap1851,'godmother'));
assert.equal(b1851(4690,'right row 2').date_normalized,'1851-02-02');assert.equal(b1851(4692,'right row 4').house_number_original,'78');
console.log('Complete 1851 births: 52 serial numbers distinct from house numbers, acknowledged twins and separate male sponsors, documented Kostyrka–Czajka godparent connection and conflicting surname retained.');
const death1851=d.events.filter(e=>e.event_type==='death'&&e.date_normalized?.startsWith('1851-')&&e.archive_ref==='TsDIAL 201/4a/955 — Voloshcha deaths 1843–1851');assert.equal(death1851.length,46);
const d1851=(image,row)=>death1851.find(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+image&&e.row_locator===row);
for(const [page,n] of [[4695,12],[4696,26],[4697,8]])assert.equal(death1851.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+page).length,n);
assert(death1851.every(e=>d.fields.find(f=>f.record_id===e.source_record_id&&f.field_key==='burial_literal')?.value_normalized));
const copy1851=m955.filter(r=>['Image 4693','Image 4694'].includes(r.page_locator));assert.equal(copy1851.length,10);assert(copy1851.every(r=>d.record_equivalence.some(x=>x.comparison_record_id===r.id)));
for(const [bi,br,di,dr] of [[4690,'left row 3',4696,'left row 3'],[4690,'left row 5',4696,'left row 8'],[4690,'right row 3',4696,'left row 13'],[4691,'left row 3',4696,'right row 2'],[4690,'right row 2',4696,'right row 4'],[4689,'right row 1',4696,'right row 8'],[4692,'left row 1',4696,'right row 9'],[4691,'left row 4',4696,'right row 10'],[4689,'right row 7',4696,'right row 12'],[4692,'right row 5',4697,'left row 1'],[4693,'left row 4',4697,'left row 7'],[4693,'left row 6',4697,'left row 8']])assert.equal(role145(b1851(bi,br),'child'),role145(d1851(di,dr),'deceased'));
assert.equal(role145(d1851(4696,'left row 5'),'deceased'),role145(twins1850[1],'child'));assert.notEqual(role145(d1851(4696,'left row 5'),'deceased'),role145(twins1850[0],'child'));
assert.equal(role145(d1851(4697,'left row 1'),'deceased'),role145(twins1851[1],'child'));assert.notEqual(role145(d1851(4697,'left row 1'),'deceased'),role145(twins1851[0],'child'));
assert.equal(role145(d1851(4697,'left row 1'),'father'),role145(twins1851[1],'father'));assert.notEqual(role145(d1851(4697,'left row 1'),'father'),role145(twins1851[1],'mother_former_spouse_reference'));
const priest1851=d1851(4697,'left row 5'),julianDeath1851=d1851(4697,'left row 3');assert.equal(priest1851.date_normalized,'1851-11-17');assert.equal(role145(priest1851,'deceased'),role145(julian1848,'maternal_grandfather_reference'));assert.equal(role145(julianDeath1851,'deceased'),role145(julian1848,'child'));assert.equal(julianDeath1851.date_normalized,'1851-11-13');
assert.equal(d1851(4697,'left row 8').date_normalized,b1851(4693,'left row 6').date_normalized);assert.equal(d.fields.find(f=>f.record_id===d1851(4697,'left row 8').source_record_id&&f.field_key==='age').value_as_written,'1/4 hora');
assert.notEqual(role145(b1851(4690,'left row 3'),'father'),role145(d1851(4696,'left row 3'),'father'));
console.log('Complete 1851 deaths and certified marriage copies: 46 deaths, 10 independent citations, separate deceased twins, explicit acknowledged father, priest and grandson deaths, and conflicting father claims preserved.');
const deaths954=d.events.filter(e=>e.event_type==='death'&&e.archive_ref==='TsDIAL 201/4a/954 — Voloshcha deaths 1831–1842');
const d1831s=deaths954.filter(e=>e.date_normalized?.startsWith('1831-'));
assert.equal(d1831s.length,96);
const d1831=(img,row)=>d1831s.find(e=>e.row_locator===row&&d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+img);
for(const [page,n] of [[4488,10],[4489,21],[4490,23],[4491,22],[4492,20]])assert.equal(d1831s.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+page).length,n);
const cause1831=e=>d.fields.find(f=>f.record_id===e.source_record_id&&f.field_key==='cause').value_as_written;
assert.equal(d1831s.filter(e=>['Cholera','Cholera morbus','dto. Cholera'].includes(cause1831(e))).length,49);
assert.equal(d1831s.filter(e=>cause1831(e).includes('Epidemia')).length,4);
assert.equal(cause1831(d1831(4489,'left row 5')),'a fame mortuus');
assert(d1831s.every(e=>!d.fields.some(f=>f.record_id===e.source_record_id&&f.field_key==='burial_literal')));
assert.equal(d1831(4489,'left row 6').locality_normalized,'Mainych');assert.equal(d1831(4490,'right row 9 twin 1').locality_normalized,'Voloshcha parish (individual village not established)');
const birthAtlas=(archive,page,row)=>d.events.find(e=>e.event_type==='birth'&&e.archive_ref===archive&&e.row_locator===row&&d.records.find(r=>r.id===e.source_record_id).page_locator===page);
const twins1831=[d1831(4490,'right row 9 twin 1'),d1831(4490,'right row 9 twin 2')];
const twinBirths1818=[birthAtlas('Voloshcha school museum 2-22','PDF page 40','left row 3'),birthAtlas('Voloshcha school museum 2-22','PDF page 40','left row 4')];
for(let i=0;i<2;i++){assert.equal(role145(twins1831[i],'deceased'),role145(twinBirths1818[i],'child'));assert.equal(twins1831[i].date_normalized,'1831-08-07');assert.equal(cause1831(twins1831[i]),'dto. Cholera');}
assert.notEqual(role145(twins1831[0],'deceased'),role145(twins1831[1],'deceased'));assert.equal(role145(twins1831[0],'father'),role145(twins1831[1],'father'));
const petrus1831=d1831(4490,'right row 10'),petrus1821=birthAtlas('Voloshcha school museum 2-23','PDF page 6','left row 4');assert.equal(role145(petrus1831,'deceased'),role145(petrus1821,'child'));assert.equal(role145(petrus1831,'father'),role145(twins1831[0],'father'));assert.equal(petrus1831.date_normalized,'1831-08-09');assert.notEqual(role145(petrus1831,'deceased'),role145(twins1831[0],'deceased'));
assert.equal(role145(d1831(4491,'right row 3'),'deceased'),role145(d1831(4491,'right row 4'),'spouse'));assert.equal(role145(d1831(4491,'right row 3'),'deceased'),role145(d1831(4491,'right row 7'),'father'));
assert.equal(role145(d1831(4492,'left row 4'),'mother'),role145(d1831(4491,'left row 7'),'deceased'));assert(!role145(d1831(4492,'left row 4'),'father'));
const regina1831=birthAtlas('Voloshcha school museum 2-23','PDF page 39','right row 4');assert.equal(role145(regina1831,'child'),role145(d1831(4490,'left row 4'),'deceased'));assert.equal(role145(regina1831,'mother'),role145(d1831(4490,'left row 2'),'deceased'));
assert(d1831s.every(e=>d.records.find(r=>r.id===e.source_record_id).citation.startsWith('https://archium.tsdial.archives.gov.ua/file-viewer/138213#file-')));
console.log('Complete 1831 certified death register: 96 deaths, 49 explicit or ditto cholera, verified twins and sibling deaths, documented spouses, mother-only birth, no fabricated burials or locality.');
const d1832s=deaths954.filter(e=>e.date_normalized?.startsWith('1832-'));assert.equal(d1832s.length,39);
const d1832=(img,row)=>deaths954.find(e=>e.row_locator===row&&d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+img);
assert.equal(deaths954.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image 4493').length,18);
assert.equal(deaths954.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image 4494').length,22);
assert.equal(d1832(4494,'right row 12').date_normalized,'1833-01-02');
const anna1832=d1832(4493,'left row 6');assert.equal(anna1832.date_normalized,'1832-02-06');assert.equal(anna1832.house_number_original,'65');assert.equal(role145(anna1832,'deceased'),'dbcf9684-2d85-5c98-853a-1b116556ec80');assert.equal(role145(anna1832,'spouse'),'76720c0b-806b-5217-ab35-22e909251177');
const fedor1824=birthAtlas('Voloshcha school museum 2-23','PDF page 16','left row 3');assert.equal(role145(fedor1824,'mother'),role145(anna1832,'deceased'));assert.notEqual(role145(birthAtlas('Voloshcha school museum 2-23','PDF page 41','right row 1'),'mother'),role145(anna1832,'deceased'));
const joannes1826=birthAtlas('Voloshcha school museum 2-23','PDF page 25','right row 3'),joannes1825=birthAtlas('Voloshcha school museum 2-23','PDF page 21','left row 6');
assert.equal(role145(d1832(4493,'right row 4'),'deceased'),role145(joannes1826,'child'));assert.notEqual(role145(d1832(4493,'right row 4'),'deceased'),role145(joannes1825,'child'));
for(const [p,row,img,dr] of [[41,'left row 4',4494,'left row 3'],[21,'left row 7',4494,'left row 10'],[39,'right row 5',4494,'right row 1'],[40,'left row 1',4494,'right row 2'],[41,'right row 1',4494,'right row 3'],[41,'right row 2',4494,'right row 8']])assert.equal(role145(birthAtlas('Voloshcha school museum 2-23','PDF page '+p,row),'child'),role145(d1832(img,dr),'deceased'));
assert.equal(role145(d1832(4494,'left row 10'),'father'),role145(d1832(4494,'right row 1'),'father'));assert.notEqual(role145(d1832(4494,'left row 10'),'deceased'),role145(d1832(4494,'right row 1'),'deceased'));
console.log('Complete 1832 death register and first 1833 entry: Anna Kalamon ancestor, distinct same-name children and source-supported sibling life histories.');
const d1833s=deaths954.filter(e=>e.date_normalized?.startsWith('1833-'));assert.equal(d1833s.length,37);
const d1833=(img,row)=>deaths954.find(e=>e.row_locator===row&&d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+img);
for(const [page,n] of [[4495,24],[4496,20]])assert.equal(deaths954.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+page).length,n);
for(const [p,row,img,dr] of [[44,'left row 2',4495,'left row 1'],[44,'right row 6',4495,'left row 3'],[42,'left row 6',4495,'left row 7'],[43,'left row 1',4495,'left row 11'],[45,'left row 3',4495,'right row 2'],[43,'left row 5',4495,'right row 3'],[45,'right row 3',4495,'right row 4'],[41,'right row 4',4495,'right row 5'],[41,'right row 3',4495,'right row 8'],[43,'left row 6',4496,'left row 1'],[46,'right row 1',4496,'left row 10'],[48,'left row 7',4496,'right row 6'],[47,'left row 1',4496,'right row 9']])assert.equal(role145(birthAtlas('Voloshcha school museum 2-23','PDF page '+p,row),'child'),role145(d1833(img,dr),'deceased'));
const andreas1831=d1831(4489,'right row 1');assert.equal(role145(andreas1831,'deceased'),'85e02f96-a12b-5583-a574-a2fb75c14014');assert.equal(role145(andreas1831,'deceased'),role145(d1833(4496,'left row 5'),'father'));assert.equal(role145(andreas1831,'deceased'),role145(d1832(4493,'right row 5'),'father'));
assert.equal(role145(d1833(4495,'left row 9'),'deceased'),role145(d1833(4495,'right row 1'),'father'));
assert.equal(role145(d1833(4496,'right row 2'),'spouse'),role145(d1833(4496,'right row 5'),'deceased'));assert.equal(role145(d1833(4496,'right row 2'),'spouse'),role145(d1832(4494,'left row 10'),'father'));assert.notEqual(role145(d1833(4496,'right row 2'),'deceased'),role145(d1832(4494,'left row 10'),'deceased'));
console.log('Complete 1833 deaths and start of 1834: scarlet fever, verified families, stable earlier Andreas Terszak marriage UUID, separately recorded siblings.');
const d1834s=deaths954.filter(e=>e.date_normalized?.startsWith('1834-')),d1835s=deaths954.filter(e=>e.date_normalized?.startsWith('1835-'));assert.equal(d1834s.length,34);assert.equal(d1835s.length,25);
for(const [page,n] of [[4497,20],[4498,20],[4499,11]])assert.equal(deaths954.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+page).length,n);
const d1834=(img,row)=>deaths954.find(e=>e.row_locator===row&&d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+img);
const cyprian1834=d1834(4498,'left row 6'),cyprian1833=birthAtlas('Voloshcha school museum 2-23','PDF page 47','left row 7');assert.equal(role145(cyprian1834,'deceased'),role145(cyprian1833,'child'));assert.equal(role145(cyprian1834,'mother'),role145(cyprian1833,'mother'));assert(!role145(cyprian1834,'father'));assert.notEqual(role145(cyprian1834,'mother'),role145(anna1832,'deceased'));
assert.equal(role145(d1834(4497,'left row 5'),'father'),role145(d1834(4497,'left row 6'),'deceased'));
const antonius1834=birthAtlas('Voloshcha school museum 2-23','PDF page 48','right row 2'),parascevia1835=d1834(4499,'left row 9');assert.equal(role145(parascevia1835,'deceased'),role145(antonius1834,'mother'));assert.equal(role145(parascevia1835,'spouse'),role145(antonius1834,'father'));assert.equal(role145(d1834(4498,'left row 7'),'deceased'),role145(antonius1834,'child'));
assert.equal(role145(d1834(4497,'right row 7'),'deceased'),role145(birthAtlas('TsDIAL 201/4a/954 — Voloshcha births 1831–1835 parallel register','Image 4472','right row 4'),'child'));
assert.equal(role145(d1834(4499,'right row 1'),'deceased'),role145(birthAtlas('TsDIAL 201/4a/954 — Voloshcha births 1831–1835 parallel register','Image 4472','right row 5'),'child'));
assert.equal(cause1831(d1834(4499,'left row 1')),'in aqua suffocatum');
console.log('Complete 1834–35 death series: explicit mother-only identity, father and child deaths nine days apart, widow remarriage and distinct namesakes.');
const d1836s=deaths954.filter(e=>e.date_normalized?.startsWith('1836')),d1837s=deaths954.filter(e=>e.date_normalized?.startsWith('1837'));assert.equal(d1836s.length,21);assert.equal(d1837s.length,21);
for(const [page,n] of [[4508,16],[4509,5],[4519,12],[4520,9]])assert.equal(deaths954.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+page).length,n);
const d1836=(img,row)=>deaths954.find(e=>e.row_locator===row&&d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+img);
const helena1837=d1836(4520,'left row 9'),pantelemon1813Helena=birthAtlas('Voloshcha school museum 2-22','PDF page 23','left row 3');assert.equal(role145(helena1837,'deceased'),role145(pantelemon1813Helena,'mother'));assert.equal(role145(helena1837,'spouse'),role145(pantelemon1813Helena,'father'));assert.equal(helena1837.date_normalized,'1837-12-02');assert.equal(helena1837.house_number_original,'57');assert.equal(role145(birthAtlas('Voloshcha school museum 2-24','PDF page 26','left row 3'),'paternal_grandmother_reference'),role145(helena1837,'deceased'));
assert.equal(d1836(4519,'right row 9').date_normalized,'1837');assert.equal(d1836(4519,'right row 9').date_precision,'year');
const dominica1836=d1836(4508,'right row 3');assert.equal(role145(dominica1836,'deceased'),role145(birthAtlas('Voloshcha school museum 2-24','PDF page 10','left row 6'),'child'));assert(!role145(dominica1836,'father'));
assert.equal(role145(d1836(4519,'right row 11'),'mother')!==undefined,true);
assert.equal(d1836(4520,'left row 2').locality_normalized,'Zady');assert.equal(d1836(4520,'left row 1').locality_normalized,'Mainych');
console.log('Complete 1836–37 death registers: Helena Sarachmanowa ancestry, mother-only infant, precise localities and impossible February date preserved at year precision.');
const d1839s=deaths954.filter(e=>e.date_normalized?.startsWith('1839')),d1840s=deaths954.filter(e=>e.date_normalized?.startsWith('1840'));assert.equal(d1839s.length,23);assert.equal(d1840s.length,31);
assert.equal(deaths954.filter(e=>e.date_normalized?.startsWith('1838')).length,0);
for(const [page,n] of [[4534,23],[4548,5],[4549,18],[4550,8]])assert.equal(deaths954.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+page).length,n);
const d1839=(img,row)=>deaths954.find(e=>e.row_locator===row&&d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+img);
const jeremias1839=d1839(4534,'right row 22'),regina1813J=birthAtlas('Voloshcha school museum 2-22','PDF page 21','right row 7');assert.equal(role145(jeremias1839,'deceased'),role145(regina1813J,'father'));assert.equal(jeremias1839.date_normalized,'1839-11-10');assert.equal(jeremias1839.house_number_original,'87');
assert.equal(role145(d1836(4508,'right row 4'),'spouse'),role145(d1839(4549,'right row 1'),'deceased'));
assert.equal(role145(d1839(4548,'right row 2'),'deceased'),role145(birthAtlas('Voloshcha school museum 2-23','PDF page 46','left row 2'),'mother'));
const mariaH1839=birthAtlas('Voloshcha school museum 2-24','PDF page 21','left row 2');assert.notEqual(role145(mariaH1839,'child'),role145(d1839(4534,'right row 15'),'deceased'));assert.equal(role145(mariaH1839,'father'),role145(d1839(4534,'right row 15'),'father'));
assert.equal(d1839(4534,'right row 5').date_precision,'month');assert(cause1831(d1839(4550,'left row 5')).includes('arbor'));
console.log('1839–1840 death copies complete; explicit coverage gap 1838, Jeremias and spouse identities corroborated, conflicting deaths never merged.');
const d1841s=deaths954.filter(e=>e.date_normalized?.startsWith('1841')),d1842s=deaths954.filter(e=>e.date_normalized?.startsWith('1842'));assert.equal(d1841s.length,55);assert.equal(d1842s.length,35);for(const [page,n] of [[4578,8],[4579,16],[4580,16],[4581,15],[4582,8],[4583,16],[4584,11]])assert.equal(deaths954.filter(e=>d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+page).length,n);
const d1841=(img,row)=>deaths954.find(e=>e.row_locator===row&&d.records.find(r=>r.id===e.source_record_id).page_locator==='Image '+img);
const joachimus1842=d1841(4583,'left row 7');assert.equal(role145(joachimus1842,'deceased'),role145(helena1837,'spouse'));assert.equal(joachimus1842.date_normalized,'1842-05-16');assert.equal(joachimus1842.house_number_original,'57');assert.equal(role145(pantelemon1813Helena,'father'),role145(joachimus1842,'deceased'));
const adam1842=[d1841(4584,'left row 1'),d1841(4584,'left row 7'),d1841(4584,'right row 2')];assert.equal(new Set(adam1842.map(e=>role145(e,'father'))).size,1);assert.equal(new Set(adam1842.map(e=>role145(e,'deceased'))).size,3);assert(adam1842.every(e=>cause1831(e)==='Kur'));
const spodar1842=[d1841(4583,'right row 6'),d1841(4583,'right row 7'),d1841(4584,'left row 5')];assert.equal(new Set(spodar1842.map(e=>role145(e,'father'))).size,1);assert.equal(new Set(spodar1842.map(e=>role145(e,'deceased'))).size,3);
const lew1841=[d1841(4581,'left row 7'),d1841(4581,'left row 8'),d1841(4581,'right row 3')];assert.equal(new Set(lew1841.map(e=>role145(e,'father'))).size,1);assert(lew1841.every(e=>cause1831(e)==='Desinteria'));
assert.equal(role145(d1841(4580,'left row 1'),'deceased'),role145(d1841(4580,'left row 4'),'father'));
assert.notEqual(role145(d1836(4520,'left row 6'),'deceased'),role145(d1841(4583,'right row 3'),'deceased'));
assert(!role145(d1841(4583,'right row 5'),'father'));assert.equal(role145(d1841(4583,'left row 8'),'mother'),role145(birthAtlas('Voloshcha school museum 2-24','PDF page 40','right row 3'),'mother'));
console.log('Complete surviving 1841–1842 death copies: Joachimus Pinczak, sibling epidemic histories, dysentery and Kur retained, separate same-named children.');
const marriages954Early=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/954 — Voloshcha marriages 1831–1835');
const primary954Early=marriages954Early.filter(r=>r.record_type==='marriage'), comparison954Early=marriages954Early.filter(r=>r.record_type==='marriage_parallel');
assert.equal(primary954Early.length,57);assert.equal(comparison954Early.length,5);
for(const [img,n] of [[4479,5],[4480,10],[4481,9],[4482,9],[4483,10],[4484,10],[4485,5],[4486,4]])assert.equal(marriages954Early.filter(r=>r.page_locator==='Image '+img).length,n);
const earlyWedding=(img,row)=>d.events.find(e=>e.event_type==='marriage'&&e.row_locator===row&&primary954Early.some(r=>r.id===e.source_record_id&&r.page_locator==='Image '+img));
for(const [year,n] of [[1831,9],[1832,14],[1833,18],[1834,12],[1835,4]])assert.equal(d.events.filter(e=>e.event_type==='marriage'&&e.date_normalized?.startsWith(String(year))&&primary954Early.some(r=>r.id===e.source_record_id)).length,n);
assert(comparison954Early.every(r=>d.record_equivalence.some(x=>x.comparison_record_id===r.id)&&!d.events.some(e=>e.source_record_id===r.id)));
const pinWedding=earlyWedding(4483,'left row 4'),hafiaWedding=earlyWedding(4480,'left row 4');assert.equal(pinWedding.date_normalized,'1833-11-25');assert.equal(pinWedding.house_number_original,'39');
assert.equal(role145(pinWedding,'groom'),role145(pantelemon1813Helena,'child'));assert.equal(role145(pinWedding,'groom_father'),role145(joachimus1842,'deceased'));assert.equal(role145(pinWedding,'groom_mother'),role145(helena1837,'deceased'));
assert.equal(role145(pinWedding,'bride'),role145(birthAtlas('Voloshcha school museum 2-22','PDF page 30','left row 2'),'child'));
assert.equal(role145(pinWedding,'bride_father'),role145(hafiaWedding,'bride_father'));assert.equal(role145(pinWedding,'bride_mother'),role145(hafiaWedding,'bride_mother'));assert.notEqual(role145(pinWedding,'bride'),role145(hafiaWedding,'bride'));
assert(ix.roleRows.get(pinWedding.id).some(o=>o.role==='witness'&&o.person_id===role145(hafiaWedding,'groom')));
assert.equal(role145(pinWedding,'groom'),role145(birthAtlas('Voloshcha school museum 2-24','PDF page 26','left row 3'),'father'));
const terszakWedding=earlyWedding(4479,'right row 2'),romanCholera=d1831(4491,'right row 3');
assert.equal(role145(terszakWedding,'bride_father'),role145(romanCholera,'deceased'));assert.notEqual(role145(terszakWedding,'bride_mother'),role145(romanCholera,'spouse'));
console.log('Complete surviving 1831–1835 certified marriage series: 57 original events and five comparative citations; direct ancestral wedding, sibling marriages and witness, separate maternal identities.');
const comparison954Late=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/954 — Voloshcha marriages 1836–1842');
assert.equal(comparison954Late.length,73);assert(comparison954Late.every(r=>r.record_type==='marriage_parallel'));
const original954Late=r=>d.events.find(e=>e.event_type==='marriage'&&e.source_record_id===d.record_equivalence.find(x=>x.comparison_record_id===r.id)?.original_record_id);
assert(comparison954Late.every(r=>original954Late(r)&&!d.events.some(e=>e.source_record_id===r.id)));
assert.equal(new Set(comparison954Late.map(r=>original954Late(r).id)).size,73);
for(const [year,n] of [[1836,7],[1837,12],[1838,0],[1839,11],[1840,8],[1841,18],[1842,17]])assert.equal(comparison954Late.filter(r=>original954Late(r).date_normalized.startsWith(String(year))).length,n);
for(const [img,n] of [[4505,2],[4506,5],[4515,4],[4516,7],[4517,1],[4531,2],[4532,9],[4545,3],[4546,5],[4570,3],[4571,6],[4572,6],[4573,6],[4574,6],[4575,6],[4576,2]])assert.equal(comparison954Late.filter(r=>r.page_locator==='Image '+img).length,n);
const lateMarriageCopy=(im,row)=>comparison954Late.find(r=>r.page_locator==='Image '+im&&r.row_locator===row);
const simeonCopy1841=lateMarriageCopy(4573,'left row 3');assert(simeonCopy1841.exact_transcription.includes('filius Joannis Necypor'));assert.equal(original954Late(simeonCopy1841).date_normalized,'1841-11-28');
const sakalecCopy1841=lateMarriageCopy(4570,'right row 3');assert(sakalecCopy1841.exact_transcription.includes('nefita ex Judaizmo'));assert.equal(original954Late(sakalecCopy1841).date_normalized,'1841-02-07');
const houseConflict1840=lateMarriageCopy(4546,'left row 4');assert(houseConflict1840.exact_transcription.includes('166; 18'));assert.equal(original954Late(houseConflict1840).house_number_original,'16; 18');
const conflictingParent1839=lateMarriageCopy(4532,'right row 5');assert(conflictingParent1839.exact_transcription.includes('Cosmi Fedecka'));assert(ix.records.get(original954Late(conflictingParent1839).source_record_id).exact_transcription.includes('Nicodemi Fedeczka'));
assert(comparison954Late.every(r=>ix.records.get(original954Late(r).source_record_id).comparison_record_ids.includes(r.id)));
console.log('Complete 73 certified 1836–1842 marriage comparison entries: unique original links, literal parent/house conflicts, no duplicate events.');
const births956=d.events.filter(e=>e.event_type==='birth'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha births 1888–1899'&&e.date_normalized.startsWith('1888-'));
assert.equal(births956.length,61);
const b956=(img,row)=>births956.find(e=>ix.records.get(e.source_record_id).page_locator==='Image '+img&&e.row_locator===row);
for(const [img,n] of [[4701,7],[4702,15],[4703,15],[4704,18],[4705,6]])assert.equal(births956.filter(e=>ix.records.get(e.source_record_id).page_locator==='Image '+img).length,n);
assert.deepEqual(births956.map(e=>Number(d.fields.find(f=>f.record_id===e.source_record_id&&f.field_key==='serial_number')?.value_as_written)).sort((a,b)=>a-b),Array.from({length:61},(_,i)=>i+1));
assert(births956.every(e=>e.locality_normalized==='Voloshcha'&&e.house_number_original&&e.date_normalized.startsWith('1888-')));
const baptism956=e=>d.events.find(x=>x.source_record_id===e.source_record_id&&x.event_type==='baptism');
assert.equal(baptism956(b956(4703,'left row 1')).date_normalized,'1888-04-05');
assert(!baptism956(b956(4705,'left row 1')).date_normalized);
for(const row of ['left row 1','left row 3','left row 7']){const b=b956(4704,row);assert(!role145(b,'father'));assert(role145(b,'mother'));}
assert.equal(role145(b956(4703,'left row 1'),'paternal_grandfather_reference'),'93049d40-714d-5cdf-b9c5-d2d614455b6c');
assert.equal(role145(b956(4703,'left row 1'),'paternal_grandmother_reference'),'122a63b2-1364-51cb-8949-4caaed1b9f87');
assert.equal(role145(b956(4703,'left row 3'),'father'),'267d0928-ce5f-5c2b-a771-2bf06c5c54df');
assert.equal(role145(b956(4703,'left row 3'),'paternal_grandfather_reference'),'3338048b-3e15-52de-ab04-b738401c677e');
assert.equal(role145(b956(4703,'left row 3'),'paternal_grandmother_reference'),'14e26953-de15-546c-aabb-137eb80343d3');
console.log('All 61 Voloshcha births of 1888, distinct serials and house numbers; precise baptism dates, father-blank records, and Pinczak–Czayka and Lew pedigrees verified.');
const marriages956=d.events.filter(e=>e.event_type==='marriage'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha marriages 1888–1899'&&e.date_normalized.startsWith('1888-'));
assert.equal(marriages956.length,17);
const marriageSerial956=new Map(d.fields.filter(f=>f.field_key==='serial_number').map(f=>[f.record_id,Number(f.value_as_written)]));
const m956=n=>marriages956.find(e=>marriageSerial956.get(e.source_record_id)===n);
assert(marriages956.every(e=>e.date_normalized.startsWith('1888-')&&e.locality_normalized==='Voloshcha'));
assert.deepEqual(marriages956.map(e=>marriageSerial956.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:17},(_,i)=>i+1));
const nov1888=m956(14);assert.equal(nov1888.date_normalized,'1888-11-17');assert.equal(nov1888.house_number_original,'59; 232');
assert.equal(role145(nov1888,'groom_father'),'0cf5db01-c372-533d-8346-73bd7c10404c');assert.equal(role145(nov1888,'groom_mother'),'9c91f6c1-45b3-5edc-990f-734c168bea78');
assert.equal(role145(nov1888,'bride_father'),'ce00b340-6224-5564-949d-971dcd94aa0f');assert.equal(role145(nov1888,'bride_mother'),'807039d0-ef1f-550c-8b55-c17b48bd36c2');
assert.equal(role145(m956(4),'bride'),role145(m956(17),'bride'));assert.equal(role145(m956(4),'groom'),role145(m956(17),'bride_prior_spouse'));
assert.notEqual(role145(m956(4),'groom'),role145(m956(17),'groom'));
assert.equal(role145(m956(1),'bride_father'),role145(m956(2),'groom_father'));assert.notEqual(role145(m956(1),'bride'),role145(m956(2),'groom'));
assert.equal(role145(m956(3),'bride_father'),role145(m956(5),'bride_father'));assert.notEqual(role145(m956(3),'bride'),role145(m956(5),'bride'));
assert.equal(role145(m956(2),'groom'),role145(b956(4705,'left row 4'),'father'));assert.equal(role145(m956(2),'bride'),role145(b956(4705,'left row 4'),'mother'));
const local1888=d.house_observations.filter(h=>h.event_id===m956(16).id).map(h=>[h.role,h.number_literal,ix.houses.get(h.designation_id).locality_scope]);
assert(local1888.some(h=>h[0]==='groom'&&h[1]==='27'&&h[2]==='Myn [?], locality unresolved'));assert(local1888.some(h=>h[0]==='bride'&&h[1]==='140'&&h[2]==='Voloshcha'));
console.log('Complete 17 marriages in Voloshcha in 1888, ancestral Baran–Necypor wedding, separate bride/groom houses, documented widow remarriage, sibling weddings and newborn Barbara corroborated.');
const deaths956=d.events.filter(e=>e.event_type==='death'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha deaths 1888–1899'&&e.date_normalized.startsWith('1888-'));
assert.equal(deaths956.length,27);
const serial956ByRecord=new Map(d.fields.filter(f=>f.field_key==='serial_number').map(f=>[f.record_id,Number(f.value_as_written)]));
const d956=n=>deaths956.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(deaths956.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:27},(_,i)=>i+1));
assert(deaths956.every(e=>e.date_normalized.startsWith('1888-')&&e.locality_normalized==='Voloshcha'&&e.house_number_original));
assert.equal(d.fields.find(f=>f.record_id===d956(27).source_record_id&&f.field_key==='burial_literal').value_normalized,'1889-01-02');
for(const [n,img,row,role] of [[2,4701,'right row 5','father'],[6,4702,'left row 4','father'],[13,4704,'left row 4','father'],[15,4704,'left row 6','father'],[17,4703,'right row 2','father'],[19,4704,'left row 3','mother'],[20,4704,'right row 7','father']]){
 assert.equal(role145(d956(n),'deceased'),role145(b956(img,row),'child'));
 assert.equal(role145(d956(n),role),role145(b956(img,row),role));
}
assert(!role145(d956(19),'father'));assert.notEqual(role145(d956(6),'deceased'),role145(d956(11),'deceased'));assert.equal(role145(d956(6),'father'),role145(d956(11),'father'));
assert.equal(d956(5).date_normalized,'1888-03-20');assert.equal(role145(d956(5),'deceased'),role145(m956(4),'groom'));assert.equal(role145(d956(5),'deceased'),role145(m956(17),'bride_prior_spouse'));assert.equal(d.fields.find(f=>f.record_id===d956(5).source_record_id&&f.field_key==='cause').value_as_written,'Ordinario pneumonia');
assert.notEqual(role145(d956(4),'deceased'),role145(m956(14),'bride_father')); // competing Theodorus, no named spouse in death
console.log('Complete 1888 death register: 27 entries, seven birth–death matches, mother-only child, explicit age and burial dates, distinct siblings, March marriage and death corroborated by November widow remarriage.');
const births1889=d.events.filter(e=>e.event_type==='birth'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha births 1888–1899'&&e.date_normalized.startsWith('1889-'));
assert.equal(births1889.length,49);
const b1889=n=>births1889.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(births1889.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),[...Array.from({length:48},(_,i)=>i+1),4].sort((a,b)=>a-b));
assert(births1889.every(e=>e.locality_normalized==='Voloshcha'&&e.house_number_original));
const twins1889=births1889.filter(e=>serial956ByRecord.get(e.source_record_id)===4);
assert.equal(twins1889.length,2);
assert.notEqual(role145(twins1889[0],'child'),role145(twins1889[1],'child'));
for(const role of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference','midwife']){
 assert(role145(twins1889[0],role));assert.equal(role145(twins1889[0],role),role145(twins1889[1],role));
}
const twinBaptisms1889=twins1889.map(e=>d.events.find(x=>x.source_record_id===e.source_record_id&&x.event_type==='baptism'));
for(const role of ['godfather','godmother']){assert(role145(twinBaptisms1889[0],role));assert.equal(role145(twinBaptisms1889[0],role),role145(twinBaptisms1889[1],role));}
for(const [n,mar] of [[2,5],[5,1],[32,10],[33,11],[40,6],[45,2],[48,15]]){
 assert.equal(role145(b1889(n),'father'),role145(m956(mar),'groom'));
 assert.equal(role145(b1889(n),'mother'),role145(m956(mar),'bride'));
}
assert.notEqual(role145(b1889(23),'paternal_grandfather_reference'),role145(b1889(23),'maternal_grandfather_reference'));
assert(!role145(b1889(27),'father'));
const previousWidow1889=ix.roleRows.get(b1889(27).id).find(o=>o.role==='mother_former_spouse_reference');
assert.equal(previousWidow1889.name_as_written,'Ludovicum Lew');
assert(!role145(b1889(18),'father'));
assert.equal(role145(b1889(28),'paternal_grandfather_reference'),role145(m956(4),'groom_father'));
assert.equal(role145(b1889(28),'paternal_grandmother_reference'),role145(m956(4),'groom_mother'));
assert.notEqual(role145(b1889(28),'father'),role145(m956(4),'groom'));
console.log('Complete 1889 births: 49 children, twin shared adults but separate identities, mother-only birth and explicit prior spouse, seven marriage crosslinks, competing same-name grandfathers, Pawluch siblings.');
const marriages1889=d.events.filter(e=>e.event_type==='marriage'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha marriages 1888–1899'&&e.date_normalized.startsWith('1889-'));
assert.equal(marriages1889.length,15);
const m1889=n=>marriages1889.find(e=>marriageSerial956.get(e.source_record_id)===n);
assert.deepEqual(marriages1889.map(e=>marriageSerial956.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:15},(_,i)=>i+1));
assert(marriages1889.every(e=>e.locality_normalized==='Voloshcha'));
for(const g of ['father','mother']) assert.equal(role145(m1889(4),'bride_'+g),role145(m1889(5),'groom_'+g));
assert.notEqual(role145(m1889(4),'bride'),role145(m1889(5),'groom'));
assert.equal(role145(m1889(5),'groom'),role145(b1889(46),'father'));
assert.equal(role145(m1889(5),'bride'),role145(b1889(46),'mother'));
assert.equal(role145(m1889(5),'bride_father'),role145(b1889(46),'maternal_grandfather_reference'));
assert.notEqual(role145(m1889(5),'bride_mother'),role145(b1889(46),'maternal_grandmother_reference'));
assert.notEqual(role145(m1889(4),'groom_father'),role145(m956(14),'bride_father'));
for(const [n,scope] of [[7,'Bor [?], locality unresolved'],[15,'Mainych [?]']])assert.equal(d.fields.find(f=>f.record_id===m1889(n).source_record_id&&f.field_key==='groom_house_scope').value_as_written,scope);
console.log('Complete 1889 marriage register: 15 entries, married siblings and December newborn linked, conflicting maternal surname preserved, distinct Theodorus Necypor households, external groom house scopes.');
const deaths1889=d.events.filter(e=>e.event_type==='death'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha deaths 1888–1899'&&e.date_normalized.startsWith('1889-'));
assert.equal(deaths1889.length,33);
const d1889=n=>deaths1889.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(deaths1889.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:33},(_,i)=>i+1));
assert(deaths1889.every(e=>e.locality_normalized==='Voloshcha'&&e.house_number_original));
for(const [n,b] of [[17,16],[23,15],[24,35],[25,10],[31,44],[32,46]]){
 assert.equal(role145(d1889(n),'deceased'),role145(b1889(b),'child'));assert.equal(role145(d1889(n),'father'),role145(b1889(b),'father'));
}
assert.equal(role145(d1889(4),'deceased'),role145(b956(4705,'left row 4'),'child'));
const twinMelania1889=twins1889.find(e=>e.row_locator.endsWith('Melania'));
const twinBasilius1889=twins1889.find(e=>e.row_locator.endsWith('Basilius'));
assert.equal(role145(d1889(19),'deceased'),role145(twinMelania1889,'child'));
assert.notEqual(role145(d1889(19),'deceased'),role145(twinBasilius1889,'child'));
assert.notEqual(role145(d1889(23),'deceased'),role145(d1889(25),'deceased'));
assert.equal(role145(d1889(23),'father'),role145(d1889(26),'father'));
assert.notEqual(role145(d1889(24),'father'),role145(d1889(32),'father'));
assert.equal(role145(d1889(6),'father'),role145(d1889(8),'father'));
assert.notEqual(role145(d1889(6),'deceased'),role145(d1889(8),'deceased'));
assert(!role145(d1889(30),'father'));assert(role145(d1889(30),'mother'));
assert.equal(role145(d1889(11),'deceased'),'d1d031d2-9919-55d8-9bb4-624656b7f524');
assert.equal(role145(d1889(11),'spouse'),'3abb051b-89ae-50a4-97cb-f6d4114b9b33');
assert.equal(role145(d1889(29),'deceased'),'2ced7221-d290-5de9-8130-ed80be9e1099');
assert.equal(role145(d1889(29),'spouse'),'fe9b2c9b-7784-573b-8294-2d0f148c3126');
console.log('Complete 1889 deaths: 33 exact serials, eight independently matched births, twins preserved, same-name unrelated children and fathers distinct, two spouse histories corroborated by original marriages.');
const births1891=d.events.filter(e=>e.event_type==='birth'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha births 1888–1899'&&e.date_normalized.startsWith('1891-'));
assert.equal(births1891.length,68);
const b1891=n=>births1891.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(births1891.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:68},(_,i)=>i+1));
assert(births1891.every(e=>e.locality_normalized==='Voloshcha'&&e.house_number_original));
for(const [n,m] of [[2,8],[7,3],[8,2],[9,17],[20,47],[24,6],[43,33],[66,42]]){
 const prior=b1889(m); if(prior?.house_number_original===b1891(n).house_number_original){assert.equal(role145(prior,'father'),role145(b1891(n),'father'));assert.notEqual(role145(prior,'child'),role145(b1891(n),'child'));}
}
assert.equal(role145(b1891(39),'father'),role145(b956(4703,'left row 1'),'father'));
assert.equal(role145(b1891(59),'father'),role145(b1889(1),'father'));
assert.notEqual(role145(b1891(59),'mother'),role145(b1889(1),'mother'));
assert.equal(role145(b1891(6),'paternal_grandfather_reference'),role145(b1891(11),'paternal_grandfather_reference'));
assert.notEqual(role145(b1891(6),'father'),role145(b1891(11),'father'));
assert(!role145(b1891(5),'father'));assert(!role145(b1891(57),'father'));
console.log('Complete 1891 births: 68 unique serials, linked sibling families, two distinct Anna mothers at house 31, and parent-only entries preserved.');
const marriages1891=d.events.filter(e=>e.event_type==='marriage'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha marriages 1888–1899'&&e.date_normalized.startsWith('1891-'));
assert.equal(marriages1891.length,21);
const m1891=n=>marriages1891.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(marriages1891.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:21},(_,i)=>i+1));
assert.equal(role145(m1891(6),'bride'),role145(m956(6),'bride'));
assert.equal(role145(m1891(6),'bride_prior_spouse'),role145(m956(6),'groom'));
assert.equal(role145(m1891(7),'groom'),role145(m1891(17),'groom'));
assert.notEqual(role145(m1891(7),'bride'),role145(m1891(17),'bride'));
assert.equal(role145(m1891(15),'groom'),role145(m1889(1),'groom'));
assert.equal(role145(m1891(15),'bride'),role145(b1891(5),'mother'));
assert.equal(role145(m1891(16),'bride_prior_spouse'),role145(b956(4702,'left row 1'),'father'));
assert.notEqual(role145(m1891(16),'groom'),role145(m1891(16),'bride_prior_spouse'));
assert.equal(role145(m1891(13),'groom'),role145(b1891(61),'father'));
assert.equal(role145(m1891(10),'bride'),role145(b1891(56),'mother'));
assert.notEqual(role145(m1891(19),'groom'),role145(m1891(20),'groom'));
for(const [n,scope] of [[8,'Drohobych (Drohob.)'],[12,'Mainych']])assert.equal(d.fields.find(f=>f.record_id===m1891(n).source_record_id&&f.field_key==='groom_house_scope').value_as_written,scope);
console.log('1891 marriage register: complete 21 serials, widow and widower histories, same-day namesakes distinct, earlier birth family crosslinks and separate groom house locality.');
const deaths1891=d.events.filter(e=>e.event_type==='death'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha deaths 1888–1899'&&e.date_normalized.startsWith('1891-'));
assert.equal(deaths1891.length,43);
const d1891=n=>deaths1891.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(deaths1891.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:43},(_,i)=>i+1));
for(const [n,b,role] of [[3,5,'mother'],[9,9,'father'],[10,29,'father'],[11,28,'father'],[14,34,'father'],[24,51,'father'],[30,31,'father'],[39,42,'mother']]){assert.equal(role145(d1891(n),'deceased'),role145(b1891(b),'child'));assert.equal(role145(d1891(n),role),role145(b1891(b),role));}
assert.equal(role145(d1891(17),'deceased'),role145(m1889(1),'bride'));
assert.equal(role145(d1891(20),'deceased'),role145(m1891(7),'bride'));
assert.notEqual(role145(d1891(20),'deceased'),role145(m1891(17),'bride'));
assert.equal(role145(d1891(1),'spouse'),role145(m956(7),'groom'));
assert(!role145(d1891(3),'father'));assert(!role145(d1891(39),'father'));
console.log('Complete 1891 deaths: 43 entries, thirteen child lives matched, two widow/widower histories corroborated and original cause/age evidence retained.');
const births1896=d.events.filter(e=>e.event_type==='birth'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha births 1888–1899'&&e.date_normalized.startsWith('1896-'));
assert.equal(births1896.length,70);
const b1896=n=>births1896.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(births1896.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),[...Array.from({length:68},(_,i)=>i+1),9,54].sort((a,b)=>a-b));
for(const s of [9,54]){const pair=births1896.filter(e=>serial956ByRecord.get(e.source_record_id)===s);assert.equal(pair.length,2);assert.notEqual(role145(pair[0],'child'),role145(pair[1],'child'));assert.equal(role145(pair[0],'mother'),role145(pair[1],'mother'));assert.equal(role145(pair[0],'father'),role145(pair[1],'father'));if(s===54)assert(!role145(pair[0],'father'));}
assert.equal(role145(b1896(13),'father'),role145(m1891(17),'groom'));
assert.equal(role145(b1896(12),'father'),role145(m1891(15),'groom'));
assert.equal(role145(b1896(12),'mother'),role145(m1891(15),'bride'));
assert.equal(role145(b1896(51),'mother'),role145(m1891(1),'bride'));
assert.equal(role145(b1896(1),'father'),role145(b1891(31),'father'));
assert.equal(role145(b1896(10),'father'),role145(b1896(49),'father'));
assert.notEqual(role145(b1896(10),'child'),role145(b1896(49),'child'));
assert.notEqual(role145(b1896(58),'father'),role145(b1896(60),'father'));
assert(!role145(b1896(48),'father')); assert(!role145(b1896(67),'father'));
console.log('Complete 1896 births: 70 children, two explicitly distinct twin pairs, exact 1891 marriage pedigrees and older household identities reconciled; conflicting or unrecorded grandparents preserved.');
const deaths1896=d.events.filter(e=>e.event_type==='death'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha deaths 1888–1899'&&e.date_normalized.startsWith('1896-'));
assert.equal(deaths1896.length,36);
const d1896=n=>deaths1896.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(deaths1896.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:36},(_,i)=>i+1));
const gb1896=births1896.find(e=>e.date_normalized==='1896-02-05'&&e.house_number_original==='216');
assert.equal(role145(d1896(4),'deceased'),role145(gb1896,'child'));
assert.equal(role145(d1896(5),'deceased'),role145(gb1896,'mother'));
assert.notEqual(role145(d1896(4),'deceased'),role145(d1896(5),'deceased'));
const marriages1896=d.events.filter(e=>e.event_type==='marriage'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha marriages 1888–1899'&&e.date_normalized.startsWith('1896-'));
assert.equal(marriages1896.length,7);
const m1896=n=>marriages1896.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(marriages1896.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:7},(_,i)=>i+1));
assert.equal(role145(m1896(1),'groom'),role145(births1896.find(e=>e.house_number_original==='144'),'father'));
assert.equal(role145(m1896(7),'bride'),role145(b1896(48),'mother'));
assert(!role145(b1896(48),'father'));
assert.notEqual(role145(m1896(3),'groom'),role145(m1896(3),'bride'));
console.log('Complete 1896 deaths and marriages, same-day infant and mother deaths, documented marriage after mother-only birth, and separate spouse identities.');
const births1899=d.events.filter(e=>e.event_type==='birth'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha births 1888–1899'&&e.date_normalized.startsWith('1899-'));
assert.equal(births1899.length,61);
const b1899=n=>births1899.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(births1899.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:61},(_,i)=>i+1));
assert(!d.events.some(e=>e.source_record_id===b1899(41).source_record_id&&e.event_type==='baptism'));
assert(!role145(b1899(50),'father'));
assert.equal(role145(b1899(9),'father'),role145(m1896(5),'groom'));
assert.equal(role145(b1899(32),'mother'),role145(m1896(2),'bride'));
assert.equal(role145(b1899(26),'mother'),role145(b1891(59),'mother'));
assert.notEqual(role145(b1899(26),'mother'),role145(b1889(1),'mother'));
assert.equal(b1899(46).house_number_original,'343');
console.log('Complete 1899 birth register, mother-only and unnamed stillborn, exact wedding crosslinks, competing maternal pedigrees, and Baran house evidence.');
const deaths1899=d.events.filter(e=>e.event_type==='death'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha deaths 1888–1899'&&e.date_normalized.startsWith('1899-'));
assert.equal(deaths1899.length,35);
const d1899=n=>deaths1899.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(deaths1899.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:35},(_,i)=>i+1));
for(const [dn,bn,role] of [[11,5,'father'],[16,10,'father'],[23,18,'mother'],[24,22,'father'],[25,24,'father'],[27,15,'father'],[28,40,'father']]){assert.equal(role145(d1899(dn),'deceased'),role145(b1899(bn),'child'));assert.equal(role145(d1899(dn),role),role145(b1899(bn),role));}
assert.equal(role145(d1899(19),'deceased'),role145(b1899(4),'father'));
assert(!role145(d1899(23),'father'));
console.log('Complete 1899 deaths, nine linked infant lives and Michael Pinczak death corroborated.');
const marriages1899=d.events.filter(e=>e.event_type==='marriage'&&e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha marriages 1888–1899'&&e.date_normalized.startsWith('1899-'));
assert.equal(marriages1899.length,26);
const m1899=n=>marriages1899.find(e=>serial956ByRecord.get(e.source_record_id)===n);
assert.deepEqual(marriages1899.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:26},(_,i)=>i+1));
assert.equal(role145(m1899(25),'bride'),role145(b1899(4),'mother'));
assert.equal(role145(m1899(25),'bride_prior_spouse'),role145(d1899(19),'deceased'));
assert.equal(role145(m1899(25),'bride'),role145(m1891(15),'bride'));
assert.equal(role145(m1899(15),'bride_prior_spouse'),role145(d1899(4),'deceased'));
assert.equal(role145(m1899(23),'groom'),role145(b1899(61),'father'));
assert.equal(role145(m1899(23),'bride'),role145(b1899(61),'mother'));
assert.notEqual(role145(m1899(14),'groom'),role145(m1899(17),'groom'));
assert.equal(role145(m1899(7),'bride'),role145(b1899(16),'mother')); // original correction independently resolves mother identity
console.log('Complete 1899 marriages, two independently corroborated widow histories, exact December family and conflicting maternal claims preserved.');
const original7709=d.events.filter(e=>e.archive_ref==='TsDIAL 201/4a/7709 — Voloshcha original births');
const originalBirth7709=original7709.filter(e=>e.event_type==='birth');
const first7709Records=new Set(originalBirth7709.filter(e=>e.date_normalized.startsWith("1892-")||(e.date_normalized.startsWith("1893-")&&serial956ByRecord.get(e.source_record_id)<=8)).map(e=>e.source_record_id));
assert.equal(first7709Records.size,53);
assert.equal(original7709.filter(e=>first7709Records.has(e.source_record_id)).length,105);
assert(original7709.every(e=>e.locality_normalized==='Voloshcha'));
const ob7709=(year,serial)=>originalBirth7709.filter(e=>e.date_normalized.startsWith(year+'-')&&serial956ByRecord.get(e.source_record_id)===serial);
assert.deepEqual([...new Set(originalBirth7709.filter(e=>e.date_normalized.startsWith('1892-')).map(e=>serial956ByRecord.get(e.source_record_id)))].sort((a,b)=>a-b),Array.from({length:42},(_,i)=>i+10));
for(const n of [15,17,47]){const [a,b]=ob7709('1892',n);assert(a&&b);assert.notEqual(role145(a,'child'),role145(b,'child'));for(const r of ['father','mother'])assert.equal(role145(a,r),role145(b,r));}
for(const r of ['father','mother'])assert.equal(role145(ob7709('1892',11)[0],r),role145(b1889(41),r));
const still7709=ob7709('1892',44)[0];assert.equal(original7709.filter(e=>e.source_record_id===still7709.source_record_id).length,1);assert(!role145(still7709,'father'));
console.log('Original 1892–93 image3–7: 53 births, three distinct twin pairs, shared family and unnamed stillbirth preserved.');
const births1893original=originalBirth7709.filter(e=>e.date_normalized.startsWith('1893-'));
assert.equal(births1893original.length,63);
assert.deepEqual(births1893original.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:63},(_,i)=>i+1));
const baran1893=ob7709('1893',19)[0], ted1893=ob7709('1893',58)[0];
assert.equal(baran1893.house_number_original,'59');assert.equal(ted1893.house_number_original,'232');
assert.notEqual(role145(baran1893,'child'),role145(ted1893,'child'));
const parent1893=(e,role)=>d.observations.find(o=>o.source_record_id===e.source_record_id&&o.role===role)?.person_id;
// Reference roles are source observations: preserve both recorded grandparents and separately named children.
assert.equal(parent1893(baran1893,'maternal_grandfather_reference'),parent1893(ted1893,'paternal_grandfather_reference'));
assert.equal(parent1893(baran1893,'maternal_grandmother_reference'),parent1893(ted1893,'paternal_grandmother_reference'));
assert.equal(role145(baran1893,'father'),'c217ff15-d380-50f6-8a68-448f5c35bee3');
assert.equal(role145(baran1893,'mother'),'74425c09-4b22-5af9-bf11-77e3e12a6f62');
assert.equal(parent1893(ted1893,'maternal_grandfather_reference'),parent1893(ob7709('1893',47)[0],'paternal_grandfather_reference'));
assert.equal(parent1893(ted1893,'maternal_grandmother_reference'),parent1893(ob7709('1893',47)[0],'paternal_grandmother_reference'));
assert.equal(role145(ob7709('1893',16)[0],'child'),'55d46f6e-b3f0-52be-96e9-4c4095b35307');
console.log('Complete original 1893 births: exact Baran marriage, Ted’s shared grandparents, Stupnicki siblings and independent Udiak death.');
const births1894original=originalBirth7709.filter(e=>e.date_normalized.startsWith('1894-'));
assert.equal(births1894original.length,50);
assert.deepEqual([...new Set(births1894original.map(e=>serial956ByRecord.get(e.source_record_id)))].sort((a,b)=>a-b),Array.from({length:49},(_,i)=>i+1));
const [twin1894a,twin1894b]=ob7709('1894',47);assert(twin1894a&&twin1894b);assert.notEqual(role145(twin1894a,'child'),role145(twin1894b,'child'));for(const r of ['father','mother'])assert.equal(role145(twin1894a,r),role145(twin1894b,r));
const barnaba1894=ob7709('1894',30)[0];assert.equal(role145(barnaba1894,'mother'),role145(m1899(7),'bride'));assert(!role145(barnaba1894,'father'));assert.equal(role145(barnaba1894,'mother'),role145(b1899(16),'mother')); // corrected original supports this link
const joannes1894=ob7709('1894',18)[0];assert.equal(role145(joannes1894,'father'),'81d0ed9d-882b-5fd9-8a19-45a12981ff3b');
console.log('Complete original 1894 birth register: 50 children including distinct twins, mother-only Barnaba independently corroborated by 1899 marriage with competing maternal pedigree preserved.');
const john1895=ob7709('1895',45)[0];assert.equal(john1895.date_normalized,'1895-12-18');assert.equal(john1895.house_number_original,'343');assert.equal(john1895.citation,'https://archium.tsdial.archives.gov.ua/file-viewer/144982#file-1796111');
assert.notEqual(role145(john1895,'child'),role145(b1899(46),'child'));
for(const r of ['father','mother']) assert.equal(role145(john1895,r),role145(b1899(46),r));
for(const r of ['paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference']){assert(parent1893(john1895,r));assert.equal(parent1893(john1895,r),parent1893(b1899(46),r));}
assert.equal(parent1893(john1895,'paternal_grandfather_reference'),parent1893(baran1893,'paternal_grandfather_reference'));
assert.equal(parent1893(john1895,'paternal_grandmother_reference'),parent1893(baran1893,'paternal_grandmother_reference'));
const [a1895,b1895tw]=ob7709('1895',12);assert(a1895&&b1895tw);assert.notEqual(role145(a1895,'child'),role145(b1895tw,'child'));for(const r of ['father','mother'])assert.equal(role145(a1895,r),role145(b1895tw,r));
assert.equal(role145(ob7709('1895',11)[0],'child'),role145(d1896(11),'deceased'));
assert.equal(role145(ob7709('1895',19)[0],'child'),role145(d1896(12),'deceased'));
assert.equal(role145(ob7709('1895',16)[0],'child'),role145(d1896(20),'deceased'));
console.log('1895 John Baran exact birth, separately named sister and canonical ancestral grandparents, distinct twins, and three matched infant deaths including differing house claims.');
const cmp7709=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/7709 — Voloshcha original births'&&r.record_type==='birth_parallel'&&Number(r.page_locator.split(' ')[1])<31);
assert.equal(cmp7709.length,70);
const cmp7709ids=new Set(cmp7709.map(r=>r.id)), cmp7709eq=d.record_equivalence.filter(q=>cmp7709ids.has(q.comparison_record_id));
assert.equal(cmp7709eq.length,70);assert.equal(new Set(cmp7709eq.map(q=>q.original_record_id)).size,70);
assert(cmp7709eq.every(q=>q.relationship==='parallel_register_entry'&&births1896.some(e=>e.source_record_id===q.original_record_id)));
assert(!d.events.some(e=>cmp7709ids.has(e.source_record_id))); // independent source, no invented births
assert.equal(originalBirth7709.filter(e=>e.date_normalized.startsWith('1895-')).length,51);
assert.deepEqual(originalBirth7709.filter(e=>e.date_normalized.startsWith('1897-')).map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:69},(_,i)=>i+1));
const originalCmpHouses=d.house_observations.filter(o=>cmp7709ids.has(o.record_id));assert.equal(originalCmpHouses.length,2);
assert.deepEqual(originalCmpHouses.map(o=>o.number_literal).sort(),['121','185']);
const cmpObs=d.observations.filter(o=>cmp7709ids.has(o.source_record_id));
assert.equal(cmpObs.filter(o=>o.role==='midwife').length,9);
const corrected11=cmp7709.find(r=>r.page_locator==='Image 24'&&r.row_locator==='right row 1');assert(corrected11);
for(const r of ['maternal_grandfather_reference','maternal_grandmother_reference']){
 const obs=cmpObs.find(o=>o.source_record_id===corrected11.id&&o.role===r);assert(obs);
 assert.equal(obs.person_id,parent1893(ob7709('1893',31)[0],r));
 assert.equal(obs.event_id,b1896(11).id);
}
assert.equal(role145(ob7709('1895',46)[0],'child'),role145(d1896(8),'deceased'));
assert.equal(role145(ob7709('1897',5)[0],'child'),role145(d1899(15),'deceased'));
console.log('Original 1896 register: 70 independent comparisons with no duplicate events, two divergent house claims preserved, nine omitted midwives, corrected maternal pedigree and matched deaths.');
const source6360='TsDIAL 201/4a/6360 — Voloshcha original births';
const rows6360=d.records.filter(r=>r.archive_ref===source6360);
const earlier6360=rows6360.filter(r=>[8833,8839,8853,8865,8876].includes(Number(r.page_locator.split(' ')[1])));assert.equal(earlier6360.length,71);assert.equal(rows6360.length,1745);
assert.deepEqual([...new Set(earlier6360.map(r=>r.page_locator))].sort(),['Image 8833','Image 8839','Image 8853','Image 8865','Image 8876']);
assert.equal(earlier6360.filter(r=>r.source_script==='Latn').length,15);
assert.equal(earlier6360.filter(r=>r.source_script==='Cyrl').length,56);
const events6360=d.events.filter(e=>e.archive_ref===source6360);
const oldEvents6360=events6360.filter(e=>earlier6360.some(r=>r.id===e.source_record_id));assert.equal(oldEvents6360.length,142);
assert.equal(oldEvents6360.filter(e=>e.event_type==='birth').length,71);assert.equal(events6360.filter(e=>e.event_type==='birth').length,1481);
const b6360=(img,row)=>{const record=rows6360.find(r=>r.page_locator==='Image '+img&&r.row_locator===row);assert(record);const e=events6360.find(e=>e.source_record_id===record.id&&e.event_type==='birth');assert(e);return e;};
const j1867=b6360(8833,'left row 4'),cal1868=b6360(8839,'left row 4'),p1871=b6360(8853,'left row 5'),e1873=b6360(8865,'right row 4'),e1875=b6360(8876,'right row 5');
for(const [e,date,house] of [[j1867,'1867-02-04','101'],[cal1868,'1868-10-08','59'],[p1871,'1871-07-08','232'],[e1873,'1873-10-14','232'],[e1875,'1875-10-14','232']]){
 assert.equal(e.date_normalized,date);assert.equal(e.house_number_original,house);assert(role145(e,'child'));
}
assert.equal(role145(j1867,'child'),role145(ted1893,'father'));
assert.equal(role145(cal1868,'child'),role145(john1895,'father'));
assert.equal(role145(e1875,'child'),role145(john1895,'mother'));
assert.equal(role145(j1867,'mother'),role145(e1875,'mother'));
assert.equal(role145(j1867,'mother'),parent1893(john1895,'maternal_grandmother_reference'));
assert.equal(role145(j1867,'mother'),parent1893(ted1893,'paternal_grandmother_reference'));
assert.equal(role145(j1867,'father'),role145(p1871,'father'));
assert.equal(role145(e1873,'father'),role145(e1875,'father'));
assert.notEqual(role145(j1867,'father'),role145(e1875,'father'));
assert.notEqual(parent1893(j1867,'paternal_grandfather_reference'),role145(e1875,'father')); // two Alexius
assert.notEqual(role145(j1867,'child'),role145(p1871,'child'));
assert.notEqual(role145(e1873,'child'),role145(e1875,'child'));
for(const e of [j1867,p1871,e1873,e1875]){
 assert.equal(role145(e,'mother'),role145(j1867,'mother'));
 assert.equal(parent1893(e,'maternal_grandfather_reference'),parent1893(j1867,'maternal_grandfather_reference'));
 assert.equal(parent1893(e,'maternal_grandmother_reference'),parent1893(j1867,'maternal_grandmother_reference'));
 assert.equal(parent1893(e,'godmother'),parent1893(j1867,'godmother'));
 assert.equal(parent1893(e,'sponsor_spouse_reference'),parent1893(j1867,'sponsor_spouse_reference'));
}
assert.equal(parent1893(john1895,'godmother'),role145(ted1893,'mother'));
assert.equal(parent1893(john1895,'sponsor_spouse_reference'),role145(ted1893,'father'));
assert.equal(d.house_observations.filter(o=>o.event_id===j1867.id&&o.role==='later_source_house_annotation')[0].number_literal,'232');
const x1875=b6360(8876,'right row 4');assert(!role145(x1875,'father'));assert.equal(d.house_observations.filter(o=>o.event_id===x1875.id&&o.role==='later_source_house_annotation')[0].number_literal,'298');
assert.equal(b6360(8853,'left row 1').locality_normalized,'Mainych');
const twins6360=[b6360(8839,'left row 3 Михаилъ'),b6360(8839,'left row 3 Анна')];assert.notEqual(role145(twins6360[0],'child'),role145(twins6360[1],'child'));
assert.equal(parent1893(e1875,'paternal_grandfather_reference'),parent1893(e1873,'paternal_grandfather_reference'));
const eObs=d.observations.find(o=>o.source_record_id===e1875.source_record_id&&o.role==='child');assert.equal(eObs.name_as_written,'Емилианна');assert.equal(eObs.source_script,'Cyrl');
console.log('Five original 1867–1875 spreads, exact Cyrillic and Latin records, distinct fathers and shared Maria, three source-supported direct anchors and godparent links, twin and alternate house observations preserved.');
const original1897=originalBirth7709.filter(e=>e.date_normalized.startsWith('1897-'));
const original1898=originalBirth7709.filter(e=>e.date_normalized.startsWith('1898-'));
assert.equal(original1897.length,69);assert.deepEqual(original1898.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:50},(_,i)=>i+1));
const johnBrother=ob7709('1898',13)[0];assert.equal(johnBrother.date_normalized,'1898-03-10');assert.equal(johnBrother.house_number_original,'343');assert.notEqual(role145(johnBrother,'child'),role145(john1895,'child'));
for(const r of ['father','mother'])assert.equal(role145(johnBrother,r),role145(john1895,r));
for(const r of ['paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference','godmother','sponsor_spouse_reference'])assert.equal(parent1893(johnBrother,r),parent1893(john1895,r));
const tedBrother=ob7709('1897',8)[0];assert.equal(tedBrother.house_number_original,'232');assert.notEqual(role145(tedBrother,'child'),role145(ted1893,'child'));for(const r of ['father','mother'])assert.equal(role145(tedBrother,r),role145(ted1893,r));
const twin1897a=ob7709('1897',62)[0],twin1897b=ob7709('1897',63)[0];assert.notEqual(role145(twin1897a,'child'),role145(twin1897b,'child'));for(const r of ['father','mother'])assert.equal(role145(twin1897a,r),role145(twin1897b,r));
const p1898=ob7709('1898',19)[0];assert.equal(role145(p1898,'child'),role145(d1899(2),'deceased'));assert.equal(role145(p1898,'father'),role145(d1899(2),'father'));
const motherOnly1898=ob7709('1898',4)[0];assert(!role145(motherOnly1898,'father'));assert.equal(role145(motherOnly1898,'mother'),role145(b6360(8876,'left row 2'),'child'));
const aAnna=ob7709('1897',59)[0];assert.notEqual(role145(aAnna,'mother'),role145(baran1893,'mother')); // remarriage not corroborated yet
console.log('Complete original 1897 and first 28 original 1898 births, Baran and Necypor brothers, distinct twins and potential remarriage unmerged, 1899 death and 1875 mother linkage.');
const cmp1899=d.records.filter(r=>r.archive_ref==='TsDIAL 201/4a/7709 — Voloshcha original births'&&r.record_type==='birth_parallel'&&Number(r.page_locator.split(' ')[1])>=42);assert.equal(cmp1899.length,61);
const ids1899=new Set(cmp1899.map(r=>r.id)), eq1899=d.record_equivalence.filter(q=>ids1899.has(q.comparison_record_id));assert.equal(eq1899.length,61);assert.equal(new Set(eq1899.map(q=>q.original_record_id)).size,61);assert(!d.events.some(e=>ids1899.has(e.source_record_id)));
const actualMaria=cmp1899.find(r=>r.page_locator==='Image 46'&&r.row_locator==='right row 3');assert.equal(eq1899.find(q=>q.comparison_record_id===actualMaria.id).original_record_id,b1899(46).source_record_id);assert(actualMaria.exact_transcription.includes('house: 228'));assert(actualMaria.exact_transcription.includes('Emilianna'));assert.equal(b1899(46).house_number_original,'343');assert(d.house_observations.some(o=>o.record_id===actualMaria.id&&o.number_literal==='228'));
const origCorrection=cmp1899.find(r=>r.page_locator==='Image 43'&&r.row_locator==='right row 3');assert(origCorrection.exact_transcription.includes('Michaelis [Joannis crossed out]'));assert.equal(role145(barnaba1894,'mother'),role145(b1899(16),'mother'));const trueGrandfather=parent1893(barnaba1894,'maternal_grandfather_reference');assert.notEqual(trueGrandfather,parent1893(b1899(16),'maternal_grandfather_reference'));assert(d.observations.some(o=>o.source_record_id===origCorrection.id&&o.role==='maternal_grandfather_reference'&&o.person_id===trueGrandfather));
assert.equal(original1898.length,50);
const original1900=originalBirth7709.filter(e=>e.date_normalized.startsWith('1900-'));assert.equal(original1900.length,85);assert.deepEqual(original1900.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:85},(_,i)=>i+1));
const liveTwin=ob7709('1900',3)[0],stillTwin=ob7709('1900',4)[0],otherMelania=ob7709('1900',5)[0];assert.notEqual(role145(liveTwin,'child'),role145(stillTwin,'child'));assert.notEqual(role145(liveTwin,'child'),role145(otherMelania,'child'));assert.equal(role145(liveTwin,'mother'),role145(stillTwin,'mother'));assert.equal(role145(liveTwin,'father'),role145(stillTwin,'father'));assert(!original7709.some(e=>e.source_record_id===stillTwin.source_record_id&&e.event_type==='baptism'));assert(!original7709.some(e=>e.source_record_id===ob7709('1898',48)[0].source_record_id&&e.event_type==='baptism'));
for(const [birth,death] of [[33,30],[39,3],[47,20]])assert.equal(role145(ob7709('1898',birth)[0],'child'),role145(d1899(death),'deceased'));
console.log('Complete 1898 originals and 61 original 1899 parallel entries, corrected Maria grandfather links mother and marriage, house correction, 1900 twin children and scoped death links.');

const y1901=originalBirth7709.filter(e=>e.date_normalized.startsWith('1901-'));assert.equal(y1901.length,68);assert.deepEqual(y1901.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:68},(_,i)=>i+1));
const twin20=ob7709('1900',20)[0],twin21=ob7709('1900',21)[0];assert.notEqual(role145(twin20,'child'),role145(twin21,'child'));for(const r of ['father','mother'])assert.equal(role145(twin20,r),role145(twin21,r));
const p1900=ob7709('1900',79)[0];assert(!role145(p1900,'father'));assert(role145(p1900,'mother'));
const necpair=ob7709('1900',81)[0];assert.notEqual(parent1893(necpair,'paternal_grandfather_reference'),parent1893(necpair,'maternal_grandfather_reference'));const prior73=originalBirth7709.find(e=>{const r=d.records.find(x=>x.id===e.source_record_id);return r?.page_locator==='Image 35'&&r?.row_locator==='right row 3'});assert.equal(role145(necpair,'father'),role145(prior73,'father'));
console.log('Complete 1900 original register, 85 distinct annual serials, separate twins and mother-only child; complete 1901 births.');

const twins1901=[ob7709('1901',24)[0],ob7709('1901',25)[0]];assert.notEqual(role145(twins1901[0],'child'),role145(twins1901[1],'child'));for(const r of ['father','mother'])assert.equal(role145(twins1901[0],r),role145(twins1901[1],r));
const still1901=ob7709('1901',47)[0];assert(!original7709.some(e=>e.source_record_id===still1901.source_record_id&&e.event_type==='baptism'));assert.equal(still1901.house_number_original,'234');
for(const serial of [9,18,23,35,48,50,51])assert(!role145(ob7709('1901',serial)[0],'father'));
assert.notEqual(role145(ob7709('1901',34)[0],'child'),role145(ob7709('1900',31)[0],'child'));for(const r of ['father','mother'])assert.equal(role145(ob7709('1901',34)[0],r),role145(ob7709('1900',31)[0],r)); // same family, distinct child births at h11
const y1902=originalBirth7709.filter(e=>e.date_normalized.startsWith('1902-'));assert.equal(y1902.length,90);assert.deepEqual(y1902.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:90},(_,i)=>i+1));
const twins1902=[ob7709('1902',15)[0],ob7709('1902',16)[0]];assert.notEqual(role145(twins1902[0],'child'),role145(twins1902[1],'child'));for(const r of ['father','mother'])assert.equal(role145(twins1902[0],r),role145(twins1902[1],r));
console.log('Complete 1901 original register, complete 1902 births, distinct twins and stillbirth/no baptism with evidence-backed joins.');

const y1903=originalBirth7709.filter(e=>e.date_normalized.startsWith('1903-'));assert.equal(y1903.length,65);assert.deepEqual(y1903.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:65},(_,i)=>i+1));
const andreasBaran1902=ob7709('1902',31)[0],parasceviaBaran1903=ob7709('1903',42)[0],mariaWojtow1903=ob7709('1903',31)[0];
assert.equal(andreasBaran1902.house_number_original,'228');assert.equal(parasceviaBaran1903.house_number_original,'228');assert.notEqual(role145(andreasBaran1902,'child'),role145(john1895,'child'));assert.notEqual(role145(andreasBaran1902,'child'),role145(parasceviaBaran1903,'child'));
for(const e of [andreasBaran1902,parasceviaBaran1903]){for(const r of ['father','mother'])assert.equal(role145(e,r),role145(john1895,r));for(const r of ['paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(parent1893(e,r),parent1893(john1895,r));}
assert.equal(parent1893(mariaWojtow1903,'maternal_grandfather_reference'),parent1893(john1895,'paternal_grandfather_reference'));assert.equal(parent1893(mariaWojtow1903,'maternal_grandmother_reference'),parent1893(john1895,'paternal_grandmother_reference'));
const andreasNecypor1902=ob7709('1902',48)[0];assert.equal(andreasNecypor1902.house_number_original,'232');assert.notEqual(role145(andreasNecypor1902,'child'),role145(ted1893,'child'));for(const r of ['father','mother'])assert.equal(role145(andreasNecypor1902,r),role145(ted1893,r));
for(const e of [ob7709('1902',28)[0],ob7709('1903',34)[0]]){assert.equal(parent1893(e,'maternal_grandfather_reference'),trueGrandfather);assert.equal(role145(e,'mother'),role145(barnaba1894,'mother'));}
const justina1901=ob7709('1901',15)[0],maria1902=ob7709('1902',89)[0];assert.notEqual(role145(justina1901,'child'),role145(maria1902,'child'));for(const r of ['father','mother'])assert.equal(role145(justina1901,r),role145(maria1902,r));
const tw1902=[ob7709('1902',40)[0],ob7709('1902',41)[0]];assert.notEqual(role145(tw1902[0],'child'),role145(tw1902[1],'child'));for(const r of ['father','mother'])assert.equal(role145(tw1902[0],r),role145(tw1902[1],r));
console.log('Complete 1902 and 1903 births; direct Baran and Necypor siblings, paternal aunt, corrected h85 maternal pedigree, acknowledged paternity and twins verified.');
const y1904=originalBirth7709.filter(e=>e.date_normalized.startsWith('1904-'));assert.equal(y1904.length,69);assert.deepEqual(y1904.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),Array.from({length:69},(_,i)=>i+1));
const y1905=originalBirth7709.filter(e=>e.date_normalized.startsWith('1905-'));assert.equal(y1905.length,88);assert.deepEqual(y1905.map(e=>serial956ByRecord.get(e.source_record_id)).sort((a,b)=>a-b),[...Array.from({length:87},(_,i)=>i+1),83].sort((a,b)=>a-b));
const silvesterSon=ob7709('1903',51)[0],basiliusSon=ob7709('1904',61)[0];assert.equal(silvesterSon.house_number_original,'343');assert.equal(basiliusSon.house_number_original,'59');
for(const r of ['grandfather_reference','grandmother_reference']){assert.equal(parent1893(silvesterSon,'paternal_'+r),parent1893(john1895,'maternal_'+r));assert.equal(parent1893(basiliusSon,'paternal_'+r),parent1893(john1895,'paternal_'+r));}
assert.notEqual(role145(silvesterSon,'child'),role145(ted1893,'child'));assert.notEqual(role145(basiliusSon,'father'),role145(john1895,'father'));
const j1905=ob7709('1905',8)[0];for(const r of ['father','mother'])assert.equal(role145(j1905,r),role145(maria1902,r));assert.notEqual(role145(j1905,'child'),role145(maria1902,'child'));assert.notEqual(role145(j1905,'child'),role145(justina1901,'child'));
const cousinH86=[ob7709('1905',1)[0],ob7709('1905',21)[0]];for(const r of ['paternal_grandfather_reference','paternal_grandmother_reference'])assert.equal(parent1893(cousinH86[0],r),parent1893(cousinH86[1],r));for(const r of ['father','mother','child'])assert.notEqual(role145(cousinH86[0],r),role145(cousinH86[1],r));
const still1903=ob7709('1903',61)[0];assert(!original7709.some(e=>e.source_record_id===still1903.source_record_id&&e.event_type==='baptism'));for(const [y,n] of [['1904',45],['1904',52],['1904',58],['1905',13]])assert(!role145(ob7709(y,n)[0],'father'));
console.log('Complete original 1903 and 1904 birth years, complete 1905 register, source-backed Baran and Necypor uncles, h174 child, h86 brothers, and absent parent evidence.');
const y1906=originalBirth7709.filter(e=>e.date_normalized.startsWith('1906-'));assert.equal(y1906.length,94);assert.deepEqual(y1906.map(e=>serial956ByRecord.get(e.source_record_id)).filter(n=>Number.isInteger(n)&&n>0).sort((a,b)=>a-b),Array.from({length:93},(_,i)=>i+1));
const cyrillus1906=ob7709('1906',17)[0];assert.equal(cyrillus1906.house_number_original,'228');assert.equal(cyrillus1906.date_normalized,'1906-02-19');assert.notEqual(role145(cyrillus1906,'child'),role145(john1895,'child'));for(const r of ['father','mother'])assert.equal(role145(cyrillus1906,r),role145(john1895,r));for(const r of ['paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(parent1893(cyrillus1906,r),parent1893(john1895,r));assert(d.records.find(r=>r.id===cyrillus1906.source_record_id).notes.includes('1939'));
const twins1905h25=ob7709('1905',83);assert.equal(twins1905h25.length,2);assert.notEqual(role145(twins1905h25[0],'child'),role145(twins1905h25[1],'child'));for(const r of ['father','mother'])assert.equal(role145(twins1905h25[0],r),role145(twins1905h25[1],r));
const h174Magdalenas=[ob7709('1905',54)[0],ob7709('1906',8)[0]];for(const r of ['paternal_grandfather_reference','paternal_grandmother_reference'])assert.equal(parent1893(h174Magdalenas[0],r),parent1893(h174Magdalenas[1],r));for(const r of ['father','mother','child'])assert.notEqual(role145(h174Magdalenas[0],r),role145(h174Magdalenas[1],r));for(const r of ['father','mother'])assert.equal(role145(h174Magdalenas[1],r),role145(j1905,r));
const h85Michael1905=ob7709('1905',49)[0];assert.equal(parent1893(h85Michael1905,'maternal_grandfather_reference'),trueGrandfather);assert.equal(role145(h85Michael1905,'mother'),role145(barnaba1894,'mother'));
const correctedKoca=[ob7709('1904',41)[0],ob7709('1906',21)[0]];for(const r of ['father','mother'])assert.equal(role145(correctedKoca[0],r),role145(correctedKoca[1],r));assert.notEqual(parent1893(correctedKoca[0],'maternal_grandfather_reference'),parent1893(correctedKoca[1],'maternal_grandfather_reference'));
const corrected350=ob7709('1906',7)[0];const earlier350=originalBirth7709.find(e=>d.records.some(r=>r.id===e.source_record_id&&r.page_locator==='Image 59'&&r.row_locator==='left row 2'));for(const r of ['paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(parent1893(corrected350,r),parent1893(earlier350,r));assert.equal(corrected350.house_number_original,'350');assert.notEqual(role145(corrected350,'child'),role145(ob7709('1904',3)[0],'child'));
for(const s of [74,85]){const e=ob7709('1905',s)[0];assert(!original7709.some(x=>x.source_record_id===e.source_record_id&&x.event_type==='baptism'));}
console.log('Complete 1905 register and 1906 records, twins distinct, John brother Cyrillus, h174 cousins, corrected h85 and h205 pedigrees and stillbirths verified.');

const markoNotice=d.records.find(r=>r.archive_ref==='TsDIAL 201/4a/7709 — Voloshcha original births'&&r.row_locator.includes('interlinear'));assert(markoNotice);assert(markoNotice.exact_transcription.includes('Марко Нечипоръ'));assert(markoNotice.exact_transcription.includes('legitimat'));const markoBirth=y1906.find(e=>e.source_record_id===markoNotice.id);assert.equal(markoBirth.date_normalized,'1906-04-30');assert.equal(markoBirth.house_number_original,null);assert(!serial956ByRecord.get(markoNotice.id));for(const role of ['godfather','godmother','baptizing_priest'])assert(!role145(markoBirth,role));const markoBaptism=original7709.find(e=>e.source_record_id===markoNotice.id&&e.event_type==='baptism');assert(markoBaptism);assert.equal(markoBaptism.date_normalized,null);
const alexius1906=ob7709('1906',58)[0];assert.equal(alexius1906.house_number_original,'343');for(const r of ['father','mother'])assert.equal(role145(alexius1906,r),role145(silvesterSon,r));for(const r of ['paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(parent1893(alexius1906,r),parent1893(silvesterSon,r));const alexBap=original7709.find(e=>e.source_record_id===alexius1906.source_record_id&&e.event_type==='baptism');assert.equal(role145(alexBap,'godmother'),role145(john1895,'mother'));assert.notEqual(role145(alexius1906,'child'),role145(silvesterSon,'child'));
const tim1906=ob7709('1906',63)[0],tim1905=ob7709('1905',59)[0];assert.equal(role145(tim1906,'father'),role145(tim1905,'father'));assert.notEqual(role145(tim1906,'mother'),role145(tim1905,'mother'));
const end1906=ob7709('1906',93)[0];assert.equal(end1906.date_normalized,'1906-12-30');assert.equal(end1906.house_number_original,'225');assert.equal(parent1893(end1906,'maternal_grandmother_reference'),parent1893(originalBirth7709.find(e=>d.records.some(r=>r.id===e.source_record_id&&r.page_locator==='Image 14'&&r.row_locator==='right row 4')),'maternal_grandmother_reference'));
console.log('Complete 1906 birth register: 93 annual serials plus separately attested Cyrillic notice, exact cousin and godmother links, distinct wife identities, and final annual entry verified.');

const new6360=rows6360.filter(r=>Number(r.page_locator.split(' ')[1])<=8824);assert.equal(new6360.length,181);
assert(!new6360.some(r=>['Image 8804','Image 8805','Image 8815','Image 8817'].includes(r.page_locator)));
const newEvents6360=events6360.filter(e=>new6360.some(r=>r.id===e.source_record_id));assert.equal(newEvents6360.filter(e=>e.event_type==='birth').length,181);assert.equal(newEvents6360.filter(e=>e.event_type==='baptism').length,178);assert.equal(newEvents6360.filter(e=>e.event_type==='paternity_acknowledgment').length,2);
const jewishBirth=b6360(8812,'right row 1');assert.equal(jewishBirth.date_normalized,'1862-10-21');assert.equal(jewishBirth.house_number_original,'118');assert(!newEvents6360.some(e=>e.source_record_id===jewishBirth.source_record_id&&e.event_type==='baptism'));const jWitness=ix.roleRows.get(jewishBirth.id).filter(o=>o.role==='birth_witness');assert.equal(jWitness.length,2);
for(const [im,row,precision] of [[8806,'right row 1','month'],[8807,'left row 1','year']]){const e=b6360(im,row);assert.equal(e.date_precision,precision);assert(!newEvents6360.some(x=>x.source_record_id===e.source_record_id&&x.event_type==='baptism'));}
const ackTwins6360=[b6360(8821,'right row 4 twin 1'),b6360(8821,'right row 4 twin 2')];assert.notEqual(role145(ackTwins6360[0],'child'),role145(ackTwins6360[1],'child'));const ack6360=newEvents6360.find(e=>e.event_type==='paternity_acknowledgment'&&e.date_normalized==='1864-06-26');assert(ack6360);const ackRoles=ix.roleRows.get(ack6360.id);assert.equal(new Set(ackRoles.filter(o=>o.role==='child').map(o=>o.person_id)).size,2);assert.equal(new Set(ackRoles.filter(o=>o.role==='father').map(o=>o.person_id)).size,1);assert.equal(new Set(ackRoles.filter(o=>o.role==='paternity_acknowledgment_witness').map(o=>o.person_id)).size,2);
const auntAnna=b6360(8819,'right row 5');assert.equal(auntAnna.date_normalized,'1863-12-17');assert.equal(auntAnna.house_number_original,'59');assert.equal(role145(auntAnna,'father'),parent1893(john1895,'paternal_grandfather_reference'));assert.equal(role145(auntAnna,'mother'),parent1893(john1895,'paternal_grandmother_reference'));const helenna=b6360(8822,'left row 5');const hbapt=events6360.find(e=>e.source_record_id===helenna.source_record_id&&e.event_type==='baptism');assert.equal(role145(hbapt,'godmother'),role145(auntAnna,'mother'));
console.log('Original 6360 historical birth index: 181 local children/attestations, duplicate refilms omitted, damaged partial dates, Jewish birth witnesses and one shared twin paternity acknowledgment, Baran ancestry and spiritual role verified.');

const v227Rows=rows6360.filter(r=>{const i=Number(r.page_locator.split(' ')[1]);return i>=8825&&i<=8832});assert.equal(v227Rows.length,88);
const v227Events=events6360.filter(e=>v227Rows.some(r=>r.id===e.source_record_id));assert.equal(v227Events.filter(e=>e.event_type==='birth').length,88);assert.equal(v227Events.filter(e=>e.event_type==='baptism').length,88);
assert(v227Events.every(e=>e.locality_normalized==='Voloshcha'));
const auntAhaphia=b6360(8832,'right row 3');assert.equal(auntAhaphia.house_number_original,'59');assert.equal(auntAhaphia.date_normalized,'1866-11-20');assert.notEqual(role145(auntAhaphia,'child'),role145(auntAnna,'child'));for(const r of ['father','mother'])assert.equal(role145(auntAhaphia,r),role145(auntAnna,r));for(const r of ['paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(parent1893(auntAhaphia,r),parent1893(auntAnna,r));
const v227Bapt=e=>events6360.find(x=>x.source_record_id===e.source_record_id&&x.event_type==='baptism');assert.equal(role145(v227Bapt(auntAhaphia),'godmother'),role145(v227Bapt(auntAnna),'godmother'));
const twins1865=[b6360(8827,'right row 2 twin 1'),b6360(8827,'right row 2 twin 2')];assert.notEqual(role145(twins1865[0],'child'),role145(twins1865[1],'child'));for(const r of ['father','mother'])assert.equal(role145(twins1865[0],r),role145(twins1865[1],r));for(const r of ['godfather','godmother'])assert.equal(role145(v227Bapt(twins1865[0]),r),role145(v227Bapt(twins1865[1]),r));
const kuspisLater=b6360(8829,'left row 1');assert.equal(role145(kuspisLater,'father'),ackRoles.find(o=>o.role==='father').person_id);assert.equal(role145(kuspisLater,'mother'),role145(ackTwins6360[0],'mother'));
const latnPriestBapt=v227Bapt(b6360(8827,'right row 4'));assert(d.observations.some(o=>o.source_record_id===latnPriestBapt.source_record_id&&o.role==='baptizing_priest'&&o.name_as_written.includes('lat.')));
console.log('1865–1866 original birth index: 88 local births, distinct twin sisters, family reconciliation, acknowledged father later legitimate child, Baran sisters and shared godmother, specific Latin-rite priest.');

const v228Rows=rows6360.filter(r=>{const i=Number(r.page_locator.split(' ')[1]);return i>=8834&&i<=8838});assert.equal(v228Rows.length,68);
const v228Events=events6360.filter(e=>v228Rows.some(r=>r.id===e.source_record_id));assert.equal(v228Events.filter(e=>e.event_type==='birth').length,68);assert.equal(v228Events.filter(e=>e.event_type==='baptism').length,68);assert.equal(v228Events.filter(e=>e.event_type==='paternity_acknowledgment').length,1);
assert.equal(v228Rows.filter(r=>r.source_script==='Latn').length,36);assert.equal(v228Rows.filter(r=>r.source_script==='Cyrl').length,32);
const mixedLat=b6360(8836,'right row 2'),mixedCyr=b6360(8836,'right row 3');assert.equal(d.records.find(r=>r.id===mixedLat.source_record_id).source_script,'Latn');assert.equal(d.records.find(r=>r.id===mixedCyr.source_record_id).source_script,'Cyrl');assert(d.records.find(r=>r.id===mixedCyr.source_record_id).exact_transcription.includes('Марія'));
const ambiguousMonth=b6360(8835,'left row 1');assert.equal(ambiguousMonth.date_normalized,'1867');assert.equal(ambiguousMonth.date_precision,'year');
const widowRecord=b6360(8836,'left row 8');assert(!role145(widowRecord,'father'));assert(d.observations.some(o=>o.source_record_id===widowRecord.source_record_id&&o.role==='mother_former_spouse_reference'&&o.name_as_written==='Joannem Stecyszyn'));
const v228Ack=v228Events.find(e=>e.event_type==='paternity_acknowledgment');assert.equal(v228Ack.date_normalized,null);assert.equal(ix.roleRows.get(v228Ack.id).filter(o=>o.role==='paternity_acknowledgment_witness').length,2);
const seraphina1867=b6360(8835,'right row 4');assert.equal(role145(v227Bapt(seraphina1867),'godmother'),role145(auntAnna,'mother'));
const asAboveMidwife=b6360(8837,'right row 2');assert(d.records.find(r=>r.id===asAboveMidwife.source_record_id).exact_transcription.includes('якъ выше'));assert(d.observations.some(o=>o.source_record_id===asAboveMidwife.source_record_id&&o.role==='midwife'&&o.name_as_written==='Анастасія Павлюхъ'));assert(!d.observations.some(o=>o.source_record_id===asAboveMidwife.source_record_id&&o.role==='midwife'&&o.name_as_written==='якъ выше'));
const joannesReuse1867=b6360(8835,'left row 3'),joannesReuse1866=b6360(8830,'left row 3');assert.notEqual(role145(joannesReuse1867,'child'),role145(joannesReuse1866,'child'));for(const r of ['father','mother'])assert.equal(role145(joannesReuse1867,r),role145(joannesReuse1866,r));
console.log('1867–1868 original register: 68 local births and baptisms, page-specific script transition, explicit witness and widow roles, date precision, Baran godmother, name reuse and resolved midwife reference.');

const v229Rows=rows6360.filter(r=>{const i=Number(r.page_locator.split(' ')[1]);return i>=8840&&i<=8844});assert.equal(v229Rows.length,63);
const v229Events=events6360.filter(e=>v229Rows.some(r=>r.id===e.source_record_id));assert.equal(v229Events.filter(e=>e.event_type==='birth').length,61);assert.equal(v229Events.filter(e=>e.event_type==='baptism').length,61);assert.equal(v229Events.filter(e=>e.event_type==='paternity_acknowledgment').length,3);assert.equal(v229Events.filter(e=>e.event_type==='parish_correspondence').length,1);assert.equal(v229Events.filter(e=>e.event_type==='parish_commentary').length,1);
assert(!rows6360.some(r=>r.page_locator==='Image 8845'));
const wenceslaus1869=b6360(8842,'left row 4');const wenceslausId=role145(wenceslaus1869,'child');assert.equal(wenceslaus1869.date_normalized,'1869-05-08');assert.equal(wenceslaus1869.house_number_original,'15');assert.equal(v227Bapt(wenceslaus1869).date_normalized,'1869-05-12');const wenceslausProfile=ix.profile(wenceslausId);assert(wenceslausProfile);assert(wenceslausProfile.names.some(n=>n.name==='Viacheslav Lev'));assert(wenceslausProfile.names.some(n=>n.name==='Wenceslaus Lew'));assert(ix.find('Wenceslaus Lew').some(p=>p.id===wenceslausId));const wCorrespondence=wenceslausProfile.timeline.filter(e=>['parish_correspondence','parish_commentary'].includes(e.event_type));assert.equal(wCorrespondence.length,2);assert(wCorrespondence.every(e=>e.role==='correspondence_subject'));assert(wCorrespondence.some(e=>e.record.citation.includes('file-1553029')));assert(wCorrespondence.some(e=>e.record.citation.includes('file-1553039')));assert(ix.records.get(wenceslaus1869.source_record_id).notes.includes('Concordia'));assert.equal(ix.records.get(wenceslaus1869.source_record_id).fields.filter(f=>f.field_key.startsWith('related_source_')).length,2);assert.equal(wenceslausProfile.timeline.filter(e=>e.role==='child'&&e.event_type==='birth').length,1);assert.equal(wenceslausProfile.timeline.filter(e=>e.role==='child'&&e.event_type==='baptism').length,1);const wGed=gedcom(d,wenceslausId);assert(wGed.includes('parish_correspondence'));assert(wGed.includes('parish_commentary'));assert(wGed.includes('file-1553029'));assert(wGed.includes('file-1553039'));
const motherOnlyMacrina=b6360(8844,'right row 7');assert(!role145(motherOnlyMacrina,'father'));for(const r of ['grandfather_reference','grandmother_reference'])assert.equal(parent1893(motherOnlyMacrina,'maternal_'+r),parent1893(wenceslaus1869,'paternal_'+r));
const laterAck=b6360(8840,'right row 1');const earlierAck=b6360(8834,'left row 3');const ackFor=e=>events6360.find(x=>x.source_record_id===e.source_record_id&&x.event_type==='paternity_acknowledgment');assert.equal(role145(ackFor(laterAck),'father'),role145(ackFor(earlierAck),'father'));assert.notEqual(role145(laterAck,'child'),role145(earlierAck,'child'));assert.equal(ix.roleRows.get(ackFor(laterAck).id).filter(o=>o.role==='paternity_acknowledgment_witness').length,2);
console.log('1868–1869 original register: 61 local births, 3 explicit acknowledgments, two distinct parish correspondence documents with one child UUID, story/citations on profile, GEDCOM custom events, and household connections.');

const v230Rows=rows6360.filter(r=>{const i=Number(r.page_locator.split(' ')[1]);return i>=8846&&i<=8848});assert.equal(v230Rows.length,43);
const v230Events=events6360.filter(e=>v230Rows.some(r=>r.id===e.source_record_id));assert.equal(v230Events.filter(e=>e.event_type==='birth').length,42);assert.equal(v230Events.filter(e=>e.event_type==='baptism').length,42);assert.equal(v230Events.filter(e=>e.event_type==='village_fire').length,1);
const fire1870=v230Events.find(e=>e.event_type==='village_fire');assert.equal(fire1870.date_normalized,'1870-06-17');assert.equal(fire1870.house_number_original,null);assert.equal(fire1870.locality_normalized,'Voloshcha');const fireRecord=ix.records.get(fire1870.source_record_id);assert(fireRecord.citation.includes('file-1552925'));assert(fireRecord.notes.includes('ordinal positions'));assert(fireRecord.notes.includes('probability'));const fireRoles=ix.roleRows.get(fire1870.id).filter(o=>o.role==='affected_householder');assert.equal(fireRoles.length,47);assert.equal(new Set(fireRoles.map(o=>o.person_id)).size,47);const sameFireName=fireRoles.filter(o=>o.name_as_written==='Андрусъ Левъ');assert.equal(sameFireName.length,2);assert.notEqual(sameFireName[0].person_id,sameFireName[1].person_id);
for(const row of fireRoles){assert(ix.profile(row.person_id).timeline.some(e=>e.id===fire1870.id&&e.role==='affected_householder'));}const fireGed=gedcom(d,fireRoles[0].person_id);assert(fireGed.includes('village_fire'));assert(fireGed.includes('file-1552925'));
for(const pair of [['right row 6 twin 1','right row 6 twin 2'],['right row 9 twin 1','right row 9 twin 2']]){const a=b6360(8847,pair[0]),b=b6360(8847,pair[1]);assert(a&&b);assert.notEqual(role145(a,'child'),role145(b,'child'));}
console.log('1869–1870 original register: 42 births plus a single source-cited village fire event on 47 distinct profiles; no invented house numbers or same-name merges.');

const v231Rows=rows6360.filter(r=>{const i=Number(r.page_locator.split(' ')[1]);return i>=8849&&i<=8852});assert.equal(v231Rows.length,56);
const v231Events=events6360.filter(e=>v231Rows.some(r=>r.id===e.source_record_id));assert.equal(v231Events.filter(e=>e.event_type==='birth').length,56);assert.equal(v231Events.filter(e=>e.event_type==='baptism').length,56);assert.equal(v231Events.filter(e=>e.event_type==='paternity_acknowledgment').length,1);assert.equal(v231Events.filter(e=>e.event_type==='death').length,1);
const antoniy1871=b6360(8851,'right row 3');assert.equal(antoniy1871.house_number_original,'59');assert.equal(antoniy1871.date_normalized,'1871-01-29');assert.notEqual(role145(antoniy1871,'child'),role145(auntAnna,'child'));for(const k of ['father','mother'])assert.equal(role145(antoniy1871,k),role145(auntAnna,k));const antoniyDeath=v231Events.find(e=>e.event_type==='death');assert.equal(antoniyDeath.date_normalized,'1871-10-02');assert.equal(antoniyDeath.house_number_original,null);assert.equal(antoniyDeath.locality_normalized,null);assert.equal(role145(antoniyDeath,'deceased'),role145(antoniy1871,'child'));assert(gedcom(d,role145(antoniy1871,'child')).includes('1 DEAT'));
console.log('1870–1871 original register: 56 births, separate Baran infant death annotated on birth record, paternity acknowledgment and alternate house number.');

const v232Rows=rows6360.filter(r=>{const i=Number(r.page_locator.split(' ')[1]);return i>=8854&&i<=8858});assert.equal(v232Rows.length,70);assert(!rows6360.some(r=>r.page_locator==='Image 8859'));
const v232Events=events6360.filter(e=>v232Rows.some(r=>r.id===e.source_record_id));assert.equal(v232Events.filter(e=>e.event_type==='birth').length,70);assert.equal(v232Events.filter(e=>e.event_type==='baptism').length,70);
const auntAnna1872=b6360(8858,'right row 4');assert.equal(auntAnna1872.date_normalized,'1872-10-15');assert.equal(auntAnna1872.house_number_original,'59');assert.notEqual(role145(auntAnna1872,'child'),role145(auntAnna,'child'));for(const k of ['father','mother'])assert.equal(role145(auntAnna1872,k),role145(auntAnna,k));assert(ix.records.get(auntAnna1872.source_record_id).notes.includes('1943'));const a1903=ob7709('1903',31)[0];assert.notEqual(role145(a1903,'mother'),role145(auntAnna,'child'));assert.notEqual(role145(a1903,'mother'),role145(auntAnna1872,'child'));
const andrii45=b6360(8854,'right row 2'),andrii37=b6360(8854,'left row 8');assert.notEqual(role145(andrii45,'father'),role145(andrii37,'father'));assert.equal(andrii45.house_number_original,'45');assert.equal(andrii37.house_number_original,'37');assert.equal(new Set(ix.roleRows.get(fire1870.id).map(o=>o.person_id)).size,47);
console.log('1871–1872: 70 births, distinct same-name Baran sisters, no inferred merge to later mother, two distinct Andreas Lev households, duplicate film excluded.');

const fireHouse=ix.houseTimeline('a968c168-c039-5200-8d1d-60d31ad1c8b1');
const fireClaim=fireHouse.timeline.find(o=>o.event_id===fire1870.id);
assert(fireClaim?.inferred);assert.equal(fireClaim.status,'probable');assert.equal(fireClaim.associated_participants.length,1);assert.equal(fireClaim.associated_participants[0].name_as_written,'Андрусъ Гарасимовъ Левъ');assert.equal(fireClaim.associated_participants[0].person_id,role145(andrii45,'father'));assert.equal(fireClaim.evidence.length,4);
for(const anchor of ['1552882','1552911','1552976','1552969'])assert(fireClaim.evidence.some(r=>r.citation.includes(anchor)));
assert(!d.house_observations.some(o=>o.event_id===fire1870.id));assert(!ix.eventHouses.has(fire1870.id));assert(!ix.findHouses('45').filter(h=>h.id!==fireHouse.id).some(h=>ix.houseTimeline(h.id).timeline.some(o=>o.event_id===fire1870.id)));
console.log('House 45: probable fire association confined to one identified householder, four independent birth record citations; no recorded number invented.');

const v233Rows=rows6360.filter(r=>[8860,8862,8863,8864,8866,8867].includes(Number(r.page_locator.split(' ')[1])));assert.equal(v233Rows.length,61);
const v233Events=events6360.filter(e=>v233Rows.some(r=>r.id===e.source_record_id));assert.equal(v233Events.filter(e=>e.event_type==='birth').length,60);assert.equal(v233Events.filter(e=>e.event_type==='baptism').length,60);assert.equal(v233Events.filter(e=>e.event_type==='village_fire').length,1);assert.equal(v233Events.filter(e=>e.event_type==='death').length,15);for(const e of v233Events.filter(e=>e.event_type==='death')){assert.equal(e.house_number_original,null);assert.equal(e.locality_normalized,null);const birth=v233Events.find(b=>b.source_record_id===e.source_record_id&&b.event_type==='birth');assert.equal(role145(e,'deceased'),role145(birth,'child'));assert(e.date_normalized>birth.date_normalized);}
assert(!rows6360.some(r=>['Image 8861','Image 8868'].includes(r.page_locator)));
const fire1873=v233Events.find(e=>e.event_type==='village_fire');assert.equal(fire1873.date_normalized,'1873-07-11');assert.equal(fire1873.house_number_original,null);assert.equal(fire1873.locality_normalized,'Voloshcha');const fireRecord1873=ix.records.get(fire1873.source_record_id);assert(fireRecord1873.citation.includes('file-1552980'));assert(fireRecord1873.notes.includes('three years earlier'));assert(fireRecord1873.notes.includes('suspected, not proved'));const fireRoles1873=ix.roleRows.get(fire1873.id);assert.equal(fireRoles1873.length,12);assert.equal(new Set(fireRoles1873.map(o=>o.person_id)).size,12);assert(!d.house_observations.some(o=>o.event_id===fire1873.id));assert(!fireHouse.timeline.some(o=>o.event_id===fire1873.id));assert(!fireRoles1873.some(o=>fireRoles.some(r=>r.person_id===o.person_id)));
const h45Benedict=b6360(8864,'right row 5');assert.equal(h45Benedict.house_number_original,'45');assert.equal(h45Benedict.date_normalized,'1873-08-02');assert.equal(role145(h45Benedict,'father'),role145(andrii45,'father'));
const h46Kateryna=b6360(8866,'right row 2');assert.equal(h46Kateryna.house_number_original,'46');assert.equal(role145(h46Kateryna,'father'),role145(b6360(8850,'left row 4'),'father'));
const melaniaWidow=b6360(8867,'left row 2');assert.equal(melaniaWidow.date_normalized,'1874-01-15');assert(!ix.roleRows.get(melaniaWidow.id).some(o=>o.role==='father'));assert(ix.records.get(melaniaWidow.source_record_id).notes.includes('four months after'));
const newYear=b6360(8867,'left row 1');assert.equal(newYear.date_normalized,'1874-01-01');assert(ix.records.get(newYear.source_record_id).fields.some(f=>f.field_key==='birth_literal'&&f.value_as_written.includes('1873')&&f.verification==='qualified'));
console.log('1873–1874: 60 births, second fire memorial with 12 distinct named householders and no fabricated numbered properties; house 45 and 46 families verified, date discrepancy and widow note preserved.');

const v235Rows=rows6360.filter(r=>[8869,8871,8872,8873,8874,8875,8877,8878].includes(Number(r.page_locator.split(' ')[1])));assert.equal(v235Rows.length,80);
const v235Events=events6360.filter(e=>v235Rows.some(r=>r.id===e.source_record_id));assert.equal(v235Events.filter(e=>e.event_type==='birth').length,79);assert.equal(v235Events.filter(e=>e.event_type==='baptism').length,79);assert.equal(v235Events.filter(e=>e.event_type==='death').length,16);assert.equal(v235Events.filter(e=>e.event_type==='parish_administrative_circular').length,1);
assert(!rows6360.some(r=>r.page_locator==='Image 8870'));const circ=v235Events.find(e=>e.event_type==='parish_administrative_circular');assert.equal(circ.date_normalized,'1875-09-25');assert.equal(circ.house_number_original,null);assert(!ix.roleRows.has(circ.id));const cr=ix.records.get(circ.source_record_id);assert(cr.citation.includes('file-1552897'));assert(cr.notes.includes('Latin'));assert(cr.exact_transcription.includes('Matrikenscheine'));
const m1875=b6360(8877,'left row 3');assert.equal(m1875.date_normalized,'1875-10-29');assert.equal(m1875.house_number_original,'140');const m1899v235=d.events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1899-06-20'&&e.row_locator==='right row 1'&&e.citation.includes('file-1012621'));assert(m1899v235);assert.equal(role145(m1875,'child'),role145(m1899v235,'bride'));
const marthaChild=b6360(8869,'right row 4');assert.equal(marthaChild.house_number_original,'153');const marthaEarlier=b6360(8820,'right row 3');assert.equal(role145(marthaChild,'mother'),role145(marthaEarlier,'mother'));assert(!ix.roleRows.get(marthaEarlier.id).some(o=>o.role==='father'));
console.log('1874–1875: 79 local births, 16 death annotations, source-cited language circular, marriage/life-event continuity and separate unacknowledged father contexts.');

const v236Rows=rows6360.filter(r=>Number(r.page_locator.split(' ')[1])>=8879&&Number(r.page_locator.split(' ')[1])<=8885);assert.equal(v236Rows.length,68);
const v236Events=events6360.filter(e=>v236Rows.some(r=>r.id===e.source_record_id));assert.equal(v236Events.filter(e=>e.event_type==='birth').length,65);assert.equal(v236Events.filter(e=>e.event_type==='death').length,10);
const priest1876=v236Events.find(e=>e.event_type==='parish_commentary');assert.equal(priest1876.date_precision,'contextual');assert.equal(priest1876.citation.endsWith('file-1553016'),true);assert(!ix.roleRows.has(priest1876.id));
const commission1876=v236Events.find(e=>e.event_type==='land_commission');assert.equal(commission1876.date_normalized,'1876-07-06');assert.equal(commission1876.citation.endsWith('file-1553023'),true);assert.equal(ix.roleRows.get(commission1876.id).length,11);assert.equal(new Set(ix.roleRows.get(commission1876.id).map(o=>o.person_id)).size,11);assert.equal(commission1876.house_number_original,null);
const loan1855=v236Events.find(e=>e.event_type==='reported_loan'), sale1875=v236Events.find(e=>e.event_type==='reported_estate_sale');assert.equal(loan1855.date_normalized,'1855');assert.equal(sale1875.date_normalized,'1875');assert.equal(loan1855.date_precision,'year');assert.equal(sale1875.date_precision,'year');assert(loan1855.citation.endsWith('file-1552970'));assert(sale1875.citation.endsWith('file-1552970'));assert.equal(role145(loan1855,'reported_borrower'),role145(sale1875,'estate_purchaser'));assert.notEqual(role145(loan1855,'reported_lender'),role145(loan1855,'reported_borrower'));assert.equal(loan1855.house_number_original,null);assert.equal(sale1875.house_number_original,null);
const twins1876=[b6360(8881,'left row 2a'),b6360(8881,'left row 2b')];assert.notEqual(role145(twins1876[0],'child'),role145(twins1876[1],'child'));assert.equal(v236Events.filter(e=>e.event_type==='death'&&e.source_record_id===twins1876[0].source_record_id).length,1);assert.equal(v236Events.filter(e=>e.event_type==='death'&&e.source_record_id===twins1876[1].source_record_id).length,0);
console.log('1876 original birth section plus start of 1877: 65 births, language commentary, land commission and separately attributed historical loan and estate sale.');
const michael1876By59=b6360(8880,'left row 5');assert.equal(michael1876By59.date_normalized,'1876-02-20');assert.equal(michael1876By59.house_number_original,'59');assert.equal(parent1893(michael1876By59,'paternal_grandfather_reference'),'5df8f4cf-ab3f-556d-9a6e-1228e8333918');assert.equal(role145(michael1876By59,'father'),role145(b6360(8819,'right row 5'),'father'));assert.equal(role145(michael1876By59,'mother'),role145(b6360(8819,'right row 5'),'mother'));

const v237Rows=rows6360.filter(r=>[8886,8887,8888,8889,8890,8892,8894].includes(Number(r.page_locator.split(' ')[1])));assert.equal(v237Rows.length,65);assert(!rows6360.some(r=>['Image 8891','Image 8893','Image 8895'].includes(r.page_locator)));
const v237Events=events6360.filter(e=>v237Rows.some(r=>r.id===e.source_record_id));assert.equal(v237Events.filter(e=>e.event_type==='birth').length,63);assert.equal(v237Events.filter(e=>e.event_type==='baptism').length,61);assert.equal(v237Events.filter(e=>e.event_type==='death').length,12);
for(const b of [b6360(8888,'right row 5'),b6360(8889,'left row 5')]){assert.equal(ix.records.get(b.source_record_id).record_type,'stillbirth');assert(!v237Events.some(e=>e.source_record_id===b.source_record_id&&e.event_type==='baptism'));assert(!ix.roleRows.get(b.id).some(o=>['godfather','godmother','baptizing_priest'].includes(o.role)));}
const alexander1877=b6360(8888,'right row 1'),ack1877=v237Events.find(e=>e.source_record_id===alexander1877.source_record_id&&e.event_type==='paternity_acknowledgment');assert(ack1877);assert.equal(ack1877.date_normalized,null);assert(!ix.roleRows.get(alexander1877.id).some(o=>o.role==='father'));assert.equal(ix.roleRows.get(ack1877.id).find(o=>o.role==='father').source_script,'Cyrl');assert.equal(ix.roleRows.get(ack1877.id).filter(o=>o.role==='paternity_acknowledgment_witness').length,2);
const cyprian1877=b6360(8890,'left row 6'),leg1877=v237Events.find(e=>e.source_record_id===cyprian1877.source_record_id&&e.event_type==='legitimation');assert(leg1877);assert.equal(leg1877.date_normalized,null);assert(!ix.roleRows.get(cyprian1877.id).some(o=>o.role==='father'));assert(role145(leg1877,'father'));assert.equal(cyprian1877.house_number_original,'172');
const lewicki1877=b6360(8892,'right row 1');assert.equal(lewicki1877.date_normalized,'1877-11-08');assert.equal(lewicki1877.house_number_original,'94');const signed1877=v237Rows.find(r=>r.record_type==='parallel_baptism_attestation');assert(signed1877);assert(signed1877.citation.endsWith('file-1552951'));assert(d.record_equivalence.some(r=>r.comparison_record_id===signed1877.id&&r.original_record_id===lewicki1877.source_record_id));assert(!v237Events.some(e=>e.source_record_id===signed1877.id));assert.equal(v237Events.filter(e=>e.source_record_id===lewicki1877.source_record_id&&e.event_type==='baptism').length,1);
const inspection1877=v237Events.find(e=>e.event_type==='parish_register_inspection');assert.equal(inspection1877.date_normalized,'1877-07-03');assert.equal(inspection1877.house_number_original,null);const voter1873=d.events.find(e=>e.event_type==='landholding_voter_roll'&&e.date_normalized==='1873-09-26');assert(voter1873);assert(voter1873.citation.endsWith('#page=7'));assert.equal(voter1873.house_number_original,null);assert(ix.roleRows.get(voter1873.id).some(o=>o.name_as_written.includes('Brückman')));
const h45dec1877=b6360(8894,'left row 3');assert.equal(h45dec1877.date_normalized,'1877-12-17');assert.equal(role145(h45dec1877,'father'),role145(b6360(8854,'right row 2'),'father'));const h276god=b6360(8887,'right row 2'),h276Bap=v237Events.find(e=>e.source_record_id===h276god.source_record_id&&e.event_type==='baptism');assert.equal(role145(h276Bap,'godmother'),role145(michael1876By59,'mother'));
console.log('1877 and early 1878: 63 births including two distinct unnamed stillbirths, 12 death dates, undated acknowledgment and legitimation, parallel signed baptism proof, deanery inspection and independent landholding voter roll.');

const v238Rows=rows6360.filter(r=>Number(r.page_locator.split(' ')[1])>=8896&&Number(r.page_locator.split(' ')[1])<=8907);assert.equal(v238Rows.length,115);assert(!rows6360.some(r=>r.page_locator==='Image 8899'));
const v238Events=events6360.filter(e=>v238Rows.some(r=>r.id===e.source_record_id));assert.equal(v238Events.filter(e=>e.event_type==='birth').length,114);assert.equal(v238Events.filter(e=>e.event_type==='baptism').length,113);assert.equal(v238Events.filter(e=>e.event_type==='death').length,24);
const still1878=b6360(8898,'left row 4');assert.equal(ix.records.get(still1878.source_record_id).record_type,'stillbirth');assert(!v238Events.some(e=>e.source_record_id===still1878.source_record_id&&e.event_type==='baptism'));
const inspect1880=v238Events.find(e=>e.event_type==='parish_register_inspection');assert.equal(inspect1880.date_normalized,'1880-02-09');assert.equal(inspect1880.house_number_original,null);assert(inspect1880.citation.endsWith('file-1553021'));
for(const [img,row,alias,norm] of [[8900,'right row 2','Christina','Photinia'],[8898,'right row 1','Aksina','Acilina']]){
 const b=b6360(img,row),p=d.people.find(p=>p.id===role145(b,'child'));assert(p.names.some(n=>n.name===alias&&n.kind==='other_alias'&&n.verification==='observed'));assert(p.names.some(n=>n.name===norm&&n.kind==='as_written'));assert(p.names.some(n=>n.kind==='canonical_ukrainian'&&n.name.includes(' ')));
}
const elias1879=b6360(8904,'left row 2');assert.equal(elias1879.house_number_original,'46');assert.equal(elias1879.date_normalized,'1879-07-20');assert.equal(role145(elias1879,'father'),role145(b6360(8835,'right row 6'),'father'));
const m106a=b6360(8903,'left row 4'),m106b=b6360(8904,'right row 6');assert.equal(m106a.house_number_original,'106');assert.equal(m106b.house_number_original,'106');assert.notEqual(role145(m106a,'child'),role145(m106b,'child'));assert(!ix.roleRows.get(m106b.id).some(o=>o.role==='father'));
for(const [img,a,b] of [[8902,'right row 2a','right row 2b'],[8905,'left row 3a','left row 3b']]){const x=b6360(img,a),y=b6360(img,b);assert.notEqual(role145(x,'child'),role145(y,'child'));assert.equal(role145(x,'father'),role145(y,'father'));assert.equal(role145(x,'mother'),role145(y,'mother'));assert.equal(v238Events.filter(e=>e.event_type==='death'&&e.source_record_id===x.source_record_id).length,1);assert.equal(v238Events.filter(e=>e.event_type==='death'&&e.source_record_id===y.source_record_id).length,0);}
console.log('1878–1879 and start of 1880: 114 birth rows, one stillbirth, 24 death annotations, source-known alternate names, inspection and distinct twins/household identities.');

const v239Rows=rows6360.filter(r=>Number(r.page_locator.split(' ')[1])>=8908&&Number(r.page_locator.split(' ')[1])<=8915);assert.equal(v239Rows.length,82);
const v239Events=events6360.filter(e=>v239Rows.some(r=>r.id===e.source_record_id));assert.equal(v239Events.filter(e=>e.event_type==='birth').length,82);assert.equal(v239Events.filter(e=>e.event_type==='baptism').length,81);assert.equal(v239Events.filter(e=>e.event_type==='death').length,30);
const still1881=b6360(8912,'right row 5');assert.equal(ix.records.get(still1881.source_record_id).record_type,'stillbirth');assert(!v239Events.some(e=>e.source_record_id===still1881.source_record_id&&e.event_type==='baptism'));
const paulus1881=b6360(8915,'left row 1'),emigrant1881=v239Events.find(e=>e.event_type==='emigration');assert(emigrant1881);assert.equal(emigrant1881.source_record_id,paulus1881.source_record_id);assert.equal(emigrant1881.date_original,'ausgewandert');assert.equal(emigrant1881.date_normalized,null);assert.equal(emigrant1881.locality_normalized,null);assert.equal(emigrant1881.house_number_original,null);assert.equal(role145(emigrant1881,'emigrant'),role145(paulus1881,'child'));assert(ix.profile(role145(paulus1881,'child')).timeline.some(e=>e.id===emigrant1881.id));
const basil1880=b6360(8911,'left row 1');assert.equal(basil1880.date_normalized,'1880-12-30');assert.equal(basil1880.house_number_original,'59');assert.equal(role145(basil1880,'child'),'9ca3b5fa-9815-514e-8aee-70e5963b6824');assert.equal(role145(basil1880,'father'),role145(michael1876By59,'father'));assert.equal(role145(basil1880,'mother'),role145(michael1876By59,'mother'));assert.equal(v239Events.find(e=>e.event_type==='baptism'&&e.source_record_id===basil1880.source_record_id).date_normalized,'1880-12-31');
const v239corrected=b6360(8910,'right row 3');assert.equal(v239corrected.house_number_original,'203');assert(d.fields.some(f=>f.record_id===v239corrected.source_record_id&&f.field_key==='crossed_out_house_number'&&f.value_as_written==='73'));assert(!d.house_observations.some(h=>h.event_id===v239corrected.id&&h.number_literal==='73'));
const voter1872=d.events.find(e=>e.event_type==='landholding_voter_roll'&&e.date_normalized==='1872-08-28');assert(voter1872);assert(voter1872.citation.endsWith('#page=4'));assert.equal(voter1872.house_number_original,null);assert(ix.roleRows.get(voter1872.id).some(o=>o.name_as_written==='Brückmann Katarzyna, bar.'));assert.notEqual(role145(voter1872,'landholding_voter'),role145(voter1873,'landholding_voter'));
console.log('1880–1881 and opening 1882: 82 births, 30 dates of death, same-person undated emigration, Basilius Baran original birth, canceled house designation and separate 1872 electoral source.');

const v240Rows=rows6360.filter(r=>Number(r.page_locator.split(' ')[1])>=8916&&Number(r.page_locator.split(' ')[1])<=8926);assert.equal(v240Rows.length,120);
const v240Events=events6360.filter(e=>v240Rows.some(r=>r.id===e.source_record_id));for(const [type,count] of [['birth',120],['baptism',120],['death',50],['confirmation',1],['emigration',2]])assert.equal(v240Events.filter(e=>e.event_type===type).length,count);
const vienna=b6360(8918,'right row 5'),viennaBap=v227Bapt(vienna);assert.equal(vienna.date_normalized,'1877-06-14');assert.equal(vienna.locality_normalized,'Vienna');assert.equal(vienna.house_number_original,null);assert(!d.house_observations.some(h=>h.event_id===vienna.id));assert.equal(viennaBap.date_normalized,'1882-08-18');assert.equal(viennaBap.locality_normalized,'Voloshcha');assert.equal(viennaBap.house_number_original,'69');assert.equal(d.house_observations.filter(h=>h.event_id===viennaBap.id).length,1);assert.equal(ix.roleRows.get(viennaBap.id).filter(o=>o.role==='baptism_named_attendant').length,2);assert(!ix.roleRows.get(viennaBap.id).some(o=>['godfather','godmother'].includes(o.role)));
const signed1882=b6360(8919,'loose signed attestation');assert.equal(ix.records.get(signed1882.source_record_id).record_type,'signed_birth_baptism_attestation');const confirmation1882=v240Events.find(e=>e.event_type==='confirmation');assert.equal(confirmation1882.date_normalized,'1882-09-04');assert.equal(role145(confirmation1882,'confirmed'),role145(signed1882,'child'));assert.equal(v240Events.filter(e=>e.source_record_id===signed1882.source_record_id).length,3);
const twoGodfathers=v227Bapt(b6360(8921,'right row 5'));assert.equal(ix.roleRows.get(twoGodfathers.id).filter(o=>o.role==='godfather').length,2);assert.equal(new Set(ix.roleRows.get(twoGodfathers.id).filter(o=>o.role==='godfather').map(o=>o.person_id)).size,2);
const apollonia1883=b6360(8924,'left row 4');for(const [i,r] of [[8925,'left row 3'],[8926,'right row 4']]){const bap=v227Bapt(b6360(i,r));assert.equal(role145(bap,'godmother'),role145(apollonia1883,'mother'));assert.equal(role145(bap,'sponsor_spouse_reference'),role145(apollonia1883,'father'));}
const widow1883=b6360(8926,'left row 1'),prior1883=b6360(8906,'left row 5');assert(!role145(widow1883,'father'));assert.equal(role145(widow1883,'mother'),role145(prior1883,'mother'));assert.equal(role145(widow1883,'mother_former_spouse_reference'),role145(prior1883,'father'));
for(const [i,a,j,b] of [[8923,'left row 2',8916,'left row 1'],[8923,'left row 3',8909,'left row 3']]){const x=b6360(i,a),y=b6360(j,b);assert.notEqual(role145(x,'child'),role145(y,'child'));assert.equal(role145(x,'mother'),role145(y,'mother'));assert.equal(role145(x,'father'),role145(y,'father'));}
console.log('1882–1883 and opening 1884: 120 local-register accounts, 50 death dates, separate Vienna birth/local baptism, signed confirmation, two male sponsors, two emigrations, children distinct, widowed mother and documented godparent network.');

const agadRef='AGAD 1/298/0/-/88 — Voloshcha 1881 certified register';const agadRows=d.records.filter(r=>r.archive_ref===agadRef);assert.equal(agadRows.length,92);const agadEvents=d.events.filter(e=>e.archive_ref===agadRef);assert.equal(agadRows.filter(r=>r.record_type==='birth_copy').length,42);assert.equal(agadRows.filter(r=>r.record_type==='death_copy_comparison').length,12);assert.equal(agadEvents.filter(e=>e.event_type==='death').length,20);assert.equal(agadEvents.filter(e=>e.event_type==='burial').length,32);assert.equal(agadEvents.filter(e=>e.event_type==='marriage').length,18);assert(!agadEvents.some(e=>['birth','baptism'].includes(e.event_type)));
const agadRow=(p,r)=>agadRows.find(a=>a.page_locator.startsWith('Page '+p+',')&&a.row_locator===String(r));const agadEvent=(p,r,kind)=>agadEvents.find(e=>e.source_record_id===agadRow(p,r).id&&e.event_type===kind);
for(const r of agadRows.filter(r=>r.record_type==='birth_copy')){assert(d.record_equivalence.some(q=>q.comparison_record_id===r.id));}
const copyDate1881=b6360(8911,'left row 4');assert.equal(copyDate1881.date_normalized,'1881-01-14');assert(d.fields.some(f=>f.record_id===copyDate1881.source_record_id&&f.field_key==='agad_1881_birth_date'&&f.value_normalized==='1881-01-13'));
const copyHouse1881=b6360(8912,'right row 1');assert.equal(copyHouse1881.house_number_original,'113');assert(d.house_observations.some(h=>h.event_id===copyHouse1881.id&&h.number_literal==='115'&&h.record_id===agadRow(61,2).id));
const j1881=agadEvent(67,3,'death'),jb1881=agadEvent(67,3,'burial');assert.equal(j1881.date_normalized,'1881-01-16');assert.equal(jb1881.date_normalized,'1881-01-18');assert.equal(role145(j1881,'deceased'),role145(prior1883,'father'));assert.equal(role145(jb1881,'deceased'),role145(j1881,'deceased'));const jged=gedcom(d,role145(j1881,'deceased'));assert(jged.includes('1 BURI\n2 DATE 18 JAN 1881'));assert(jged.includes('1 DEAT\n2 DATE 16 JAN 1881'));
const spodarDeath=agadEvent(68,2,'death'),spodarMarriage=agadEvent(72,2,'marriage');assert.equal(role145(spodarDeath,'spouse'),role145(spodarMarriage,'groom'));assert.equal(role145(spodarDeath,'deceased'),role145(b6360(8902,'left row 6'),'mother'));assert.equal(spodarMarriage.date_normalized,'1881-06-14');assert.equal(d.redirects['2d03b208-f484-59df-813c-6786a85a56cc'],'67f6132b-ea9a-5222-bfcd-09cbdc197fc6');assert.equal(d.redirects['7869d171-1334-5938-b939-fcfe36c5a439'],'15253bc4-a437-5eb6-8ac8-d3aac4abaf93');assert.equal(d.redirects['e9d32360-e7ed-5021-9a5b-8e0ce30e2ba5'],'cfae4428-08b4-5fba-a650-63fe76964e37');
const mekDeath=agadEvent(68,14,'death'),mekMarriage=agadEvent(71,2,'marriage');assert.equal(role145(mekDeath,'deceased'),role145(mekMarriage,'groom'));assert.equal(role145(mekMarriage,'bride'),role145(b6360(8924,'left row 6'),'mother'));assert.equal(role145(mekDeath,'deceased'),role145(b6360(8924,'left row 6'),'mother_former_spouse_reference'));
const disp=agadEvent(73,3,'marriage'),matykDeath=agadEvent(69,1,'death');assert.equal(role145(disp,'bride_prior_spouse_reference'),role145(matykDeath,'deceased'));assert(d.relationships.some(x=>x.record_id===disp.source_record_id&&x.predicate==='documented_kinship_to'&&x.status==='observed'));assert(ix.records.get(disp.source_record_id).fields.some(f=>f.field_key==='kinship_degree_as_written'&&f.value_normalized==='third equal degree'));
console.log('Recovered AGAD 1881 annual register: 42 birth comparisons, 32 deaths with 12 matching prior annotations, distinct burials, 18 locally connected marriages, widows, deterministically linked families and explicit kinship dispensation.');
const v242Rows=rows6360.filter(r=>Number(r.page_locator.split(' ')[1])>=8927&&Number(r.page_locator.split(' ')[1])<=8936);assert.equal(v242Rows.length,109);
const v242Events=events6360.filter(e=>v242Rows.some(r=>r.id===e.source_record_id));for(const [kind,count] of [['birth',109],['baptism',108],['death',47],['legitimation',1],['emigration',1]])assert.equal(v242Events.filter(e=>e.event_type===kind).length,count);
const emergency1884=b6360(8928,'loose signed emergency baptism'),emergencyBap=v227Bapt(emergency1884);assert.equal(emergency1884.date_normalized,null);assert.equal(emergency1884.house_number_original,'7');assert.equal(emergency1884.locality_normalized,'Voloshcha');assert.equal(emergencyBap.date_normalized,'1884-07-19');assert.equal(emergencyBap.locality_normalized,null);assert.equal(ix.records.get(emergency1884.source_record_id).record_type,'signed_birth_baptism_attestation');
const miron1885=b6360(8931,'right row 4'),mironLeg=v242Events.find(e=>e.source_record_id===miron1885.source_record_id&&e.event_type==='legitimation');assert(mironLeg);assert.equal(mironLeg.date_normalized,'1889-02-24');assert.equal(mironLeg.locality_normalized,null);assert(!role145(miron1885,'father'));assert(!role145(miron1885,'paternal_grandfather_reference'));assert(role145(mironLeg,'father'));assert(role145(mironLeg,'paternal_grandfather_reference'));assert.equal(role145(mironLeg,'child'),role145(miron1885,'child'));assert.equal(v242Events.find(e=>e.event_type==='emigration').date_normalized,null);
const still1884=b6360(8931,'right row 2');assert.equal(ix.records.get(still1884.source_record_id).record_type,'stillbirth');assert(!v242Events.some(e=>e.source_record_id===still1884.source_record_id&&e.event_type==='baptism'));
const emilianus1884=b6360(8930,'left row 4');assert.notEqual(role145(emilianus1884,'child'),role145(apollonia1883,'child'));assert.equal(role145(emilianus1884,'father'),role145(apollonia1883,'father'));assert.equal(role145(emilianus1884,'mother'),role145(apollonia1883,'mother'));
const roman1884=b6360(8931,'left row 3'),romanWedding=agadEvent(71,5,'marriage');assert.equal(role145(roman1884,'father'),role145(romanWedding,'groom'));assert.equal(role145(roman1884,'mother'),role145(romanWedding,'bride'));
const spodar1885=b6360(8933,'right row 1');assert.equal(role145(spodar1885,'father'),role145(spodarMarriage,'groom'));assert.equal(role145(spodar1885,'mother'),role145(spodarMarriage,'bride'));assert.notEqual(role145(b6360(8925,'left row 1'),'maternal_grandmother_reference'),role145(spodar1885,'maternal_grandmother_reference'));
const lewMatyk1885=b6360(8934,'left row 5');assert.equal(role145(lewMatyk1885,'paternal_grandfather_reference'),role145(disp,'groom_father_reference'));assert.equal(role145(lewMatyk1885,'maternal_grandfather_reference'),role145(disp,'bride_prior_spouse_reference'));assert.equal(role145(lewMatyk1885,'maternal_grandmother_reference'),role145(disp,'bride'));
const widow1885=b6360(8935,'right row 1');assert(!role145(widow1885,'father'));assert.equal(role145(widow1885,'mother'),role145(widow1883,'mother'));assert.equal(role145(widow1885,'mother_former_spouse_reference'),role145(prior1883,'father'));assert.equal(role145(widow1885,'maternal_grandmother_reference'),role145(prior1883,'maternal_grandmother_reference'));
assert.notEqual(role145(b6360(8931,'left row 5'),'mother'),role145(b6360(8920,'right row 3'),'mother'));assert.notEqual(role145(b6360(8932,'right row 2'),'mother'),role145(b6360(8917,'right row 3'),'mother'));
console.log('1884–1886: 109 birth accounts, original emergency baptism letter, dated legitimation, explicit widow genealogy, sibling parent roles, AGAD marriage bridges, distinct wives and conflicting names retained.');
const michaelLew1884=b6360(8927,'left row 1'),michaelLewDeath=d.events.find(e=>e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha deaths 1888–1899'&&ix.records.get(e.source_record_id).page_locator==='Image 4720'&&e.row_locator==='left row 5'&&e.event_type==='death');
assert.equal(michaelLewDeath.date_normalized,'1889-08-03');assert.equal(role145(michaelLew1884,'child'),role145(michaelLewDeath,'deceased'));assert.equal(role145(michaelLew1884,'father'),role145(michaelLewDeath,'father'));
const michaelI1885=b6360(8935,'left row 4'),michaelIDeath=d.events.find(e=>e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha deaths 1888–1899'&&ix.records.get(e.source_record_id).page_locator==='Image 4709'&&e.row_locator==='right row 11'&&e.event_type==='death');
assert.equal(michaelIDeath.date_normalized,'1888-05-10');assert.equal(v242Events.find(e=>e.source_record_id===michaelI1885.source_record_id&&e.event_type==='death').date_normalized,'1888-06-10');assert.equal(role145(michaelI1885,'child'),role145(michaelIDeath,'deceased'));assert.equal(role145(michaelI1885,'father'),role145(michaelIDeath,'father'));
const v243Rows=rows6360.filter(r=>Number(r.page_locator.split(' ')[1])>=8937&&Number(r.page_locator.split(' ')[1])<=8947);assert.equal(v243Rows.length,99);assert(!v243Rows.some(r=>['Image 8942','Image 8944'].includes(r.page_locator)));
const v243Events=events6360.filter(e=>v243Rows.some(r=>r.id===e.source_record_id));for(const [kind,count] of [['birth',96],['baptism',96],['death',33],['emigration',1],['legitimation',1],['marriage',1],['parish_register_inspection',1],['paternity_acknowledgment',1]])assert.equal(v243Events.filter(e=>e.event_type===kind).length,count);
const andreas1887=b6360(8943,'loose signed legitimation attestation'),andreasBap=v227Bapt(andreas1887),andreasAck=v243Events.find(e=>e.source_record_id===andreas1887.source_record_id&&e.event_type==='paternity_acknowledgment'),andreasLeg=v243Events.find(e=>e.source_record_id===andreas1887.source_record_id&&e.event_type==='legitimation'),andreasMarriage=v243Events.find(e=>e.source_record_id===andreas1887.source_record_id&&e.event_type==='marriage');
assert.equal(andreas1887.date_normalized,'1887-05-01');assert.equal(andreasBap.date_normalized,'1887-05-01');assert.equal(andreas1887.house_number_original,null);assert(!role145(andreas1887,'father'));assert(!role145(andreasBap,'father'));assert.equal(andreasAck.date_normalized,'1896-11-16');assert.equal(andreasAck.house_number_original,'65');assert(role145(andreasAck,'father'));assert.equal(role145(andreasAck,'child'),role145(andreas1887,'child'));assert.equal(andreasLeg.date_normalized,'1890-11-09');assert.equal(andreasMarriage.date_normalized,'1890-11-09');assert.equal(andreasLeg.locality_normalized,null);assert.equal(andreasMarriage.locality_normalized,null);assert.equal(v243Events.find(e=>e.event_type==='parish_register_inspection').date_normalized,'1887-01-21');
const macrina1887=b6360(8938,'left row 2'),anna1886=b6360(8936,'left row 2');assert.equal(role145(macrina1887,'maternal_grandfather_reference'),role145(anna1886,'paternal_grandfather_reference'));assert.equal(role145(macrina1887,'maternal_grandmother_reference'),role145(anna1886,'paternal_grandmother_reference'));
const abraham1887=b6360(8941,'left row 5');assert.equal(role145(abraham1887,'maternal_grandfather_reference'),role145(spodar1885,'maternal_grandfather_reference'));assert.equal(role145(abraham1887,'maternal_grandmother_reference'),role145(spodar1885,'maternal_grandmother_reference'));assert.notEqual(role145(abraham1887,'mother'),role145(spodar1885,'mother'));
const pawluch1887=b6360(8946,'left row 3'),pawluch1885=b6360(8932,'right row 2');assert.equal(role145(pawluch1887,'father'),role145(pawluch1885,'father'));assert.equal(role145(pawluch1887,'mother'),role145(pawluch1885,'mother'));assert.notEqual(role145(pawluch1887,'maternal_grandmother_reference'),role145(pawluch1885,'maternal_grandmother_reference'));assert.notEqual(role145(pawluch1887,'paternal_grandmother_reference'),role145(pawluch1885,'paternal_grandmother_reference'));
console.log('1886–1887: 96 original birth entries, 33 separate dated deaths and one corroborating original annotation, separate marriage, legitimation and paternity acknowledgment, independently corroborated sibling families, conflicting grandmother names retained.');
for(const [bi,br,di,dr,day] of [[8940,'right row 1',4743,'right row 13','1896-03-16'],[8943,'left row 5',4720,'left row 9','1889-09-14'],[8943,'left row 6',4719,'right row 1','1889-01-04'],[8946,'right row 2',4710,'left row 7','1888-12-15']]){
 const b=b6360(bi,br),death=d.events.find(e=>e.archive_ref==='TsDIAL 201/4a/956 — Voloshcha deaths 1888–1899'&&ix.records.get(e.source_record_id).page_locator==='Image '+di&&e.row_locator===dr&&e.event_type==='death');assert.equal(death.date_normalized,day);assert.equal(v243Events.find(e=>e.source_record_id===b.source_record_id&&e.event_type==='death').date_normalized,day);assert.equal(role145(b,'child'),role145(death,'deceased'));assert.equal(role145(b,'father'),role145(death,'father'));
}
const v244rows=rows6360.filter(r=>Number(r.page_locator.split(' ')[1])>=8948&&Number(r.page_locator.split(' ')[1])<=8959&&r.record_type!=='birth_and_baptism');assert.equal(v244rows.length,161);assert(!v244rows.some(r=>['Image 8956','Image 8958'].includes(r.page_locator)));
const v244birth=v244rows.filter(r=>r.record_type==='birth_parallel'),v244death=v244rows.filter(r=>r.record_type==='death_parallel'),v244deathNew=v244rows.filter(r=>r.record_type==='death_annotation');assert.equal(v244birth.length,110);assert.equal(v244death.length,22);assert.equal(v244deathNew.length,28);
const v244allEquiv=d.record_equivalence.filter(e=>v244rows.some(r=>r.id===e.comparison_record_id));assert.equal(v244allEquiv.length,133);assert.equal(new Set(v244allEquiv.map(e=>e.original_record_id)).size,133);
assert.equal(events6360.filter(e=>v244rows.some(r=>r.id===e.source_record_id)&&e.event_type==='birth').length,0);assert.equal(events6360.filter(e=>v244rows.some(r=>r.id===e.source_record_id)&&e.event_type==='death').length,27);
const v244Orig=(i,row)=>v244rows.find(r=>r.page_locator==='Image '+i&&r.row_locator===row);const v244BirthEvent=(i,row)=>{const orig=v244Orig(i,row),eq=v244allEquiv.find(q=>q.comparison_record_id===orig.id);assert(eq);return d.events.find(e=>e.source_record_id===eq.original_record_id&&e.event_type==='birth');};
const v244Date=(i,row)=>v244allEquiv.find(e=>e.comparison_record_id===v244Orig(i,row+' death annotation').id);for(const [i,row,date] of [[8949,'right row 1','1889-02-03'],[8950,'left row 6','1889-10-05'],[8951,'left row 2','1888-12-09'],[8951,'left row 3','1889-11-21'],[8954,'right row 4','1889-04-18']]){ const b=v244BirthEvent(i,row),q=v244Date(i,row);assert(q);const e=d.events.find(e=>e.source_record_id===q.original_record_id&&e.event_type==='death');assert.equal(e.date_normalized,date);assert.equal(role145(b,'child'),role145(e,'deceased'));const parent=role145(b,'father')?'father':'mother';assert.equal(role145(b,parent),role145(e,parent));}
const v244UnclearDeath=v244Orig(8948,'left row 3 death annotation'),v244UnclearE=events6360.find(e=>e.source_record_id===v244UnclearDeath.id&&e.event_type==='death');assert(v244UnclearDeath.notes.includes('identity remains unresolved'));assert.equal(v244UnclearE.date_normalized,'1889-03-04');assert.equal(v244UnclearE.house_number_original,null);assert.equal(v244UnclearE.locality_normalized,null);assert.equal(role145(v244UnclearE,'deceased'),role145(v244BirthEvent(8948,'left row 3'),'child'));
const v244Baby=v244Orig(8948,'right row 4');assert(v244Baby.notes.includes('seven weeks after death'));assert(v244Baby.exact_transcription.includes('Krosno'));assert.equal(v244BirthEvent(8948,'right row 4').date_normalized,'1888-02-11');
const v244OtherHouse=v244Orig(8957,'right row 4');assert(v244OtherHouse.exact_transcription.includes('house: 126'));assert.equal(v244BirthEvent(8957,'right row 4').house_number_original,'26');assert(d.house_observations.some(o=>o.record_id===v244OtherHouse.id&&o.number_literal==='126'));
for(const [i,row,no] of [[8949,'right row 5','10'],[8950,'left row 1','380'],[8951,'right row 4','315']]){const r=v244Orig(i,row);assert(d.fields.some(f=>f.record_id===r.id&&f.field_key==='later_house_annotation'&&f.value_as_written===no));}
console.log('1888–1889: all 110 original birth comparisons, 50 dated death annotations, matched children and parent contexts, distinct ambiguous identity, and alternative houses preserved.');

const v245Rows=rows6360.filter(r=>Number(r.page_locator.split(' ')[1])>=8959&&Number(r.page_locator.split(' ')[1])<=8963&&r.record_type==='birth_and_baptism');assert.equal(v245Rows.length,56);
const v245Events=events6360.filter(e=>v245Rows.some(r=>r.id===e.source_record_id));assert.equal(v245Events.filter(e=>e.event_type==='birth').length,56);assert.equal(v245Events.filter(e=>e.event_type==='death').length,21);
const basil1890=b6360(8960,'left row 6');const theo1893=d.events.find(e=>e.archive_ref==='TsDIAL 201/4a/7709 — Voloshcha original births'&&e.event_type==='birth'&&e.date_normalized==='1893-03-15'&&e.house_number_original==='59');assert(theo1893);assert.equal(basil1890.date_normalized,'1890-03-12');for(const role of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(basil1890,role),role145(theo1893,role));assert.notEqual(role145(basil1890,'child'),role145(theo1893,'child'));
const irina1890=b6360(8959,'right row 5'),irina1888=v244BirthEvent(8952,'right row 2');assert.equal(irina1888.date_normalized,'1888-10-26');assert.equal(irina1890.date_normalized,'1890-01-28');assert.notEqual(role145(irina1890,'child'),role145(irina1888,'child'));assert.equal(role145(irina1890,'father'),role145(irina1888,'father'));assert.equal(role145(irina1890,'mother'),role145(irina1888,'mother'));assert.equal(d.fields.filter(f=>f.field_key==='death_annotation_conflict'&&['866d0cc8-0fb2-561e-90c2-723c9c0f945d','ab307d1e-ab2e-5430-864f-3d6bd1149edc'].includes(f.record_id)).length,2);
const nic1890=b6360(8961,'right row 6');assert.equal(nic1890.date_normalized,'1890-07-20');const nicEarlier=d.events.find(e=>e.event_type==='birth'&&e.house_number_original==='113'&&e.date_normalized<'1890-01-01'&&role145(e,'father')===role145(nic1890,'father')&&role145(e,'mother')===role145(nic1890,'mother'));assert(nicEarlier);assert.notEqual(role145(nic1890,'child'),role145(nicEarlier,'child'));
console.log('1890: 56 complete primary birth entries, dated annotations, corroborated families, and ambiguous identical annotation retained without sibling merge.');

const v246Rows=rows6360.filter(r=>Number(r.page_locator.split(' ')[1])>=8964&&Number(r.page_locator.split(' ')[1])<=8970);assert.equal(v246Rows.length,89);
assert.equal(v246Rows.filter(r=>r.record_type==='birth_parallel').length,61);assert.equal(v246Rows.filter(r=>r.record_type==='death_parallel').length,7);assert.equal(v246Rows.filter(r=>r.record_type==='death_annotation').length,11);assert.equal(v246Rows.filter(r=>r.record_type==='parish_commentary').length,8);
const v246Events=events6360.filter(e=>v246Rows.some(r=>r.id===e.source_record_id));assert.equal(v246Events.length,22);assert.equal(v246Events.filter(e=>e.event_type==='birth').length,0);
const v246Orig=(i,row)=>v246Rows.find(r=>r.page_locator==='Image '+i&&r.row_locator===row);const v246Copy=(i,row)=>{const t=v246Orig(i,row);assert(t);return d.record_equivalence.find(q=>q.comparison_record_id===t.id).original_record_id;};const v246Birth=(i,row)=>d.events.find(e=>e.source_record_id===v246Copy(i,row)&&e.event_type==='birth');
const p1891=v246Orig(8968,'right row 4');assert(p1891.exact_transcription.includes('sex: F'));assert(d.fields.some(f=>f.record_id===v246Copy(8968,'right row 4')&&f.field_key==='sex'&&f.value_as_written==='M'));assert(d.fields.some(f=>f.record_id===v246Copy(8968,'right row 4')&&f.field_key==='original_sex'&&f.value_normalized==='F'));
const c1891=v246Birth(8968,'left row 2');assert.equal(c1891.house_number_original,'338');assert(d.house_observations.some(h=>h.event_id===c1891.id&&h.number_literal==='336'));
const cosma91=v246Birth(8965,'left row 2');assert(!role145(cosma91,'father'));const legit91=v246Events.find(e=>e.event_type==='legitimation'),ack91=v246Events.find(e=>e.event_type==='paternity_acknowledgment');assert.equal(legit91.date_normalized,'1892-05-31');assert.equal(ack91.date_normalized,null);assert.equal(role145(cosma91,'child'),role145(ack91,'child'));assert(role145(ack91,'father'));assert.equal(ack91.house_number_original,null);
const storms=v246Events.find(e=>e.date_normalized==='1877-02-12');assert(storms);assert(ix.records.get(storms.source_record_id).notes.includes('36 cows'));assert(role145(storms,'estate_owner'));assert(v246Events.some(e=>e.date_normalized==='1872-05-31'&&ix.records.get(e.source_record_id).notes.includes('railway construction')));assert(v246Events.some(e=>e.date_normalized==='1861-03-10'&&e.event_type==='parish_register_inspection'));
const feuronia91=v246Birth(8966,'left row 4'),alexius88=v244BirthEvent(8949,'right row 5');assert.equal(role145(feuronia91,'father'),role145(alexius88,'father'));assert.equal(role145(feuronia91,'mother'),role145(alexius88,'mother'));assert.notEqual(role145(feuronia91,'child'),role145(alexius88,'child'));
const maria91=v246Birth(8968,'left row 5'),anna86=b6360(8940,'right row 1');assert.equal(role145(maria91,'father'),role145(anna86,'father'));assert.equal(role145(maria91,'mother'),role145(anna86,'mother'));assert.notEqual(role145(maria91,'child'),role145(anna86,'child'));
console.log('1891 final original register: 61 birth comparisons, 18 dated death annotations, qualified legitimation and acknowledgment; eight chronicle accounts and book certification.');

const sch247=d.records.filter(r=>r.archive_ref==='Voloshcha school museum 2-25 — local school council protocol 1879–1897');assert.equal(sch247.length,490);const se247=d.events.filter(e=>sch247.some(r=>r.id===e.source_record_id));assert.equal(se247.length,490);assert.equal(se247.filter(e=>e.event_type==='school_administration').length,488);assert(se247.every(e=>e.house_number_original===null));
const schEx=n=>sch247.find(r=>r.row_locator===`1879, exhibit ${n}`);const schEv=n=>se247.find(e=>e.source_record_id===schEx(n).id);
for(let n=51;n<=82;n++)assert(schEx(n));assert.equal(role145(schEv(51),'school_contribution_debtor'),role145(schEv(79),'school_contribution_debtor'));assert(schEx(79).notes.includes('15 gulden 1 kreuzer'));assert.notEqual(role145(schEv(51),'school_contribution_debtor'),role145(schEv(71),'meeting_participant'));
const badian247=role145(schEv(58),'parent_fined');assert.equal(badian247,role145(schEv(75),'parent_fined'));const sons247=ix.roleRows.get(schEv(58).id).filter(o=>o.role==='son_named').map(o=>o.person_id);assert.equal(new Set(sons247).size,3);for(const son of sons247)assert(d.relationships.some(r=>r.subject_person_id===badian247&&r.object_person_id===son&&r.predicate==='father_of'));
const cert247=se247.find(e=>e.event_type==='banns_attestation');assert(cert247);assert.equal(role145(cert247,'groom'),'4056a735-a302-5e78-9119-43d42af955e9');assert.equal(role145(cert247,'bride'),'151db507-cb1e-5b99-b957-5f6e8f73972e');assert.equal(role145(cert247,'bride_maternal_grandfather_reference'),'3319355c-fd63-5730-9e7f-09cbda4275b0');const fg247=role145(cert247,'groom_maternal_grandfather_reference');assert(d.relationships.some(r=>r.subject_person_id===fg247&&r.object_person_id==='1b89f621-8d03-5cd8-8149-fe9f069da298'&&r.predicate==='father_of'));assert(ix.records.get(cert247.source_record_id).fields.some(f=>f.field_key==='groom_birth_report'&&f.value_normalized==='1814-01-12'));assert(!se247.some(e=>e.event_type==='birth'||e.event_type==='marriage'));assert(gedcom(d,badian247).includes('school_administration'));assert(gedcom(d,'4056a735-a302-5e78-9119-43d42af955e9').includes('banns_attestation'));assert(se247.some(e=>e.event_type==='parish_commentary'&&e.date_normalized==='1852-07-02'));
for(const lang of ['en','uk','pl','ru'])assert(translations[lang].school_administration&&translations[lang].banns_attestation);
console.log('School council: all 32 surviving 1879 exhibits, three explicitly named sons, continuing school levy accounts, archival banns certificate and distinct 1852 preservation note.');

const ex248=n=>sch247.find(r=>r.row_locator===`1880, exhibit ${n}`);const ev248=n=>se247.find(e=>e.source_record_id===ex248(n).id);
for(let n=1;n<=61;n++)assert(ex248(n));assert.equal(ev248(61).date_normalized,'1880');assert.equal(ev248(61).date_precision,'year');
const owner248=role145(ev248(6),'estate_owner');assert.equal(owner248,role145(storms,'estate_owner'));assert.equal(owner248,role145(schEv(79),'school_contribution_debtor'));assert.equal(owner248,role145(ev248(9),'budget_appellant'));assert.notEqual(owner248,role145(schEv(71),'meeting_participant'));assert(ex248(6).notes.includes('15 gulden 1 kreuzer'));
assert.equal(badian247,role145(ev248(3),'parent_fined'));assert.equal(badian247,role145(ev248(8),'parent_fined'));const badian248=role145(ev248(26),'school_age_parent');assert.notEqual(badian248,badian247);const children248=ix.roleRows.get(ev248(26).id).filter(o=>o.role==='child_named').map(o=>o.person_id);assert.equal(new Set(children248).size,2);for(const child of children248)assert(d.relationships.some(r=>r.subject_person_id===badian248&&r.object_person_id===child&&r.predicate==='father_of'));assert(ex248(52).notes.includes('both Ruthenian and Latin holidays'));assert(ex248(60).notes.includes('cannot be used'));
console.log('All 61 surviving 1880 school exhibits; estate owner linked across parallel sources, school enrollment fines and named family, both holiday calendars, assessed expenditure restrictions.');

const ex249=n=>sch247.find(r=>r.row_locator===`1881, exhibit ${n}`);const ev249=n=>se247.find(e=>e.source_record_id===ex249(n).id);
for(let n=1;n<=36;n++)assert(ex249(n));assert.equal(role145(ev249(2),'parent_fined'),badian247);assert(ex249(2).notes.includes('five-gulden'));assert(ex249(7).notes.includes('insurance'));assert(ex249(11).notes.includes('did not come'));const father249=role145(ev249(15),'parent_fined'),son249=role145(ev249(15),'son_named');assert(d.relationships.some(r=>r.subject_person_id===father249&&r.object_person_id===son249&&r.predicate==='father_of'));assert(ex249(16).notes.includes('orphans'));assert(ex249(21).notes.includes('not proof of appointment'));assert(ex249(33).notes.includes('42 gulden 50 kreuzer'));
console.log('All 36 school exhibits in 1881; insurance instruction, school fines and family links, teacher application, approved school budget.');

const ex250=n=>sch247.find(r=>r.row_locator===`1882, exhibit ${n}`);const ev250=n=>se247.find(e=>e.source_record_id===ex250(n).id);
for(let n=1;n<=26;n++)assert(ex250(n));assert(ex250(1).notes.includes('seven gulden'));assert.equal(ix.roleRows.get(ev250(1).id).length,6);assert(ex250(5).notes.includes('receiving the full sum'));assert.equal(role145(ev250(13),'exam_presider'),role145(ev250(14),'exam_presider'));assert(ix.roleRows.get(ev250(25).id).some(o=>o.person_id===role145(ev250(13),'exam_presider')));assert.equal(role145(ev250(18),'teacher'),role145(ev249(21),'teacher'));assert(ex250(25).notes.includes('Latin-rite members'));assert(ex250(24).notes.includes('releases parents from penalty'));
console.log('All surviving 1882 school exhibits; cross-source budget receipt, documented religious council complaint, teacher and priest identities.');

const ex251=n=>sch247.find(r=>r.row_locator===`1883, exhibit ${n}`);const ev251=n=>se247.find(e=>e.source_record_id===ex251(n).id);
for(const n of [...Array.from({length:13},(_,i)=>i+1),...Array.from({length:22},(_,i)=>i+18)])assert(ex251(n));for(let n=14;n<=17;n++)assert(!ex251(n));assert(ex251(10).notes.includes('1.65 gulden'));assert.equal(role145(ev251(6),'teacher'),role145(ev249(21),'teacher'));assert.equal(role145(ev251(20),'teacher'),role145(ev249(21),'teacher'));assert(ex251(20).notes.includes('released on 24 August'));assert.equal(role145(ev251(27),'teacher'),role145(ev251(30),'teacher'));assert.equal(role145(ev251(27),'teacher'),role145(ev251(31),'teacher'));assert.notEqual(role145(ev251(27),'teacher'),role145(ev251(20),'teacher'));assert(ex251(30).notes.includes('parental home in Rohatyn'));assert.equal(role145(ev251(24),'estate_owner'),owner248);assert.equal(role145(ev251(23),'estate_owner'),owner248);assert.equal(role145(ev251(38),'estate_owner'),owner248);assert(ex251(26).notes.includes('payment of 7 gulden 87 kreuzer'));
console.log('35 visible 1883 school exhibits, gap 14–17; confirmed teaching transfer, replacement and home location; insurance and estate contribution payments.');

const ex252=n=>sch247.find(r=>r.row_locator===`1884, exhibit ${n}`);const ev252=n=>se247.find(e=>e.source_record_id===ex252(n).id);
for(let n=1;n<=46;n++)assert(ex252(n));
const widow252=role145(ev252(13),'petitioning_widow'),late252=role145(ev252(13),'deceased_spouse'),daughter252=role145(ev252(13),'daughter_named');for(const [a,b,p] of [[widow252,late252,'former_spouse_of'],[widow252,daughter252,'mother_of'],[late252,daughter252,'father_of']])assert(d.relationships.some(r=>r.subject_person_id===a&&r.object_person_id===b&&r.predicate===p));
const vasyl252=role145(ev252(15),'parent_named'),mykola252=role145(ev252(15),'son_named'),feska252=role145(ev252(15),'widowed_parent'),yevka252=role145(ev252(15),'daughter_named');assert(d.relationships.some(r=>r.subject_person_id===vasyl252&&r.object_person_id===mykola252&&r.predicate==='father_of'));assert(d.relationships.some(r=>r.subject_person_id===feska252&&r.object_person_id===yevka252&&r.predicate==='mother_of'));
assert.equal(role145(ev252(14),'school_council_member'),role145(ev250(13),'exam_presider'));assert.equal(role145(ev252(15),'teacher'),role145(ev251(27),'teacher'));assert.equal(role145(ev252(17),'teacher'),role145(ev252(15),'teacher'));assert(ex252(17).notes.includes('reprimand'));assert.equal(role145(ev252(18),'exam_presider'),role145(ev251(22),'exam_presider'));assert.equal(ix.roleRows.get(ev252(24).id).filter(o=>o.role==='petition_signatory').length,8);for(const o of ix.roleRows.get(ev252(24).id).filter(o=>o.role==='petition_signatory'))assert.equal(o.source_script,'Latn');
assert(ex252(45).notes.includes('smallpox'));assert(ex252(46).notes.includes('1 January 1885'));assert(ix.records.get(ex252(45).id).fields.some(f=>f.field_key==='public_health_cause'&&f.value_as_written==='smallpox'));
console.log('All 46 1884 school exhibits; explicit widow and parent-child relationships, official teacher reprimand and complaints from named families, mixed-script petition signatures, smallpox closure.');

const ex253=n=>sch247.find(r=>r.row_locator===`1885, exhibit ${n}`);const ev253=n=>se247.find(e=>e.source_record_id===ex253(n).id);
for(let n=1;n<=35;n++)assert(ex253(n));
assert.equal(role145(ev253(6),'teacher'),role145(ev251(27),'teacher'));assert.equal(role145(ev253(12),'teacher'),role145(ev253(21),'teacher'));assert(ex253(12).notes.includes('imposed by the court there in 1883'));assert(ex253(21).notes.includes('gendarme'));assert(ex253(22).notes.includes('inconsistency'));assert.equal(role145(ev253(20),'exam_presider'),role145(ev250(13),'exam_presider'));assert.equal(role145(ev253(24),'teacher'),role145(ev253(25),'teacher'));assert.equal(role145(ev253(24),'teacher'),role145(ev253(26),'teacher'));assert.equal(role145(ev253(24),'teacher'),role145(ev253(31),'teacher'));assert.notEqual(role145(ev253(24),'teacher'),role145(ev253(21),'teacher'));assert(ex253(24).notes.includes('August 29'));
assert.equal(ix.roleRows.get(ev253(10).id).length,6);const parent253=role145(ev253(15),'parent_named'),child253=role145(ev253(15),'daughter_named');assert(d.relationships.some(r=>r.subject_person_id===parent253&&r.object_person_id===child253&&r.predicate==='mother_of'));assert.equal(role145(ev253(32),'estate_owner'),owner248);
assert(ex253(29).notes.includes('flooding'));assert(ex253(35).notes.includes('413/1'));assert.equal(ev253(35).house_number_original,null);assert(ix.records.get(ex253(35).id).fields.some(f=>f.field_key==='cadastral_parcel_literal'&&f.value_as_written==='413/1'));
console.log('All 35 1885 school exhibits; teacher dismissal and explicit replacement, parent-child links, flood closure, parcel possession confirmed without inventing house number.');

const ex254=n=>sch247.find(r=>r.row_locator===`1886, exhibit ${n}`);const ev254=n=>se247.find(e=>e.source_record_id===ex254(n).id);
for(let n=1;n<=36;n++)assert(ex254(n));assert.equal(role145(ev254(1),'teacher'),role145(ev253(24),'teacher'));assert.equal(role145(ev254(18),'teacher'),role145(ev253(24),'teacher'));assert.equal(role145(ev254(17),'exam_presider'),role145(ev251(22),'exam_presider'));assert(ex254(9).notes.includes('297 gulden 20 kreuzer'));assert(ex254(19).notes.includes('are insured'));assert(ex254(23).notes.includes('purchased and attached'));assert(ex254(27).notes.includes('fences'));assert(ex254(25).notes.includes('not a single kreuzer'));assert(ex254(35).notes.includes('three days'));
console.log('All 36 1886 school exhibits; insurance confirmed, teacher and priest continuity, school maintenance and revenue enforcement.');

const ex255=n=>sch247.find(r=>r.row_locator===`1887, exhibit ${n}`);const ev255=n=>se247.find(e=>e.source_record_id===ex255(n).id);
for(let n=1;n<=31;n++)assert(ex255(n));assert.equal(role145(ev255(11),'former_teacher'),role145(ev251(6),'teacher'));assert.equal(role145(ev255(21),'exam_presider'),role145(ev251(22),'exam_presider'));assert.equal(role145(ev255(23),'outgoing_teacher'),role145(ev253(24),'teacher'));for(const n of [25,26,29])assert.equal(role145(ev255(n),'teacher'),role145(ev255(24),'incoming_teacher'));assert(ex255(4).notes.includes('allegation'));assert(ex255(13).notes.includes('mortgage/land books'));assert(ex255(19).notes.includes('ten gulden'));assert(ex255(24).notes.includes('September 6'));
console.log('All 31 1887 school exhibits; former teacher certificate, mortgage/land commission, qualified heating fuel dispute and teacher succession.');

const ex256=n=>sch247.find(r=>r.row_locator===`1888, exhibit ${n}`);const ev256=n=>se247.find(e=>e.source_record_id===ex256(n).id);
for(let n=1;n<=30;n++)assert(ex256(n));for(const n of [14,15])assert.equal(role145(ev256(n),'exam_presider'),role145(ev251(22),'exam_presider'));assert(ex256(6).notes.includes('200 gulden'));assert(ex256(10).notes.includes('choice of site'));assert(ex256(21).notes.includes('September 1'));assert(ix.records.get(ex256(6).id).fields.some(f=>f.field_key==='building_phase'&&f.value_as_written==='funding_request'));
console.log('All 30 1888 school exhibits; documented new-school planning and funding request, contagious disease procedures, priest continuity.');

const ex257=n=>sch247.find(r=>r.row_locator===`1889, exhibit ${n}`);const ev257=n=>se247.find(e=>e.source_record_id===ex257(n).id);
for(let n=1;n<=32;n++)assert(ex257(n));assert.equal(role145(ev257(15),'exam_presider'),role145(ev251(22),'exam_presider'));assert.equal(role145(ev257(16),'teacher'),role145(ev255(24),'incoming_teacher'));assert.equal(role145(ev257(22),'outgoing_teacher'),role145(ev255(24),'incoming_teacher'));for(const n of [25,26,28,31])assert.equal(role145(ev257(n),'teacher'),role145(ev257(23),'incoming_teacher'));assert(ex257(10).notes.includes('800-gulden'));assert(ex257(18).notes.includes('designated'));assert(ex257(23).notes.includes('August 30'));
console.log('All 32 1889 school exhibits; construction allocation notice, designated site and teacher succession; examination actual date corroboration.');

const ex258=n=>sch247.find(r=>r.row_locator===`1890, exhibit ${n}`);const ev258=n=>se247.find(e=>e.source_record_id===ex258(n).id);
for(let n=1;n<=30;n++)assert(ex258(n));for(const n of [1,4,8,14,15])assert.equal(role145(ev258(n),'teacher'),role145(ev257(23),'incoming_teacher'));assert.equal(role145(ev258(13),'teacher_subject_of_report'),role145(ev257(23),'incoming_teacher'));assert.equal(role145(ev258(21),'outgoing_teacher'),role145(ev257(23),'incoming_teacher'));for(const n of [17,18])assert.equal(role145(ev258(n),'exam_presider'),role145(ev251(22),'exam_presider'));assert.equal(role145(ev258(22),'teacher'),role145(ev258(21),'incoming_teacher'));assert(ex258(2).notes.includes('insured'));assert(ex258(6).notes.includes('plans and cost estimates'));assert(ex258(9).notes.includes('collected April 2'));assert(ex258(13).notes.includes('allegedly immoral'));
console.log('All 30 1890 school exhibits; building insurance, plans and funding, qualified report and teacher succession.');

const ex259=n=>sch247.find(r=>r.row_locator===`1891, exhibit ${n}`);const ev259=n=>se247.find(e=>e.source_record_id===ex259(n).id);
for(let n=1;n<=22;n++)assert(ex259(n));for(const [n,role] of [[6,'teacher'],[8,'applicant'],[13,'permanent_teacher']])assert.equal(role145(ev259(n),role),role145(ev258(21),'incoming_teacher'));assert(ex259(15).notes.includes('old and new buildings'));assert(ex259(17).notes.includes('wall threatens collapse'));assert(ex259(20).notes.includes('lessons had resumed'));
console.log('All 22 1891 school exhibits; permanent teacher appointment, explicit old/new building distinction, structural closure and reopening report.');

const ex260=n=>sch247.find(r=>r.row_locator===`1892, exhibit ${n}`);const ev260=n=>se247.find(e=>e.source_record_id===ex260(n).id);
for(let n=1;n<=11;n++)assert(ex260(n));assert.equal(role145(ev260(4),'exam_presider'),role145(ev259(12),'exam_presider'));assert.equal(role145(ev260(6),'outgoing_teacher'),role145(ev258(21),'incoming_teacher'));assert.equal(role145(ev260(7),'proposed_teacher'),role145(ev260(10),'declined_teacher'));assert(ex260(8).notes.includes('building completed'));assert(ix.records.get(ex260(8).id).fields.some(f=>f.field_key==='completion_year'&&f.value_as_written==='1892'));assert(ex260(10).notes.includes('August 30'));
console.log('All 11 1892 school exhibits; explicit new school completion in 1892, disciplinary transfer and incoming female teacher, no invented completion date.');

const ex261=n=>sch247.find(r=>r.row_locator===`1893, exhibit ${n}`);for(let n=1;n<=10;n++)assert(ex261(n));assert(ex261(1).notes.includes('construction of the new school attached'));assert(ex261(2).notes.includes('construction income/expenditure accounts'));assert(ex261(7).notes.includes('stable and shed'));assert(!sch247.some(r=>r.row_locator.startsWith('1894,')));
console.log('All 10 surviving 1893 school exhibits; separate building accounts and outbuilding request, explicit subsequent scan gap.');

const ex262=(y,n)=>sch247.find(r=>r.row_locator===`${y}, exhibit ${n}`);assert(ex262(1895,5));assert(ex262(1895,6));for(let n=1;n<=12;n++)assert(ex262(1896,n));assert(ex262(1897,1));assert(!sch247.filter(r=>r.row_locator.startsWith('1895,')).some(r=>Number(r.row_locator.split(' ').at(-1))<5));assert(ex262(1896,8).notes.includes('June 3'));assert(ex262(1896,12).notes.includes('too cold'));assert(ex262(1897,1).notes.includes('Final written exhibit'));
console.log('All 488 surviving school protocol exhibits indexed from all 44 scans, plus two loose records; absent leaf sequence explicitly retained.');
const rom263=d.records.filter(r=>!['death_annotation','death_parallel'].includes(r.record_type)&&r.archive_ref==='TsDIAL 201/4a/7873 — Voloshcha Roman Catholic births'&&Number(r.page_locator.split(' ').at(-1))<=123);
assert.equal(rom263.length,36);const rev263=d.events.filter(e=>rom263.some(r=>r.id===e.source_record_id));assert.equal(rev263.length,72);
assert(rev263.every(e=>e.date_normalized.slice(0,4)<='1906'&&e.locality_normalized==='Voloshcha'));
assert.equal(rev263.filter(e=>e.event_type==='birth').length,36);assert(rev263.filter(e=>e.event_type==='baptism').every(e=>e.house_number_original===null));
const re263=(p,row)=>rom263.find(r=>r.page_locator===`Image ${p}`&&r.row_locator===row);
const rb263=(p,row)=>rev263.find(e=>e.source_record_id===re263(p,row).id&&e.event_type==='birth');
for(const [a,ar,b,br] of [[120,'right row 2',123,'left row 2'],[120,'right row 4',123,'left row 3'],[121,'right row 2',123,'right row 1'],[122,'right row 3',123,'left row 6'],[121,'left row 2',122,'right row 1']]){
 const x=rb263(a,ar),y=rb263(b,br);assert.notEqual(role145(x,'child'),role145(y,'child'));
 for(const role of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(x,role),role145(y,role));
}
assert.notEqual(role145(rb263(121,'right row 3'),'maternal_grandfather_reference'),role145(rb263(123,'right row 2'),'maternal_grandfather_reference'));
assert.equal(role145(rb263(121,'left row 4'),'father'),undefined);
assert.equal(role145(rb263(120,'right row 1'),'midwife'), '7551d66a-7fa3-5ddb-8e36-93d2a2512e77');
assert(ix.records.get(re263(122,'left row 6').id).fields.some(f=>f.field_key==='denomination'&&f.value_as_written==='Roman Catholic community register'));
console.log('Roman Catholic original 1872–1876 pilot: 36 births and baptisms, distinct same-day children, sibling parent reconciliation, disputed grandfather stays separate, no later annotations.');

const rom264=d.records.filter(r=>!['death_annotation','death_parallel'].includes(r.record_type)&&r.archive_ref==='TsDIAL 201/4a/7873 — Voloshcha Roman Catholic births'&&Number(r.page_locator.split(' ').at(-1))>=124&&Number(r.page_locator.split(' ').at(-1))<=134);
assert.equal(rom264.length,37);const rev264=d.events.filter(e=>rom264.some(r=>r.id===e.source_record_id));assert.equal(rev264.length,75);
assert.equal(rev264.filter(e=>e.event_type==='birth').length,37);assert.equal(rev264.filter(e=>e.event_type==='baptism').length,37);
assert(rev264.every(e=>e.date_normalized.slice(0,4)<='1906'&&e.locality_normalized==='Voloshcha'));
assert(!rom264.some(r=>r.page_locator==='Image 129'));
const legit264=rev264.find(e=>e.event_type==='legitimation');assert.equal(legit264.date_normalized,'1877-11-05');assert.equal(ix.roleRows.get(legit264.id).filter(o=>['father','mother','child'].includes(o.role)).length,3);
assert(rev264.filter(e=>e.event_type==='baptism').every(e=>e.house_number_original===null&&!ix.roleRows.get(e.id).some(o=>o.role==='midwife')));
const partial264=rom264.filter(r=>r.page_locator==='Image 127');assert.equal(partial264.length,3);assert(rev264.filter(e=>partial264.some(r=>r.id===e.source_record_id)).every(e=>e.date_precision==='year'));
console.log('Roman register folded-page recovery: 37 unique births, qualified torn dates, one subsequent legitimation event, refilm not double-counted.');
const cross264=(ref,page,row)=>d.records.find(r=>r.archive_ref===ref&&r.page_locator===`Image ${page}`&&r.row_locator===row);
const birth264=r=>d.events.find(e=>e.source_record_id===r.id&&e.event_type==='birth');
const roman264Ref='TsDIAL 201/4a/7873 — Voloshcha Roman Catholic births',greek264Ref='TsDIAL 201/4a/6360 — Voloshcha original births';
for(const [rpage,rrow,gpage,grow] of [[124,'left row 1',8888,'right row 6'],[133,'left row 1',8915,'right row 5'],[124,'left row 2',8896,'right row 6']]){
 const rb=birth264(cross264(roman264Ref,rpage,rrow)),gb=birth264(cross264(greek264Ref,gpage,grow));assert.notEqual(role145(rb,'child'),role145(gb,'child'));
 for(const role of ['father','mother','paternal_grandfather_reference','paternal_grandmother_reference','maternal_grandfather_reference','maternal_grandmother_reference']){assert(role145(rb,role));assert.equal(role145(rb,role),role145(gb,role));}
}
for(const role of ['maternal_grandfather_reference','maternal_grandmother_reference'])assert.equal(role145(birth264(cross264(roman264Ref,124,'left row 1')),role),role145(birth264(cross264(roman264Ref,124,'left row 2')),role));
console.log('Cross-denomination sibling networks: two families share six named parent/grandparent identities across original registers, separate child UUIDs retained.');

const rom265=d.records.filter(r=>!['death_annotation','death_parallel'].includes(r.record_type)&&r.archive_ref===roman264Ref&&Number(r.page_locator.split(' ').at(-1))>=135&&Number(r.page_locator.split(' ').at(-1))<=140);
assert.equal(rom265.length,40);const evt265=d.events.filter(e=>rom265.some(r=>r.id===e.source_record_id));assert.equal(evt265.length,82);assert.equal(evt265.filter(e=>e.event_type==='birth').length,40);
const suppl265=evt265.filter(e=>e.event_type==='supplemental_baptismal_ceremony');assert.deepEqual(suppl265.map(e=>e.date_normalized).sort(),['1881-10-23','1882-03-13']);
for(const e of suppl265){assert(ix.roleRows.get(e.id).some(o=>o.role==='supplemental_ceremony_officiant'));assert(ix.roleRows.get(e.id).some(o=>o.role==='child'));const bap=evt265.find(x=>x.source_record_id===e.source_record_id&&x.event_type==='baptism');assert(bap.date_normalized<e.date_normalized);assert.notEqual(role145(bap,'baptizing_priest'),role145(e,'supplemental_ceremony_officiant'));}
const emergency265=evt265.find(e=>e.source_record_id===cross264(roman264Ref,139,'right row 3').id&&e.event_type==='baptism');assert(ix.roleRows.get(emergency265.id).some(o=>o.role==='baptizing_midwife'));assert(!ix.roleRows.get(emergency265.id).some(o=>o.role==='baptizing_priest'));
assert(evt265.filter(e=>e.event_type==='baptism').every(e=>!e.house_number_original));
console.log('40 new Roman birth entries, two supplemental ceremonies, emergency baptism by the midwife, original separate ceremony dates preserved.');

const rom266=d.records.filter(r=>!['death_annotation','death_parallel'].includes(r.record_type)&&r.archive_ref===roman264Ref&&Number(r.page_locator.split(' ').at(-1))>=141&&Number(r.page_locator.split(' ').at(-1))<=147);
assert.equal(rom266.length,50);const evt266=d.events.filter(e=>rom266.some(r=>r.id===e.source_record_id));assert.equal(evt266.length,95);assert.equal(evt266.filter(e=>e.event_type==='birth').length,47);
assert.deepEqual(evt266.filter(e=>e.event_type==='legitimation').map(e=>e.date_normalized).sort(),['1889-10-17']);
assert(evt266.filter(e=>e.event_type==='legitimation').every(e=>ix.roleRows.get(e.id).some(o=>o.role==='child')));
assert.equal(rom266.filter(r=>r.page_locator==='Image 144').length,4);assert.equal(rom266.filter(r=>r.page_locator==='Image 145').length,6);assert.equal(rom266.filter(r=>r.page_locator==='Image 146').length,5);assert.equal(rom266.filter(r=>r.page_locator==='Image 147').length,6);
console.log('50 original source entries, 47 unique births, one separately dated new legitimation, and three parallel register attestations.');

for(const [page,row,target] of [[142,'left row 3','6e6de53c-147a-5cd6-85ae-65544efde656'],[143,'right row 2','274bd965-abaa-54ad-aaff-af99c44be87f'],[145,'rotated loose leaf row 1','2e82d357-83fb-5961-a4fd-97584439cd62']]){const r=cross264(roman264Ref,page,row);assert.equal(r.record_type,'birth_parallel');assert(d.record_equivalence.some(e=>e.comparison_record_id===r.id&&e.original_record_id===target&&e.relationship==='parallel_register_entry'));assert(!d.events.some(e=>e.source_record_id===r.id));}
assert.equal(d.events.find(e=>e.source_record_id==='6e6de53c-147a-5cd6-85ae-65544efde656'&&e.event_type==='baptism').date_normalized,'1885-12-14');
console.log('Three parallel Roman/Greek source records preserve original evidence without duplicate events or children.');

const rom267=d.records.filter(r=>!['death_annotation','death_parallel'].includes(r.record_type)&&r.archive_ref===roman264Ref&&Number(r.page_locator.split(' ').at(-1))>=148&&Number(r.page_locator.split(' ').at(-1))<=154);
assert.equal(rom267.length,80);const evt267=d.events.filter(e=>rom267.some(r=>r.id===e.source_record_id));
assert.equal(evt267.length,161);assert.equal(evt267.filter(e=>e.event_type==='birth').length,77);assert.equal(evt267.filter(e=>e.event_type==='baptism').length,76);assert.equal(evt267.filter(e=>e.event_type==='parish_commentary').length,8);
assert(!rom267.some(r=>r.page_locator==='Image 150'));assert(rom267.every(r=>r.citation.startsWith('https://archium.tsdial.archives.gov.ua/file-viewer/145146#file-')));
const still267=cross264(roman264Ref,152,'right row 5'),stillB267=birth264(still267);assert.equal(still267.record_type,'stillbirth');assert.equal(stillB267.date_normalized,'1892-12-08');assert(!evt267.some(e=>e.source_record_id===still267.id&&e.event_type==='baptism'));
assert(ix.roleRows.get(stillB267.id).some(o=>o.role==='child'&&o.name_as_written==='[name not recorded]'));assert(role145(stillB267,'father'));assert(role145(stillB267,'mother'));assert(!ix.roleRows.get(stillB267.id).some(o=>['baptizing_priest','godfather','godmother'].includes(o.role)));
assert(ix.records.get(still267.id).fields.some(f=>f.field_key==='child'&&!f.value_as_written));assert(ix.records.get(still267.id).fields.some(f=>f.field_key==='stillbirth_literal'&&f.value_as_written==='Non viva proles puella'));
const chron267=rom267.filter(r=>r.record_type==='parish_commentary');assert.equal(chron267.length,3);
const signed267=chron267.find(r=>r.page_locator==='Image 151'),eventsSigned267=evt267.filter(e=>e.source_record_id===signed267.id);
assert.deepEqual(eventsSigned267.map(e=>e.date_normalized).sort(),['1887','1888','1890','1891','1891','1892-01-02']);assert.equal(signed267.citation,'https://archium.tsdial.archives.gov.ua/file-viewer/145146#file-1806742');
const author267=eventsSigned267.find(e=>e.date_normalized==='1892-01-02');assert.deepEqual(ix.roleRows.get(author267.id).map(o=>o.role).sort(),['chronicle_author','chronicle_benefactor']);assert.equal(role145(author267,'chronicle_author'),role145(evt265.find(e=>e.event_type==='baptism'&&e.source_record_id===cross264(roman264Ref,135,'right row 4').id),'baptizing_priest'));
assert(eventsSigned267.filter(e=>e!==author267).every(e=>e.date_precision==='year'&&!ix.roleRows.has(e.id)));
for(const [k,val] of [['bell_recasting_cost_florins','75'],['altars_and_interior_cost_florins','900'],['cemetery_extension_cost_florins','200']])assert(ix.records.get(signed267.id).fields.some(f=>f.field_key===k&&f.value_as_written===val));
const silver267=chron267.find(r=>r.page_locator==='Image 153');assert(ix.records.get(silver267.id).fields.some(f=>f.field_key==='silver_chalice_cost_florins'&&f.value_as_written==='100'));
assert(evt267.some(e=>e.source_record_id===chron267.find(r=>r.page_locator==='Image 154').id&&e.date_normalized==='1894-10-08'));
const rb267=(p,r)=>birth264(cross264(roman264Ref,p,r)),joseph267=rb267(148,'right row 6'),julia267=rb267(148,'left row 2'),magda267=rb267(151,'left row 4'),fran267=rb267(148,'right row 2');
for(const b of [julia267,magda267,fran267]){assert.equal(role145(joseph267,'paternal_grandfather_reference'),role145(b,'maternal_grandfather_reference'));assert.equal(role145(joseph267,'paternal_grandmother_reference'),role145(b,'maternal_grandmother_reference'));assert.notEqual(role145(joseph267,'child'),role145(b,'child'));}
const greekJulia267=d.events.find(e=>e.source_record_id==='2e82d357-83fb-5961-a4fd-97584439cd62'&&e.event_type==='birth');assert.equal(role145(greekJulia267,'father'),role145(julia267,'father'));assert.equal(role145(greekJulia267,'mother'),role145(julia267,'mother'));assert.notEqual(role145(greekJulia267,'paternal_grandfather_reference'),role145(julia267,'paternal_grandfather_reference'));assert.notEqual(role145(greekJulia267,'paternal_grandmother_reference'),role145(julia267,'paternal_grandmother_reference'));
const maria267=birth264(cross264('TsDIAL 201/4a/956 — Voloshcha births 1888–1899',4726,'left row 4'));assert.equal(role145(maria267,'maternal_grandfather_reference'),role145(julia267,'maternal_grandfather_reference'));assert.equal(role145(maria267,'maternal_grandmother_reference'),role145(julia267,'maternal_grandmother_reference'));
assert.equal(role145(evt267.find(e=>e.source_record_id===magda267.source_record_id&&e.event_type==='baptism'),'godmother'),role145(julia267,'mother'));
console.log('77 Roman births, unnamed stillbirth, eight original chronicle events and five documented Wozniak sibling lines; Greek and Roman source conflicts preserved.');
const rom268=d.records.filter(r=>!['death_annotation','death_parallel'].includes(r.record_type)&&r.archive_ref===roman264Ref&&Number(r.page_locator.split(' ').at(-1))>=155&&Number(r.page_locator.split(' ').at(-1))<=163&&!r.row_locator.startsWith('underlying leaf numbered entry'));
const evt268=d.events.filter(e=>rom268.some(r=>r.id===e.source_record_id));
assert.equal(rom268.length,89);assert.equal(evt268.length,178);assert.equal(evt268.filter(e=>e.event_type==='birth').length,88);assert.equal(evt268.filter(e=>e.event_type==='baptism').length,88);
const ah268=cross264(roman264Ref,163,'right row 6');assert.equal(ah268.record_type,'birth_parallel');assert(d.record_equivalence.some(e=>e.comparison_record_id===ah268.id&&e.original_record_id==='a1529fbd-b2ac-5d97-921c-f7d4b7b70cae'&&e.relationship==='parallel_register_entry'));assert(!evt268.some(e=>e.source_record_id===ah268.id));
const ta268=rb267(155,'right row 2 twin A'),tb268=rb267(155,'right row 2 twin B');assert.equal(ta268.date_normalized,'1895-05-31');assert.equal(tb268.date_normalized,'1895-05-31');assert.notEqual(role145(ta268,'child'),role145(tb268,'child'));assert.equal(role145(ta268,'father'),role145(tb268,'father'));assert.equal(role145(ta268,'mother'),role145(tb268,'mother'));
assert.deepEqual(evt268.filter(e=>e.event_type==='legitimation').map(e=>e.date_normalized).sort(),['1901-06-10','1902-02-10']);
assert.equal(rb267(158,'rotated loose leaf row 2').date_precision,'year');assert.equal(rb267(160,'rotated loose leaf row 2').date_precision,'year');
const teach268a=rb267(157,'right row 7'),teach268b=rb267(163,'left row 5');assert.equal(role145(teach268a,'father'),role145(teach268b,'father'));assert.equal(role145(teach268a,'mother'),role145(teach268b,'mother'));assert(!teach268a.house_number_original);assert(!teach268b.house_number_original);
const anna268=rb267(133,'left row 1'),jul268=rb267(157,'right row 5');assert.equal(role145(anna268,'child'),role145(jul268,'mother'));assert.equal(role145(anna268,'father'),role145(jul268,'maternal_grandfather_reference'));assert.equal(role145(anna268,'mother'),role145(jul268,'maternal_grandmother_reference'));
console.log('89 Roman records, 88 distinct births, parallel Greek baptism, twin identities, dated legitimations, partial dates and teacher family without a fabricated house.');
const rom269=d.records.filter(r=>!['death_annotation','death_parallel'].includes(r.record_type)&&r.archive_ref===roman264Ref&&(Number(r.page_locator.split(' ').at(-1))>=164||r.row_locator.startsWith('underlying leaf numbered entry')));
const evt269=d.events.filter(e=>rom269.some(r=>r.id===e.source_record_id));
assert.equal(rom269.length,115);assert.equal(evt269.length,223);assert.equal(evt269.filter(e=>e.event_type==='birth').length,112);assert.equal(evt269.filter(e=>e.event_type==='baptism').length,110);
const ad269=cross264(roman264Ref,170,'left page interlinear 1902 admission to Catholic church'),adm269=evt269.find(e=>e.source_record_id===ad269.id);assert.equal(adm269.event_type,'religious_admission');assert.equal(adm269.date_normalized,'1902-09-27');assert.deepEqual(ix.roleRows.get(adm269.id).map(o=>o.role).sort(),['religious_admission_officiant','religious_admission_subject','religious_admission_witness','religious_admission_witness']);assert(ix.roleRows.get(adm269.id).some(o=>o.role==='religious_admission_subject'&&o.name_as_written==='Sophia Gross'));assert.equal(role145(adm269,'religious_admission_officiant'),role145(author267,'chronicle_author'));
for(const [p,r,date] of [[164,'left row 8','1901-09-28'],[169,'right row 2','1904-02-18']]){const sr=cross264(roman264Ref,p,r),b=rb267(p,r);assert.equal(sr.record_type,'stillbirth');assert.equal(b.date_normalized,date);assert(!evt269.some(e=>e.source_record_id===sr.id&&e.event_type==='baptism'));assert(ix.roleRows.get(b.id).some(o=>o.role==='child'&&o.name_as_written==='[name not recorded]'));}
for(const [p,r] of [[170,'left row 3'],[171,'right row 3']]){const sr=cross264(roman264Ref,p,r),b=evt269.find(e=>e.source_record_id===sr.id&&e.event_type==='baptism');assert(ix.roleRows.get(b.id).some(o=>o.role==='baptizing_midwife'&&o.name_as_written==='Catharina Nieczypor'));assert(!ix.roleRows.get(b.id).some(o=>['baptizing_priest','godfather','godmother'].includes(o.role)));}
const tw269a=rb267(172,'right row 4 twin 1'),tw269b=rb267(172,'right row 4 twin 2');assert.equal(tw269a.date_normalized,'1906-07-19');assert.equal(tw269b.date_normalized,tw269a.date_normalized);assert.notEqual(role145(tw269a,'child'),role145(tw269b,'child'));assert.equal(role145(tw269a,'father'),role145(tw269b,'father'));
for(const [n,date] of [[8,'1898-02-16'],[9,'1898-04-01']]){const b=rb267(159,'underlying leaf numbered entry '+n);assert.equal(b.date_normalized,date);assert(b.date_original.includes('1898 inferred'));}
for(const [p,row,target] of [[165,'left row 8','44465120-39f9-5617-bd1b-e28ddfd63b95'],[172,'left row 8','c0af351d-8caf-5331-ab79-befb9b78c16a']]){const r=cross264(roman264Ref,p,row);assert.equal(r.record_type,'birth_parallel');assert(d.record_equivalence.some(e=>e.comparison_record_id===r.id&&e.original_record_id===target));assert(!evt269.some(e=>e.source_record_id===r.id));}
const kop269=d.events.find(e=>e.source_record_id==='c0af351d-8caf-5331-ab79-befb9b78c16a'&&e.event_type==='birth');assert.equal(kop269.house_number_original,'173');const alt269=d.house_observations.find(o=>o.event_id===kop269.id&&o.number_literal==='270');assert.equal(alt269.role,'parallel_register_house');assert.equal(alt269.record_id,cross264(roman264Ref,172,'left row 8').id);assert(d.house_observations.some(o=>o.event_id===kop269.id&&o.number_literal==='173'));
for(const [p,r] of [[164,'right row 1'],[165,'right row 4'],[166,'right row 5']]){const b=rb267(p,r);assert.equal(role145(b,'father'),role145(teach268a,'father'));assert.equal(role145(b,'mother'),role145(teach268a,'mother'));}
const wid269=rb267(170,'left row 2');assert.equal(role145(wid269,'mother'),role145(rb267(161,'rotated loose leaf row 5'),'mother'));assert(!role145(wid269,'father'));
assert(evt269.every(e=>e.date_normalized.slice(0,4)<='1906'));assert.equal(rom269.filter(r=>r.page_locator==='Image 173').length,5);assert(!rom269.some(r=>r.page_locator==='Image 168'));
console.log('114 birth records, 112 distinct births, two stillbirths, two emergency midwife baptisms, two Greek parallels, alternative house observation, recovered qualified entries, religious admission and 1906 publication limit.');
const da270=d.records.filter(r=>r.archive_ref===roman264Ref&&r.record_type==='death_annotation'),dp270=d.records.filter(r=>r.archive_ref===roman264Ref&&r.record_type==='death_parallel');
assert.equal(da270.length,143);assert.equal(dp270.length,1);
const deathUpgrade293=JSON.parse(fs.readFileSync(new URL('../data/transcriptions/tsdial-618-2-3592-roman-deaths.json',import.meta.url),'utf8')).parallel_death_annotations;
const upgradeByAnnotation293=new Map(Object.values(deathUpgrade293).map(x=>[x.annotation_record_id,x]));
const deathForAnnotation293=r=>{const m=upgradeByAnnotation293.get(r.id);return m?d.events.find(e=>e.id===m.event_id&&e.event_type==='death'):d.events.find(e=>e.source_record_id===r.id&&e.event_type==='death')};
for(const r of da270){const death=deathForAnnotation293(r),birthRow=cross264(roman264Ref,Number(r.page_locator.split(' ').at(-1)),r.row_locator.replace(/ death annotation$/,'')),birth=d.events.find(e=>e.source_record_id===birthRow.id&&e.event_type==='birth');assert(death&&birth);assert.equal(role145(death,'deceased'),role145(birth,'child'));assert(death.date_normalized>=birth.date_normalized.slice(0,death.date_normalized.length)&&death.date_normalized<='1906-12-31');if(!upgradeByAnnotation293.has(r.id))assert(!death.house_number_original&&!death.locality_normalized);else {assert.notEqual(death.source_record_id,r.id);assert(d.record_equivalence.some(x=>x.comparison_record_id===r.id&&x.original_record_id===death.source_record_id));}assert(ix.records.get(r.id).fields.some(f=>f.field_key==='date_literal'&&f.value_as_written.startsWith('+')));}
const daDay270=da270.find(r=>r.page_locator==='Image 139'&&r.row_locator==='right row 3 death annotation');assert.equal(d.events.find(e=>e.source_record_id===daDay270.id).date_normalized,'1884-01-22');
const mariaDeath270=d.events.find(e=>e.id==='9c62a0b6-6e79-57e1-ba82-74b55ce25477');assert.equal(mariaDeath270.date_normalized,'1888-11-08');assert(d.record_equivalence.some(q=>q.comparison_record_id===dp270[0].id&&q.original_record_id===mariaDeath270.source_record_id));assert(ix.records.get(dp270[0].id).fields.some(f=>f.field_key==='date_literal'&&f.value_normalized==='1888-11-08'));assert(!d.events.some(e=>e.source_record_id===dp270[0].id));assert.equal(d.events.filter(e=>e.event_type==='death'&&role145(e,'deceased')===role145(mariaDeath270,'deceased')).length,1);
console.log('49 independently cited Roman death annotations: 48 new events, distinct conflicting Roman/Greek death dates retained, no inferred death house or duplicate death.');

const death271=(p,row)=>deathForAnnotation293(da270.find(r=>r.page_locator===`Image ${p}`&&r.row_locator===row+' death annotation'));
for(const [p,row,date] of [[148,'left row 4','1889-10-17'],[151,'right row 2','1897-02-24'],[155,'right row 2 twin A','1895-05-31'],[155,'right row 2 twin B','1895-05-31'],[154,'right row 4','1895-08-05']])assert.equal(death271(p,row).date_normalized,date);
assert.notEqual(role145(death271(155,'right row 2 twin A'),'deceased'),role145(death271(155,'right row 2 twin B'),'deceased'));
assert.equal(da270.filter(r=>d.events.some(e=>e.source_record_id===r.id&&e.date_precision==='year')).length,2);
assert.equal(da270.filter(r=>d.events.some(e=>e.source_record_id===r.id&&e.date_precision==='month')).length,0);
for(const [p,row,precision,date] of [[123,'left row 2','year','1879'],[148,'left row 6 twin 2','day','1890-01-13'],[154,'left row 6','day','1898-05-04']]){const death=death271(p,row);assert.equal(death.date_precision,precision);assert.equal(death.date_normalized,date);}
const withdrawn271=cross264(roman264Ref,166,'left row 3');assert(!ix.records.get(withdrawn271.id).fields.some(f=>f.field_key==='death_annotation_literal'));assert(!withdrawn271.exact_transcription.includes('9/3 1903'));
assert(!da270.some(r=>r.page_locator==='Image 171'&&r.row_locator==='left row 5 death annotation'));
for(const [p,row] of [[120,'right row 4'],[121,'left row 1'],[144,'left row 1'],[169,'right row 6']])assert(!da270.some(r=>r.page_locator===`Image ${p}`&&r.row_locator===row+' death annotation'));
assert(!da270.some(r=>r.page_locator==='Image 149'&&r.row_locator==='right row 6 death annotation'));
console.log('95 reinspection-based death dates; partial precision, corrected date conflicts, distinct twins, withdrawn out-of-scope and unresolved annotations.');

const chaika272='fad450b6-c302-5905-8b2c-94290903e3ff',ben272='607893be-4c37-57ca-83b8-7ffa628e09b9';
assert(ix.find('Vasyl Chaika').some(p=>p.id===chaika272));
assert(ix.find('Василь Чайка').some(p=>p.id===chaika272));
assert(ix.find('Benedictus Czayka').some(p=>p.id===ben272));
const extract272=d.records.find(r=>r.record_type==='document_issuance'&&r.page_locator==='PDF page 14'&&r.archive_ref==='Voloshcha school museum 2-24');
assert(extract272);const ee272=d.events.find(e=>e.source_record_id===extract272.id);assert.equal(ee272.date_normalized,'1867');assert.equal(ee272.date_precision,'year');assert.equal(role145(ee272,'document_subject'),chaika272);assert(!ee272.house_number_original);
const art272=d.records.find(r=>r.record_type==='historical_artwork_attribution'&&r.archive_ref.includes('Lviv open-air museum'));
assert(art272);const ae272=d.events.find(e=>e.source_record_id===art272.id);assert.equal(ae272.date_normalized,'1889');assert.equal(role145(ae272,'artist'),chaika272);assert.equal(ae272.locality_normalized,'Tysovets (artwork, not residence)');
const conflict272=d.records.find(r=>r.record_type==='historical_annotation_conflict'&&r.page_locator==='PDF page 26');assert(conflict272);assert(d.record_equivalence.some(q=>q.comparison_record_id===conflict272.id&&q.original_record_id==='43df749e-9235-55ba-9680-c8194d778de7'));assert(!d.events.some(e=>e.source_record_id===conflict272.id));
assert.deepEqual(d.events.filter(e=>e.event_type==='death'&&role145(e,'deceased')===ben272).map(e=>e.date_normalized),['1841-09-25']);
assert(ix.records.get('a3d0309d-f339-5a2b-ac16-ec6d9f7ac7b8').notes.includes('From house 96 to the Lviv museum'));
console.log('Voloshcha-born icon painter: stable aliases, 1867 birth extract, 1889 museum artwork, preserved conflicting 1849 marginal reading without duplicate death.');
const chaikaGed272=gedcom(d,chaika272);assert(chaikaGed272.includes('2 TYPE document_issuance (document_subject)'));assert(chaikaGed272.includes('2 TYPE historical_artwork_attribution (artist)'));assert(chaikaGed272.includes('2 DATE 1867'));assert(chaikaGed272.includes('2 DATE 1889'));assert(chaikaGed272.includes('Lviv open-air museum'));
const benGed272=gedcom(d,ben272);assert(benGed272.includes('Conflicting historical annotation; not a second death or corroborating date.'));
for(const l of ['en','uk','pl','ru'])assert(translations[l].historical_artwork_attribution&&translations[l].document_issuance);
// Annual printed directories preserve parish geography, source claims, distinct roles and provenance.
const yrRows273=d.records.filter(r=>['parish_directory','school_directory','estate_directory'].includes(r.record_type)&&!['1856 Galician provincial directory — estate holdings','1868 Przemyśl gazetteer — Voloshcha and Zady','1897 Jan Bigo gazetteer — Voloshcha and Zady','1904 Jan Bigo gazetteer — Voloshcha and Zady','1890 Pilat landholding register — Wołoszcza','1905 official landholding register — Wołoszcza estates','Przemyśl Greek Catholic directory 1868 — Voloshcha entry','Przemyśl Greek Catholic directory 1873 — Voloshcha entry','1868 Lwów government statistical directory — Wołoszcza cadastral commune','1872 Orzechowski statistical-topographical directory — Wołoszcza and Zady','1877 Stupnicki postal directory — Wołoszcza and Zady','1910 official landholding supplement — Wołoszcza estates','Przemyśl Greek Catholic directory 1856 — Voloshcha entry','Przemyśl Ruthenian school directory 1856 — Voloshcha entry','Przemyśl Greek Catholic directory 1862 — Voloshcha entry','Przemyśl Ruthenian school directory 1862 — Voloshcha entry','Przemyśl Greek Catholic directory 1831 — Voloshcha entry','Przemyśl Greek Catholic directory 1836 — Voloshcha entry','Przemyśl Greek Catholic directory 1906 — Voloshcha entry','Przemyśl Greek Catholic directory 1828 — Voloshcha entry','Przemyśl Greek Catholic directory 1847 — Voloshcha entry','Przemyśl Greek Catholic directory 1852 — Voloshcha entry','Przemyśl Greek Catholic directory 1840 — Voloshcha entry','Przemyśl Greek Catholic directory 1870 — Voloshcha entry','Przemyśl Greek Catholic directory 1839 — Voloshcha entry','Przemyśl Greek Catholic directory 1841 — Voloshcha entry','Przemyśl Greek Catholic directory 1859 — Voloshcha entry','Przemyśl Ruthenian school directory 1859 — Voloshcha entry','Przemyśl Greek Catholic directory 1882 — Voloshcha entry','Przemyśl Greek Catholic directory 1883 — Voloshcha entry'].includes(r.archive_ref));assert.equal(yrRows273.length,18);
const yrEvents273=d.events.filter(e=>yrRows273.some(r=>r.id===e.source_record_id));assert.equal(yrEvents273.length,18);assert(yrEvents273.every(e=>e.date_precision==='year'&&!e.house_number_original));
const yrObs273=d.observations.filter(o=>yrRows273.some(r=>r.id===o.source_record_id));assert.equal(yrObs273.length,34);
const dir273=(kind,year)=>yrRows273.find(r=>r.record_type===kind&&yrEvents273.some(e=>e.source_record_id===r.id&&e.date_normalized===String(year)));
const fields273=r=>Object.fromEntries(d.fields.filter(f=>f.record_id===r.id).map(f=>[f.field_key,f.value_as_written]));
const role273=(r,role)=>yrObs273.find(o=>o.source_record_id===r.id&&o.role===role);
const p1830=dir273('parish_directory',1830),p1833=dir273('parish_directory',1833),p1837=dir273('parish_directory',1837),p1843=dir273('parish_directory',1843),s1837=dir273('school_directory',1837),e1837=dir273('estate_directory',1837),e1839=dir273('estate_directory',1839);
assert.equal(fields273(p1830).mother_parish_greek_catholic_population,'915');assert.equal(fields273(p1830).total_parish_greek_catholic_population,'1197');assert(fields273(p1830).continuation_page.endsWith('#page=98'));assert.equal(fields273(p1833).mother_parish_greek_catholic_population,'879');assert.equal(fields273(p1837).combined_mother_parish_Zady_population,'988');assert(!fields273(p1837).mother_parish_greek_catholic_population);assert.equal(fields273(s1837).school_youths_reported,'42');assert.equal(fields273(s1837).school_income_WW_florins,'64');assert.equal(fields273(s1837).school_income_WW_krajcar,'8');
assert.equal(role273(p1830,'parish_priest').person_id,'44b59f11-2912-5698-a60f-12c32c3b14d0');assert.equal(role273(p1833,'parish_priest').person_id,role273(p1830,'parish_priest').person_id);assert.notEqual(role273(p1843,'parish_priest').person_id,role273(p1830,'parish_priest').person_id);assert(fields273(p1843).conflicting_priest_name.includes('Iwanowski'));
assert.equal(role273(p1833,'school_adjunct').person_id,role273(s1837,'school_adjunct').person_id);assert.notEqual(role273(s1837,'school_adjunct').person_id,'a609298f-6626-582d-bb6e-39d1364e9585');
assert.equal(fields273(e1837).estate_holder_group_as_written,"Brückmann'sche Erben");assert(!role273(e1837,'estate_holder'));assert.equal(fields273(e1839).unnamed_shareholders_count,'1');assert.equal(role273(e1839,'estate_holder').person_id,role273(p1837,'parish_patron').person_id);assert.notEqual(role273(p1833,'parish_patron').person_id,role273(p1837,'parish_patron').person_id);assert.notEqual(role273(e1837,'judicial_official').person_id,role273(e1839,'judicial_official').person_id);
const patronGed273=gedcom(d,role273(p1837,'parish_patron').person_id);assert(patronGed273.includes('2 TYPE estate_directory (estate_holder)'));assert(patronGed273.includes('2 TYPE parish_directory (parish_patron)'));assert(patronGed273.includes('2 DATE 1839'));assert(patronGed273.includes('Schematismus der Königreiche Galizien und Lodomerien'));
for(const l of ['en','uk','pl','ru'])assert(translations[l].parish_directory&&translations[l].estate_directory&&translations[l].school_adjunct);
console.log('18 entries in annual directories: exact source evidence, populations scoped by geography, separate officials and patrons, qualified name conflict and GEDCOM export.');

const e1848=dir273('estate_directory',1848);assert(fields273(e1848).estate_holder_group_as_written.includes("Wilhelm Fhr. v. Brückmann'sche Erben"));assert(!role273(e1848,'estate_holder'));assert.equal(fields273(e1848).unnamed_shareholders_count,'1');assert.equal(role273(e1848,'judicial_official').person_id,role273(e1839,'judicial_official').person_id);

const pop274=ix.villageHistory({type:'population_census',limit:200});assert.equal(pop274.total,18);assert.equal(pop274.entries.length,18);assert(pop274.entries.every(e=>!e.participants.length&&!e.house_number_original&&e.record.citation.startsWith('https://')));const pf274=e=>Object.fromEntries(e.record.fields.map(f=>[f.field_key,f.value_as_written]));const mun274=pop274.entries.find(e=>e.date_normalized==='1890-12-31'&&e.locality_normalized.includes('Gemeinde'));const vil274=pop274.entries.find(e=>e.date_normalized==='1890-12-31'&&e.locality_normalized.includes('Dorf'));const est274=pop274.entries.find(e=>e.date_normalized==='1890-12-31'&&e.locality_normalized.includes('Gutsgebiet'));const pol274=pop274.entries.find(e=>e.date_normalized==='1921-09-30');assert.equal(pf274(mun274).population_present,'1745');assert.equal(pf274(vil274).population_present,'1505');assert.equal(pf274(est274).population_present,'41');assert.equal(pf274(mun274).Zady_component_population,'240');assert.equal(pf274(pol274).population_present,'2128');assert.equal(pf274(pol274).greek_catholic,'1321');assert.equal(pf274(pol274).declared_ruthenian_nationality,'953');assert.equal(pf274(est274).ruthenian_communication_language,'40');assert(!pf274(est274).declared_ruthenian_nationality);assert.equal(ix.villageHistory({type:'population_census',year_from:1890,year_to:1890}).total,4);assert.equal(ix.villageHistory({type:'population_census',limit:1,offset:1}).entries.length,1);const rep274=ix.villageHistory({type:'estate_subdivision_report'}).entries[0];assert.equal(rep274.date_normalized,'1924');assert.equal(pf274(rep274).estate_area_existed_in_year,'1910');assert.equal(pf274(rep274).subdivision_date,'not specified');assert(!rep274.participants.length);assert.equal(d.events.filter(e=>e.date_normalized&&e.date_normalized.slice(0,4)>'1906').length,30);assert(d.events.filter(e=>e.date_normalized&&e.date_normalized.slice(0,4)>'1906').every(e=>(['population_census','estate_subdivision_report'].includes(e.event_type)||(e.event_type==='livestock_disease_report'&&e.archive_ref==='Gazeta Lwowska 1909 nr.162 — aggregate veterinary report'&&e.date_normalized==='1909-07-17'&&e.row_locator==='Sambor district — Wąglik — local excerpt')||(e.event_type==='agricultural_association_directory'&&e.archive_ref==='Małopolskie Towarzystwo Rolnicze 1922 — aggregate agricultural circles'&&e.date_normalized==='1921-12-31'&&['Okręg Sambor, Kółko rolnicze, entry 40','Okręg Sambor, Kółko rolnicze, entry 41'].includes(e.row_locator))||(e.event_type==='fiscal_auction_notice'&&e.archive_ref==='Gazeta Lwowska 1910 nr.253 — aggregate fiscal auction notice'&&e.date_normalized==='1910-10-29'&&e.row_locator==='Sambor fiscal notice L.34.738/10, row 2')||(e.event_type==='fiscal_auction_notice'&&e.archive_ref==='Gazeta Lwowska 1912 nr.234 — aggregate fiscal auction notice'&&e.date_normalized==='1912-09-30'&&['Sambor fiscal notice L.30733/912, row 1','Sambor fiscal notice L.30733/912, row 10'].includes(e.row_locator))||(e.event_type==='medical_district_notice'&&e.archive_ref==='Gazeta Lwowska 1911 nr.172 — aggregate medical district notice'&&e.date_normalized==='1911-07-22'&&e.row_locator==='Sambor district physician vacancy L.2952 — local excerpt')||(e.event_type==='historical_topographic_map'&&e.archive_ref==='WIG 1:25,000 P50-S37-H — 1933'&&e.date_normalized==='1933'&&e.row_locator==='Wołoszcza — northern detailed sheet')||(e.event_type==='historical_topographic_map'&&e.archive_ref==='WIG 1:100,000 P51 S37 DROHOBYCZ — 1934'&&e.date_normalized==='1934'&&e.row_locator==='Wołoszcza and Zady — southern tactical sheet')||(e.event_type==='historical_topographic_map'&&e.archive_ref==='WIG 1:100,000 P50 S37 RUDKI — 1935'&&e.date_normalized==='1935'&&e.row_locator==='Wołoszcza — printed settlement count')||(e.archive_ref==='1910 official landholding supplement — Wołoszcza estates'&&e.event_type==='estate_directory'&&e.date_normalized==='1908-12-31'&&['Wołoszcza — 1904–1908 registered holder change','Wołoszcza, Zady — 1904–1908 registered holder change','Wołoszcza, Zapotok — 1904–1908 registered holder change'].includes(e.row_locator))||(e.archive_ref==='Gazeta Lwowska 1914 nr.106 — aggregate veterinary report'&&e.event_type==='livestock_disease_report'&&e.date_normalized==='1914-05-09'&&e.row_locator==='Sambor district — Świerzb u koni — local excerpt')||(e.archive_ref==='Gazeta Lwowska 1914 nr.113 — aggregate veterinary report'&&e.event_type==='livestock_disease_report'&&e.date_normalized==='1914-05-16'&&e.row_locator==='Sambor district — Wąglik — local excerpt')||(e.archive_ref==='Gazeta Lwowska 1914 nr.117 — aggregate veterinary report'&&e.event_type==='livestock_disease_report'&&e.date_normalized==='1914-05-23'&&e.row_locator==='Sambor district — Świerzb u koni — local excerpt')||(e.archive_ref==='Gazeta Lwowska 1914 nr.123 — aggregate veterinary report'&&e.event_type==='livestock_disease_report'&&e.date_normalized==='1914-05-30'&&e.row_locator==='Sambor district — Świerzb u koni — local excerpt')||(e.archive_ref==='Gazeta Lwowska 1914 nr.128 — aggregate veterinary report'&&e.event_type==='livestock_disease_report'&&e.date_normalized==='1914-06-06'&&e.row_locator==='Sambor district — Świerzb u koni — local excerpt')||(e.archive_ref==='Gazeta Lwowska 1914 nr.139 — aggregate veterinary report'&&e.event_type==='livestock_disease_report'&&e.date_normalized==='1914-06-20'&&e.row_locator==='Sambor district — Świerzb u koni — local excerpt')||(e.archive_ref==='Gazeta Lwowska 1913 nr.166 — aggregate veterinary report'&&e.event_type==='livestock_disease_report'&&e.date_normalized==='1913-07-19'&&e.row_locator==='Sambor district — Wąglik — local excerpt')||(e.archive_ref==='Gazeta Lwowska 1914 nr.133 — aggregate veterinary report'&&e.event_type==='livestock_disease_report'&&e.date_normalized==='1914-06-13'&&e.row_locator==='Sambor district — Świerzb u koni — local excerpt')||(e.archive_ref==='Gazeta Lwowska 1917 nr.249 — aggregate veterinary report'&&e.event_type==='livestock_disease_report'&&e.date_normalized==='1917-10-27'&&e.row_locator==='Sambor district — Pryszczyca — local excerpt')||(e.archive_ref==='Gazeta Samborska 1907 nr.9 — conscription schedule notice'&&e.event_type==='conscription_schedule_notice'&&e.date_normalized==='1907-04-05'&&e.row_locator==='Tegoroczny pobór wojskowy w Samborze — 5 kwietnia, local excerpt')||(e.archive_ref==='Gazeta Lwowska 1909 nr.220 — aggregate fiscal auction notice'&&e.event_type==='fiscal_auction_notice'&&e.date_normalized==='1909-09-16'&&e.row_locator==='Sambor fiscal notice L.29791/09, row 2')||(e.archive_ref==='Dziennik Ustaw 1934 Nr 48 poz. 423 — Wołoszcza administrative change'&&e.event_type==='administrative_boundary_change'&&e.date_normalized==='1934-06-15'&&e.row_locator==='Printed p. 765, § 1–3')||(e.archive_ref==='Dziennik Ustaw 1934 Nr 64 poz. 542 — Wołoszcza administrative change'&&e.event_type==='administrative_boundary_change'&&e.date_normalized==='1934-08-01'&&e.row_locator==='Printed p. 1120, § 1 item 12; § 2')||(e.archive_ref==='1968 History of Cities and Villages of the Ukrainian SSR — Voloshcha aggregate profile'&&e.event_type==='historical_village_profile'&&e.date_normalized==='1968'&&e.row_locator==='Printed p. 317, left column, Voloshcha entry'))&&!d.observations.some(o=>o.source_record_id===e.source_record_id)));for(const l of ['en','uk','pl','ru'])assert(translations[l].villageHistory&&translations[l].population_census);console.log('Village history: 1890 census scopes, 1921 aggregate and 1924 report, exact citations, no personless identity inflation, strict later-record exception, pagination and language labels.');

const byYear275=(year)=>ix.villageHistory({type:'population_census',year_from:year,year_to:year,limit:200}).entries;
assert.equal(byYear275(1869).length,2);assert.equal(byYear275(1880).length,3);assert.equal(byYear275(1900).length,5);
const mun1869=byYear275(1869).find(e=>e.locality_normalized.includes('Ortsgemeinde'));assert.equal(pf274(mun1869).population_present,'1553');assert.equal(pf274(mun1869).houses,'255');
const mun1880=byYear275(1880).find(e=>e.locality_normalized.includes('Gemeinde'));assert.equal(pf274(mun1880).population_present,'1607');assert.equal(pf274(mun1880).Zady_component_population,'210');
const mun1900=byYear275(1900).find(e=>e.locality_normalized.includes('Ortsgemeinde'));assert.equal(pf274(mun1900).population_present,'1956');assert.equal(pf274(mun1900).houses,'351');
const econ275=ix.villageHistory({type:'economic_census',year_from:1900,year_to:1900,limit:200});assert.equal(econ275.total,3);assert(econ275.entries.every(e=>!e.participants.length&&!e.house_number_original&&e.record.citation.startsWith('https://')));
const live275=econ275.entries.find(e=>e.locality_normalized.includes('municipality row 20'));assert.equal(pf274(live275).cattle,'1102');assert.equal(pf274(live275).horses,'416');assert.equal(pf274(live275).pigs,'not confidently legible');
const cad275=econ275.entries.find(e=>e.locality_normalized.includes('cadastral'));assert.equal(pf274(cad275).area_hectares,'4308');
for(const l of ['en','uk','pl','ru'])assert(translations[l].economic_census);
console.log('Five census years: verified scoped population, livestock, cadastral figures, exact citations and no invented identities.');

const pop1910=byYear275(1910);assert.equal(pop1910.length,1);assert.equal(pf274(pop1910[0]).population_present,'2309');assert.equal(pf274(pop1910[0]).publication_year,'1918');assert(!pop1910[0].participants.length);assert(pf274(pop1910[0]).preface_reference.endsWith('#page=2'));
const news276=d.events.filter(e=>e.event_type==='historical_newspaper_report');assert.equal(news276.length,2);
const newsObs276=d.observations.filter(o=>news276.some(e=>e.source_record_id===o.source_record_id));assert.equal(newsObs276.length,2);assert.equal(newsObs276[0].person_id,newsObs276[1].person_id);assert(newsObs276.some(o=>o.name_as_written==='Ludwig Brükmann'));
const newsGed276=gedcom(d,newsObs276[0].person_id);assert(newsGed276.includes('2 TYPE historical_newspaper_report (reported_person)'));assert(newsGed276.includes('2 DATE 10 JUL 1863'));assert(newsGed276.includes('2 DATE 29 DEC 1863'));assert(newsGed276.includes('Gazeta Narodowa'));
const newsProfile276=ix.profile(newsObs276[0].person_id);assert(newsProfile276.timeline.filter(e=>e.event_type==='historical_newspaper_report').every(e=>e.record.notes.includes('publication')&&e.record.citation.startsWith('https://')));
for(const l of ['en','uk','pl','ru'])assert(translations[l].historical_newspaper_report&&translations[l].reported_person);
console.log('1863 original newspaper testimony: separate dates and citations, one contextual identity, qualified 1856 estate directory and personless 1910 population.');

const e1856=d.records.find(r=>r.archive_ref==='1856 Galician provincial directory — estate holdings');assert(e1856);assert(e1856.notes.includes('heirs'));const w1856=d.observations.find(o=>o.source_record_id===e1856.id);assert(w1856);assert(!yrObs273.some(o=>o.person_id===w1856.person_id));

const idx277=['1868 Przemyśl gazetteer — Voloshcha and Zady','1897 Jan Bigo gazetteer — Voloshcha and Zady','1904 Jan Bigo gazetteer — Voloshcha and Zady'];
const rows277=d.records.filter(r=>idx277.includes(r.archive_ref));assert.equal(rows277.length,5);
const estate277=rows277.filter(r=>r.record_type==='estate_directory');assert.equal(estate277.length,3);
const getEst277=y=>estate277.find(r=>r.archive_ref.startsWith(String(y)));
const obs277=y=>d.observations.filter(o=>o.source_record_id===getEst277(y).id);
assert.equal(obs277(1868).length,1);assert.equal(obs277(1868)[0].name_as_written,'Bar. Brücksmann');assert(!yrObs273.some(o=>o.person_id===obs277(1868)[0].person_id));
assert.equal(sortedIds277(obs277(1897)).join(','),['b98d311e-9af5-58a5-a206-97444b2107d2','d7da88ff-9c4f-5d07-b509-e3fb2ce97624'].sort().join(','));
function sortedIds277(obs){return [...new Set(obs.map(o=>o.person_id))].sort()}
assert.equal(obs277(1904).length,1);assert.equal(obs277(1904)[0].person_id,'b98d311e-9af5-58a5-a206-97444b2107d2');
const derivative277=y=>byYear275(y).find(e=>idx277.includes(e.record.archive_ref));assert.equal(pf274(derivative277(1890)).population_present,'1745');assert.equal(pf274(derivative277(1900)).population_present,'1995');assert.equal(pf274(derivative277(1900)).publication_year,'1904');assert(derivative277(1900).record.notes.includes('no independent count'));
for(const id of ['b98d311e-9af5-58a5-a206-97444b2107d2','d7da88ff-9c4f-5d07-b509-e3fb2ce97624']){assert(ix.profile(id).timeline.some(e=>e.event_type==='estate_directory'&&e.date_normalized==='1897'));assert(gedcom(d,id).includes('2 DATE 1897'));}
assert(ix.profile('b98d311e-9af5-58a5-a206-97444b2107d2').timeline.some(e=>e.event_type==='estate_directory'&&e.date_normalized==='1904'));
console.log('Three gazetteers preserve unresolved 1868 holder, exact 1897/1904 ownership scopes, same historical persons, and derivative census counts.');

const r278=d.records.filter(r=>r.archive_ref==='1890 Pilat landholding register — Wołoszcza');assert.equal(r278.length,2);
const own278=r278.find(r=>r.row_locator.includes('registered owner'));const econ278=r278.find(r=>r.row_locator.includes('land use'));
assert(own278.citation.endsWith('#page=256'));assert(econ278.citation.endsWith('#page=257'));
const obs278=d.observations.filter(o=>r278.some(r=>r.id===o.source_record_id));assert.equal(obs278.length,1);assert.equal(obs278[0].person_id,'d9a7b2eb-8edc-529e-b2a4-66430135ec16');assert.equal(obs278[0].source_record_id,own278.id);
const estate278=ix.villageHistory({type:'estate_directory',year_from:1890,year_to:1890,limit:200}).entries.filter(e=>e.record.archive_ref==='1890 Pilat landholding register — Wołoszcza');assert.equal(estate278.length,2);
const economic278=estate278.find(e=>e.source_record_id===econ278.id);assert(!economic278.participants.length);const f278=pf274(economic278);assert.equal(f278.taverns,'2');assert.equal(f278.manorial_farms,'1');assert.equal(f278.area_total_morg,'1583');assert.equal(f278.area_total_square_fathoms,'20');assert.equal(f278.owner_row_citation,own278.citation);
assert(!d.house_observations.some(h=>r278.some(r=>r.id===h.record_id)));assert(ix.profile(obs278[0].person_id).timeline.some(e=>e.source_record_id===own278.id));assert(gedcom(d,obs278[0].person_id).includes('2 DATE 1890'));
console.log('1890 Pilat original estate register: facing page citations, same 1872 baroness identity, land-use and tax data, no manufactured house identifiers.');

const r279=d.records.filter(r=>r.archive_ref==='1905 official landholding register — Wołoszcza estates');assert.equal(r279.length,6);
const estate279=ix.villageHistory({type:'estate_directory',year_from:1903,year_to:1903,limit:200}).entries.filter(e=>e.record.archive_ref==='1905 official landholding register — Wołoszcza estates');assert.equal(estate279.length,6);assert(estate279.every(e=>e.date_normalized==='1903-12-31'&&e.date_precision==='day'&&!e.house_number_original));
for(const [num,total] of [['707','1399|21|42'],['710','885|48|14'],['708','21|88|9']]){
 const pair=estate279.filter(e=>pf274(e).court_register_number===num);assert.equal(pair.length,2);const owner=pair.find(e=>e.row_locator.includes('registered owner')),land=pair.find(e=>e.row_locator.includes('land use'));
 assert(owner.citation.endsWith('#page=176'));assert(land.citation.endsWith('#page=177'));assert.equal(pf274(land).area_total,total);assert.equal(owner.participants.length,1);assert(!land.participants.length);assert.equal(pf274(land).owner_row_citation,owner.citation);
 if(num!=='710')assert.equal(owner.participants[0].person_id,'d7da88ff-9c4f-5d07-b509-e3fb2ce97624');else assert.equal(owner.participants[0].name_as_written,'Jarzymowski Józef');
 assert(gedcom(d,owner.participants[0].person_id).includes('2 DATE 31 DEC 1903'));
}
const rud279=ix.villageHistory({type:'land_registry_notice',year_from:1893,year_to:1893,limit:200}).entries;assert.equal(rud279.length,1);const mead279=rud279[0];assert.equal(mead279.date_normalized,'1893-07-18');assert(!mead279.participants.length);const mf279=pf274(mead279);assert.equal(mf279.parcel_number_as_written,'lk. 1916');assert.equal(mf279.receiving_mortgage_register,'318');assert.equal(mf279.area_square_fathoms,'670');assert.equal(mf279.publication_date,'1893-08-30');assert.equal(mf279.edict_number,'9801');assert(mead279.citation.endsWith('#page=8'));
assert(!d.house_observations.some(h=>h.record_id===mead279.source_record_id||r279.some(r=>r.id===h.record_id)));for(const l of ['en','uk','pl','ru'])assert(translations[l].land_registry_notice);
console.log('Official 1903 estate registry and 1893 meadow notice: exact register/parcel identifiers, owner links, personless economics, no fabricated houses, and explicit dates and citations.');

const school280=ix.villageHistory({type:'school_funding_report',year_from:1903,year_to:1904,limit:200}).entries;assert.equal(school280.length,2);assert(school280.every(e=>!e.participants.length&&!e.house_number_original));
const press280=school280.find(e=>e.date_normalized==='1903-07-21'),audit280=school280.find(e=>e.date_normalized==='1904-07-23');assert(press280&&audit280);assert(press280.citation.endsWith('#page=2'));assert(audit280.citation.endsWith('#page=92'));
const fpress280=pf274(press280),faudit280=pf274(audit280);assert.equal(fpress280.grant_identity_key,faudit280.grant_identity_key);assert.equal(fpress280.amount_crowns,'600');assert.equal(faudit280.amount_crowns,'600');assert.equal(fpress280.grant_year,'1903');assert.equal(faudit280.grant_year,'1903');assert.equal(fpress280.corroborating_source,audit280.citation);assert.equal(faudit280.corroborating_source,press280.citation);assert(audit280.record.notes.includes('SAME 600-crown'));assert(!d.house_observations.some(h=>school280.some(e=>e.source_record_id===h.record_id)));for(const l of ['en','uk','pl','ru'])assert(translations[l].school_funding_report);
console.log('Two independently cited reports of one Zady school grant: shared grant identity, exact report dates, no invented construction date or building.');

const vet281=ix.villageHistory({type:'livestock_disease_report',year_to:1909,limit:200}).entries;assert.equal(vet281.length,4);assert.deepEqual(vet281.map(e=>e.date_normalized),['1891-09-03','1897-10-10','1897-11-17','1909-07-17']);assert(vet281.every(e=>!e.participants.length&&!e.house_number_original&&e.record.citation.startsWith('https://')&&pf274(e).report_window_end===e.date_normalized&&pf274(e).measure.includes('not onset')));assert.equal(pf274(vet281[0]).disease_as_written,'Zaraza pyskowa i racicowa');assert.equal(pf274(vet281[0]).locality_as_written,'Wołoszcza, Zady ad Wołoszcza');for(const e of vet281.slice(1,3)){assert.equal(pf274(e).disease_as_written,'Pomór świń');assert(e.record.notes.includes('distinct status snapshots'));assert(!pf274(e).affected_farmsteads)}const anthrax281=vet281[3];assert.equal(pf274(anthrax281).disease_as_written,'Wąglik');assert.equal(pf274(anthrax281).affected_farmsteads,'8');assert(anthrax281.record.notes.includes('not eight animals or people'));assert(anthrax281.citation.endsWith('#page=9'));assert(!d.house_observations.some(h=>vet281.some(e=>e.source_record_id===h.record_id)));for(const l of ['en','uk','pl','ru'])assert(translations[l].livestock_disease_report);console.log('Four original veterinary status reports, distinct snapshots, exact post-1906 aggregate exemption, and no person or numbered house attribution.');

const agri282=ix.villageHistory({type:'agricultural_association_directory',year_from:1921,year_to:1921,limit:200}).entries;assert.equal(agri282.length,2);assert(agri282.every(e=>e.date_normalized==='1921-12-31'&&!e.participants.length&&!e.house_number_original&&e.citation.endsWith('#page=123')&&pf274(e).section_date_citation.endsWith('#page=85')&&pf274(e).publication_year==='1922'));assert.deepEqual(agri282.map(e=>pf274(e).list_position).sort(),['40','41']);assert.deepEqual(agri282.map(e=>pf274(e).locality_as_written).sort(),['Wołoszcza','Zady']);assert(agri282.every(e=>e.record.notes.includes('list position, not a house number')));assert(!d.house_observations.some(h=>agri282.some(e=>e.source_record_id===h.record_id)));for(const l of ['en','uk','pl','ru'])assert(translations[l].agricultural_association_directory);console.log('Two distinct agricultural circles listed as of 1921-12-31, exact section date and local row, no inferred membership or house.');

const tax283=ix.villageHistory({type:'fiscal_auction_notice',year_from:1910,year_to:1912,limit:200}).entries;assert.equal(tax283.length,3);assert(tax283.every(e=>!e.participants.length&&!e.house_number_original&&e.record.notes.includes('neither realized tax revenue nor winning bid')&&e.locality_original==='Łąka-Wołoszcza'));const oldTax283=tax283.find(e=>e.date_normalized==='1910-10-29');assert.equal(pf274(oldTax283).starting_bid_crowns,'450');assert.equal(pf274(oldTax283).deposit_crowns,'45');assert.equal(pf274(oldTax283).proposed_lease_end,'1913-12-31');const tax1912283=tax283.filter(e=>e.date_normalized==='1912-09-30');assert.deepEqual(tax1912283.map(e=>pf274(e).starting_bid_crowns).sort(),['1572','367']);assert(tax1912283.every(e=>pf274(e).proposed_lease_start==='1913-01-01'));const med283=ix.villageHistory({type:'medical_district_notice',limit:200}).entries;assert.equal(med283.length,1);assert.equal(med283[0].date_normalized,'1911-07-22');assert.equal(pf274(med283[0]).district_ruling_date,'1892-08-09');assert.equal(pf274(med283[0]).annual_salary_crowns,'1000');assert.equal(pf274(med283[0]).annual_travel_allowance_crowns,'600');assert.equal(pf274(med283[0]).seat_as_written,'Łąka');assert(!med283[0].participants.length&&!med283[0].house_number_original);assert(!d.house_observations.some(h=>[...tax283,...med283].some(e=>e.source_record_id===h.record_id)));for(const l of ['en','uk','pl','ru'])assert(translations[l].fiscal_auction_notice&&translations[l].medical_district_notice);console.log('Three fiscal starting bids and public medical district vacancy, exact historical dates, local aggregate scope, no actual awards or appointments inferred.');

const fiscal284=ix.villageHistory({type:'fiscal_auction_notice',year_from:1877,year_to:1878,limit:200}).entries;assert.equal(fiscal284.length,2);assert(fiscal284.every(e=>e.locality_original==='Wołoszcza'&&!e.participants.length&&!e.house_number_original&&e.record.notes.includes('No actual award')));assert.deepEqual(fiscal284.map(e=>pf274(e).starting_bid_florins).sort(),['61','66']);assert(fiscal284.every(e=>!pf274(e).starting_bid_crowns));
const electoral284=ix.villageHistory({type:'landholding_voter_roll',year_from:1878,year_to:1878,limit:200}).entries;assert.equal(electoral284.length,2);const zady284=electoral284.find(e=>e.locality_original==='Majnicz i Zady'),dia284=electoral284.find(e=>e.locality_original==='Wołoszcza');assert.equal(zady284.participants.length,5);assert.equal(dia284.participants.length,1);assert(zady284.record.notes.includes('do not infer'));const obs284=ix.roleRows.get(zady284.id),diaObs284=ix.roleRows.get(dia284.id);assert.equal(obs284.filter(o=>o.age_literal==='małoletni').length,3);assert(obs284.some(o=>o.person_id==='b98d311e-9af5-58a5-a206-97444b2107d2'));assert(diaObs284.some(o=>o.person_id==='d7da88ff-9c4f-5d07-b509-e3fb2ce97624'));assert(electoral284.every(e=>e.record.citation.endsWith('#page=9')&&!e.house_number_original));console.log('1877–78 fiscal auctions and electoral roll: original florin reserves, collective estate group and explicit minors, supported prior identities retained.');

const parish285=ix.villageHistory({type:'parish_directory',year_from:1868,year_to:1868,limit:200}).entries;assert.equal(parish285.length,1);const parishEvent285=parish285[0],parishFields285=pf274(parishEvent285);assert.equal(parishFields285.directory_year,'1868');assert.equal(parishFields285.publication_year,'1867');assert.equal(parishFields285.mother_church_greek_catholics,'1203');assert.equal(parishFields285.daughter_church_greek_catholics,'242');assert.equal(parishFields285.total_parish_greek_catholics,'1445');assert.equal(parishFields285.priest_ordination_year,'1846');assert(parishEvent285.record.citation.includes('pg=PA83'));assert.equal(parishEvent285.house_number_original,null);const priest285=parishEvent285.participants.find(o=>o.role==='parish_priest'),patron285=parishEvent285.participants.find(o=>o.role==='parish_patron');assert.equal(priest285.person_id,'a3d6c440-e7cf-5e91-bd0a-35d5e20d246d');assert.equal(d.redirects['da1ed41a-979c-5b56-af09-08d44a852ee0'],priest285.person_id);assert.notEqual(patron285.person_id,'9f6d8da4-8e10-5eb3-bf78-3a8e0af0d38f');assert(ix.profile(priest285.person_id).timeline.some(e=>e.event_type==='school_administration'));assert(ix.profile(priest285.person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1888-02-11'));assert(!ix.profile(priest285.person_id).timeline.some(e=>e.event_type==='birth'&&e.date_normalized?.startsWith('1823')));console.log('1868 directory: verified date/publication distinction, exact church population scopes, independent local priest identity and deferred patron correlation.');

// Two separately bound editions, two independent school/parish entries in each.
const dirs286=['Przemyśl Greek Catholic directory 1856 — Voloshcha entry','Przemyśl Ruthenian school directory 1856 — Voloshcha entry','Przemyśl Greek Catholic directory 1862 — Voloshcha entry','Przemyśl Ruthenian school directory 1862 — Voloshcha entry'];
const dr286=dirs286.map(ref=>{const rs=d.records.filter(r=>r.archive_ref===ref);assert.equal(rs.length,1);const r=rs[0];const es=d.events.filter(e=>e.source_record_id===r.id);assert.equal(es.length,1);return ix.villageHistory({type:es[0].event_type,year_from:Number(es[0].date_normalized),year_to:Number(es[0].date_normalized),limit:200}).entries.find(e=>e.source_record_id===r.id);});
assert(dr286.every(e=>e.date_precision==='year'&&!e.house_number_original));assert.deepEqual(dr286.map(e=>e.date_normalized),['1856','1856','1862','1862']);assert.deepEqual(dr286.map(e=>e.participants.length),[3,1,2,1]);
for(const [i,pg] of ['PA93','RA1-PA23','PA85','RA1-PA24'].entries())assert(dr286[i].record.citation.includes('pg='+pg));
const [p56,s56,p62,s62]=dr286;assert.deepEqual([pf274(p56).combined_mother_parish_Zady_population,pf274(p56).Majnycz_greek_catholic_population,pf274(p56).total_parish_greek_catholic_population],['1116','225','1341']);assert.deepEqual([pf274(p62).combined_mother_parish_Zady_population,pf274(p62).Majnycz_greek_catholic_population,pf274(p62).total_parish_greek_catholic_population],['1085','222','1307']);
assert.equal(pf274(s56).school_pupils_reported,'12');assert.equal(pf274(s56).annual_pay_silver_florins,'32');assert.equal(pf274(s56).annual_pay_kreuzer_as_written,'[blank]');assert.deepEqual([pf274(s62).school_eligible_reported,pf274(s62).school_attending_reported,pf274(s62).annual_pay_austrian_florins,pf274(s62).annual_pay_kreuzer],['142','24','66','78']);
const priest286=e=>e.participants.find(o=>o.role==='parish_priest').person_id;assert.equal(priest286(p56),priest285.person_id);assert.equal(priest286(p62),priest285.person_id);assert.equal(pf274(p56).priest_birth_year,'1823');assert.equal(pf274(p62).priest_ordination_year,'1846');assert(!ix.profile(priest286(p62)).timeline.some(e=>e.event_type==='birth'&&e.date_normalized?.startsWith('1823')));
assert(p56.participants.some(o=>o.role==='parish_patron'&&o.person_id==='9f6d8da4-8e10-5eb3-bf78-3a8e0af0d38f'));assert.equal(p62.participants.find(o=>o.role==='parish_patron').person_id,'9f6d8da4-8e10-5eb3-bf78-3a8e0af0d38f');assert.equal(s56.participants[0].role,'school_cantor');assert.equal(s56.participants[0].person_id,'a06e1954-7018-555b-a1c0-12bcfd465684');assert.equal(s62.participants[0].role,'school_adjunct');assert(s62.record.notes.includes('qualified'));assert(!d.house_observations.some(h=>dr286.some(e=>e.source_record_id===h.record_id)));for(const l of ['en','uk','pl','ru'])assert(translations[l].school_cantor);
console.log('1856 and 1862 parish/school entries: exact separate title citations, population scopes, attendance and pay denominations, identity context and qualified name reading.');

const p39=ix.villageHistory({type:'parish_directory',year_from:1839,year_to:1839,limit:200}).entries.find(e=>e.record.archive_ref==='Przemyśl Greek Catholic directory 1839 — Voloshcha entry'),p41=ix.villageHistory({type:'parish_directory',year_from:1841,year_to:1841,limit:200}).entries.find(e=>e.record.archive_ref==='Przemyśl Greek Catholic directory 1841 — Voloshcha entry');
assert(p39&&p41);assert(p39.record.citation.includes('pg=PA85')&&p41.record.citation.includes('pg=PA88'));assert.deepEqual([pf274(p39).combined_mother_parish_Zady_population,pf274(p39).Majnycz_greek_catholic_population,pf274(p39).total_parish_greek_catholic_population],['990','264','1254']);
assert.deepEqual([pf274(p41).combined_mother_parish_Zady_population,pf274(p41).Majnycz_greek_catholic_population,pf274(p41).total_parish_greek_catholic_population_as_printed],['1018','212','1250']);
const calc287=d.fields.find(f=>f.record_id===p41.source_record_id&&f.field_key==='total_parish_greek_catholic_population_calculated');assert(calc287);assert.equal(calc287.value_normalized,'1230');assert.equal(calc287.value_as_written,null);assert.equal(calc287.verification,'qualified');assert(p41.record.notes.includes('conflicts'));
for(const e of [p39,p41]){assert.equal(e.date_precision,'year');assert(!e.house_number_original);assert.equal(e.participants.length,2);assert.equal(e.participants.find(o=>o.role==='parish_priest').person_id,'44b59f11-2912-5698-a60f-12c32c3b14d0');assert.equal(e.participants.find(o=>o.role==='parish_patron').person_id,'63b80329-43cb-5f6d-af39-971977736530');assert.equal(pf274(e).priest_birth_year,'1772');assert.equal(pf274(e).priest_ordination_year,'1802');}
assert(!d.house_observations.some(h=>[p39,p41].some(e=>h.record_id===e.source_record_id)));assert(!ix.profile('44b59f11-2912-5698-a60f-12c32c3b14d0').timeline.some(e=>e.event_type==='birth'&&e.date_normalized?.startsWith('1772')));console.log('1839 and 1841 original parish directories: exact regional scopes and continued identities, independent printed and calculated 1841 total.');

const p59=ix.villageHistory({type:'parish_directory',year_from:1859,year_to:1859,limit:200}).entries.find(e=>e.record.archive_ref==='Przemyśl Greek Catholic directory 1859 — Voloshcha entry'),s59=ix.villageHistory({type:'school_directory',year_from:1859,year_to:1859,limit:200}).entries.find(e=>e.record.archive_ref==='Przemyśl Ruthenian school directory 1859 — Voloshcha entry');
assert(p59&&s59);assert(p59.record.citation.includes('page=96')&&s59.record.citation.includes('page=203'));assert.deepEqual([pf274(p59).combined_mother_parish_Zady_population,pf274(p59).Majnycz_greek_catholic_population,pf274(p59).total_parish_greek_catholic_population],['1013','212','1225']);assert.equal(pf274(p59).priest_birth_year,'1823');assert.equal(pf274(p59).priest_ordination_year,'1844');assert.equal(d.fields.find(f=>f.record_id===p59.source_record_id&&f.field_key==='priest_ordination_year').verification,'qualified');assert(p59.record.notes.includes('conflicts'));
assert.equal(p59.participants.find(o=>o.role==='parish_priest').person_id,priest285.person_id);assert.deepEqual(p59.participants.filter(o=>o.role==='parish_patron').map(o=>o.person_id).sort(),['6ee38dde-3bd8-5fcf-8daa-43cc367a4b50','9f6d8da4-8e10-5eb3-bf78-3a8e0af0d38f']);
assert.deepEqual([pf274(s59).school_eligible_reported,pf274(s59).school_attending_reported,pf274(s59).annual_pay_austrian_florins,pf274(s59).annual_pay_kreuzer],['168','42','66','78']);assert.equal(s59.participants.length,1);assert.equal(s59.participants[0].role,'school_adjunct');assert.equal(s59.participants[0].person_id,'56beb52c-3d1b-51d8-9b5f-1c7049846571');assert(ix.profile(s59.participants[0].person_id).timeline.some(e=>e.event_type==='marriage'&&e.date_normalized==='1852-11-21'));
assert([p59,s59].every(e=>e.date_precision==='year'&&!e.house_number_original));assert(!d.house_observations.some(h=>[p59,s59].some(e=>h.record_id===e.source_record_id)));console.log('1859 Polona original parish and school records: conflicting ordination year retained, original scan links, same 1852 parish school teacher, separate attendance and payment figures.');

// Roman Catholic marriage leaves 1871–76, census locality qualified.
const roman3592=d.records.filter(r=>r.archive_ref==='TsDIAL 618/2/3592 — Voloshcha Roman Catholic marriages and deaths'&&r.record_type==='marriage');
assert.equal(roman3592.length,110);
for(const [anchor,n] of [["1654815",3],["1654828",6],["1654784",6],["1654806",6],["1654820",6],["1654838",4],["1654816",4],["1654777",4],["1654848",5],["1654780",5],["1654822",6],["1654833",8]])assert.equal(roman3592.filter(r=>r.citation.includes('file-'+anchor)).length,n);
const roman3592Events=d.events.filter(e=>roman3592.some(r=>r.id===e.source_record_id));
assert.equal(roman3592Events.filter(e=>e.event_type==='marriage').length,110);
assert(roman3592Events.every(e=>!e.house_number_original&&e.date_normalized.slice(0,4)<='1906'));
const r3592third=roman3592Events.find(e=>e.date_normalized==='1871-10-31');
assert(d.observations.some(o=>o.source_record_id===r3592third.source_record_id&&o.role==='bride_prior_spouse'&&o.name_as_written.includes('Onuphrium Spadar')));
assert(d.relationships.some(r=>r.record_id===r3592third.source_record_id&&r.predicate==='former_spouse_of'));
const cert3592=roman3592Events.filter(e=>e.event_type==='banns_attestation');
assert.equal(cert3592.length,1);assert.equal(cert3592[0].date_normalized,'1872-11-10');
assert(roman3592Events.some(e=>e.source_record_id===cert3592[0].source_record_id&&e.event_type==='marriage'&&e.date_normalized==='1872'&&e.date_precision==='year'));
const curate3592=d.observations.filter(o=>roman3592.some(r=>r.id===o.source_record_id)&&o.role==='marriage_officiant_reference'&&o.name_as_written.includes('Filar'));
assert.equal(curate3592.length,43);assert.equal(new Set(curate3592.map(o=>o.person_id)).size,1);
assert(d.observations.some(o=>o.source_record_id===cert3592[0].source_record_id&&o.role==='marriage_officiant_reference'&&o.person_id==='a3d6c440-e7cf-5e91-bd0a-35d5e20d246d'));
const brideAlias3592=d.observations.find(o=>roman3592.some(r=>r.id===o.source_record_id)&&o.role==='bride'&&o.name_as_written.includes('alias Pinczak'));assert(brideAlias3592);
assert(!d.house_observations.some(h=>roman3592.some(r=>r.id===h.record_id)));
console.log('Roman Catholic 3592: 110 marriages, separate banns certificate, explicit alias, exact citations, clergy identities and qualified house labels.');
const match3592=(date,role,pid)=>assert(d.observations.some(o=>o.role===role&&o.person_id===pid&&roman3592Events.some(e=>e.source_record_id===o.source_record_id&&e.event_type==='marriage'&&e.date_normalized===date)));
match3592('1875-11-21','groom','824c796b-6037-5416-8ee5-10bf88c3aac3');
match3592('1875-11-21','bride','40aca058-d61d-57f3-b51a-97f59344c59f');
match3592('1875-11-07','groom','2dadf079-0096-5eef-abe3-809fc1155545');
match3592('1875-11-07','bride','4cd83eea-c6aa-5ab9-8986-4e36e2968898');
match3592('1875-11-14','groom','1720b693-6c49-5c72-977a-0110f101f9b9');
match3592('1875-11-14','bride','b41e6328-dd81-529d-bd05-0eb7e1fdb965');

const blood3592=roman3592Events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1879-11-25');
assert(blood3592);assert(d.relationships.some(r=>r.record_id===blood3592.source_record_id&&r.predicate==='documented_consanguinity_with'));assert(d.fields.some(f=>f.record_id===blood3592.source_record_id&&f.field_key==='dispensation_literal'&&f.value_as_written.includes('consanguinitatis')));
for(const l of ['en','uk','pl','ru'])assert(translations[l].documented_consanguinity_with);
const twinsWitness3592=roman3592Events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1877-11-05');
const sameWitness3592=d.observations.filter(o=>o.source_record_id===twinsWitness3592.source_record_id&&o.role==='witness'&&o.name_as_written==='Andreas Necypor');assert.equal(sameWitness3592.length,2);assert.equal(new Set(sameWitness3592.map(o=>o.person_id)).size,2);
const topolska3592=roman3592Events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1878-02-17');assert(d.observations.some(o=>o.source_record_id===topolska3592.source_record_id&&o.role==='witness'&&o.person_id==='a3d6c440-e7cf-5e91-bd0a-35d5e20d246d'));
const maternal3592=roman3592Events.find(e=>e.event_type==='marriage'&&e.date_normalized==='1880-10-24');assert(!d.observations.some(o=>o.source_record_id===maternal3592.source_record_id&&['bride_father','groom_father'].includes(o.role)));
match3592('1876-11-06','groom','d8977d5d-a7a6-54ca-9d9d-8260c8515715');
match3592('1876-11-06','bride','740fa811-9908-5e84-93b7-b7fe7f86700b');
match3592('1877-11-05','groom','f1665384-9cfd-5677-98c4-9498774897a9');
match3592('1877-11-05','bride','60a4c8c8-37ab-51e4-9d8f-73b514d19af2');
match3592('1885-11-22','bride','5983826e-3851-5dcf-a352-0a7810bc9d86');
match3592('1885-11-22','bride_prior_spouse','6cadc178-f2db-5e3e-b331-bb47135ab0d5');
const caecilia3592=d.records.find(r=>r.archive_ref==='TsDIAL 201/4a/7873 — Voloshcha Roman Catholic births'&&r.citation.includes('file-1806834')&&r.notes.includes('Enlarged rotated original'));
assert(caecilia3592);
assert(d.observations.some(o=>o.source_record_id===caecilia3592.id&&o.role==='mother'&&o.name_as_written.includes('Makarewicz')&&o.person_id==='60a4c8c8-37ab-51e4-9d8f-73b514d19af2'));
assert(d.observations.some(o=>o.source_record_id===caecilia3592.id&&o.role==='maternal_grandmother_reference'&&o.name_as_written==='Rosaliae Herzyk'));

const v291obs=(id,role)=>d.observations.filter(o=>o.source_record_id===id&&o.role===role);
const v291event=(id)=>roman3592Events.find(e=>e.source_record_id===id&&e.event_type==='marriage');
const mk1777='39357b71-32f8-50f5-bb15-51e8e72134c6',mk1887='37a642e2-591b-5f6c-a027-6d2340f724e4';
assert.equal(v291obs(mk1777,'bride_mother')[0].name_as_written,'Rosaliae Herzyk');
assert.equal(v291obs(mk1777,'bride_mother')[0].person_id,v291obs(mk1887,'bride_mother')[0].person_id);
assert.equal(v291obs(mk1777,'bride_father')[0].person_id,v291obs(mk1887,'bride_father')[0].person_id);
assert.notEqual(v291obs(mk1777,'bride')[0].person_id,v291obs(mk1887,'bride')[0].person_id);
assert(d.fields.some(f=>f.record_id===mk1777&&f.field_key==='bride_mother'&&f.value_as_written==='Rosaliae Herzyk'));
const nov291=v291event('317c3a36-0708-5a43-bdf2-5ba6777cf6a1');
assert.equal(nov291.date_normalized,'1889-11');assert.equal(nov291.date_precision,'month');assert(nov291.date_original.includes('possibly 15a'));
const c291=d.observations.filter(o=>roman3592.some(r=>r.id===o.source_record_id)&&o.role==='marriage_officiant_reference');
for(const [nm,n,id] of [['Fulgentius Michalewicz',5,'c3634a9c-44c1-5384-b011-9bb97c9b6221'],['Joannes Kisielewicz',61,'9f1cec30-f7b0-5eb3-b9d5-771956caaac5']]) {
 const obs=c291.filter(o=>o.name_as_written===nm);assert.equal(obs.length,n);assert(obs.every(o=>o.person_id===id));
}
const gabA=roman3592Events.find(e=>e.date_normalized==='1889-06-11'),gabB=roman3592Events.find(e=>e.date_normalized==='1889-07-14');
assert.equal(v291obs(gabA.source_record_id,'bride')[0].name_as_written,'Catharina Gabryn');
assert.equal(v291obs(gabB.source_record_id,'groom')[0].name_as_written,'Joannes Gabrysz');
assert.equal(v291obs(gabA.source_record_id,'bride_father')[0].person_id,v291obs(gabB.source_record_id,'groom_father')[0].person_id);
assert.equal(v291obs(gabA.source_record_id,'bride_mother')[0].person_id,v291obs(gabB.source_record_id,'groom_mother')[0].person_id);
assert.notEqual(v291obs(gabA.source_record_id,'bride')[0].person_id,v291obs(gabB.source_record_id,'groom')[0].person_id);
const blood291=roman3592Events.find(e=>e.date_normalized==='1890-07-13');assert(blood291);assert(d.relationships.some(r=>r.record_id===blood291.source_record_id&&r.predicate==='documented_consanguinity_with'));assert(d.fields.some(f=>f.record_id===blood291.source_record_id&&f.field_key==='dispensation_literal'&&f.value_as_written.includes('IV°')));
console.log('Roman Catholic 3592 1886–90: original corrected readings, two shared-parent groups, month-only uncertainty, fourth-degree dispensation, exact clergy.');

// All original marriage entries through the publication cutoff, with cross-register identities.
for(const [anchor,count] of [["1654803", 8], ["1654859", 6], ["1654810", 6], ["1654818", 6], ["1654846", 6], ["1654854", 6], ["1654853", 5], ["1654847", 4]])assert.equal(roman3592.filter(r=>r.citation.includes('file-'+anchor)).length,count);
const v292get=(date,name)=>roman3592Events.find(e=>e.date_normalized===date&&e.event_type==='marriage'&&d.observations.some(o=>o.source_record_id===e.source_record_id&&['bride','groom'].includes(o.role)&&o.name_as_written===name));
const v292role=(event,role)=>v291obs(event.source_record_id,role)[0].person_id;
const v292stup=[v292get('1891-02-08','Magdalena Stupnicka'),v292get('1891-10-27','Joannes Stupnicki'),v292get('1894-11-20','Francisca Stupnicka'),v292get('1897-11-21','Maria Stupnicka')];
assert(v292stup.every(Boolean));assert.equal(new Set(v292stup.map((e,i)=>v292role(e,i===1?'groom_father':'bride_father'))).size,1);assert.equal(new Set(v292stup.map((e,i)=>v292role(e,i===1?'groom_mother':'bride_mother'))).size,1);assert.equal(new Set(v292stup.map((e,i)=>v292role(e,i===1?'groom':'bride'))).size,4);
const doro=v292stup[2];assert.equal(v292role(doro,'groom'),'b1d5545b-54a4-54d2-91d3-cd5deffdb95f');assert.equal(v292role(doro,'bride'),'060aebcf-1ad5-51df-85cd-1fd2f9cfc323');
const coelia=v292get('1894-02-04','Coelia Wozniak [?]');assert(coelia);assert.equal(v292role(coelia,'bride'),'2c0e75c5-d2f2-59d6-bc52-947e3ac6115d');
const euph=v292get('1900-02-20','Euphrosina (Rosalia) Iwanciow');assert(euph);assert(ix.profile(v292role(euph,'bride')).names.some(n=>n.kind==='other_alias'&&n.name==='Rosalia Iwanciow'));
const pre= v292get('1903-02-10','Anna Puniawska'),post=v292get('1906-11-13','Anna Puniawska');assert(pre&&post);assert.equal(v292role(pre,'bride'),v292role(post,'bride'));assert.equal(v292role(pre,'groom'),v292role(post,'bride_prior_spouse'));
const disp292=v292get('1903-11-24','Joannes Badecki');assert(disp292);assert(d.relationships.some(r=>r.record_id===disp292.source_record_id&&r.predicate==='documented_consanguinity_with'));assert(Object.fromEntries(d.fields.filter(f=>f.record_id===disp292.source_record_id).map(f=>[f.field_key,f.value_as_written])).dispensation_literal.includes('quarto mixto cum tertio'));assert(Object.fromEntries(d.fields.filter(f=>f.record_id===disp292.source_record_id).map(f=>[f.field_key,f.value_as_written])).age_impediment_literal.includes('defectu aetatis'));
for(const e of roman3592Events.filter(e=>d.fields.some(f=>f.record_id===e.source_record_id&&f.field_key==='widowhood_dispensation_literal')))assert(!d.relationships.some(r=>r.record_id===e.source_record_id&&r.predicate==='documented_consanguinity_with'));
assert(roman3592Events.every(e=>e.date_normalized.slice(0,4)<='1906'));
console.log('Roman Catholic 3592 through 1906: 47 additional marriages, four siblings and exact parental identity, explicit legitimation, observed given alias, widow remarriage and historical dispensations.');


const rd293=d.records.filter(r=>r.archive_ref==='TsDIAL 618/2/3592 — Voloshcha Roman Catholic marriages and deaths'&&r.record_type==='death');
const re293=d.events.filter(e=>rd293.some(r=>r.id===e.source_record_id));
assert.equal(rd293.length,303);assert.equal(re293.filter(e=>e.event_type==='death').length,303);assert.equal(re293.filter(e=>e.event_type==='burial').length,300);
assert.equal(upgradeByAnnotation293.size,114);
for(const [k,m] of Object.entries(deathUpgrade293)){const e=d.events.find(e=>e.id===m.event_id);assert(e&&rd293.some(r=>r.id===e.source_record_id));assert(d.record_equivalence.some(x=>x.comparison_record_id===m.annotation_record_id&&x.original_record_id===e.source_record_id));assert.equal(role145(e,'deceased'),d.redirects[m.deceased_person_id]||m.deceased_person_id);const p=ix.profile(role145(e,'deceased'));assert.equal(p.timeline.filter(t=>t.event_type==='death'&&t.date_normalized===e.date_normalized).length,1);assert.equal(p.timeline.filter(t=>t.event_type==='burial'&&t.source_record_id===e.source_record_id).length,1);}
const refined293=d.events.find(e=>e.id==='f87f065f-4a2d-5074-82e0-5a34f20643bc');assert.equal(refined293.date_normalized,'1881-05-02');assert.equal(refined293.date_precision,'day');assert.equal(refined293.house_number_original,'19');
const r293=(p,row)=>rd293.find(r=>r.page_locator===`Image ${p}`&&r.row_locator===row);
const e293=(p,row,type='death')=>re293.find(e=>e.source_record_id===r293(p,row).id&&e.event_type===type);
for(const [page,row] of [[49,'right row 3'],[53,'left row 1'],[53,'right row 2']])assert(!r293(page,row));
const priest293=e293(54,'right row 2'),pb293=e293(54,'right row 2','burial');assert.equal(priest293.date_normalized,'1886-01-31');assert.equal(pb293.date_normalized,'1886-02-03');assert(!priest293.house_number_original);assert.equal(role145(priest293,'deceased'),'d898aa53-7f3f-5c67-b89f-bfbb4e2efa13');assert.equal(role145(pb293,'deceased'),role145(priest293,'deceased'));assert(d.observations.some(o=>o.event_id===pb293.id&&o.role==='burial_officiant_reference'&&o.name_as_written.includes('Ignatius Terlecki')));
const allpriest293=d.observations.filter(o=>rd293.some(r=>r.id===o.source_record_id)&&o.role==='burial_officiant_reference'&&o.name_as_written==='Jacobus Tilar [qualified]');assert(allpriest293.length>90&&allpriest293.every(o=>o.person_id===role145(priest293,'deceased')));
const h293=e293(50,'left row 2');assert.equal(h293.house_number_original,'38;131');assert.deepEqual(d.house_observations.filter(o=>o.event_id===h293.id).map(o=>o.number_literal).sort(),['131','38']);assert(!e293(50,'left row 2','burial').house_number_original);
const baby293=e293(51,'right row 7'),anna293=e293(51,'right row 8');assert.equal(baby293.date_normalized,'1881-02-21');assert.equal(anna293.date_normalized,'1881-02-23');assert.equal(role145(baby293,'father'),role145(anna293,'spouse'));assert(d.relationships.some(x=>x.subject_person_id===role145(anna293,'deceased')&&x.object_person_id===role145(baby293,'deceased')&&x.predicate==='mother_of'));assert.notEqual(role145(baby293,'deceased'),role145(anna293,'deceased'));
const distinct293a=e293(50,'left row 9'),distinct293b=e293(51,'left row 8');assert.notEqual(role145(distinct293a,'deceased'),role145(distinct293b,'deceased'));
const bad293a=e293(53,'right row 6'),bad293b=e293(54,'right row 5');assert.notEqual(role145(bad293a,'deceased'),role145(bad293b,'deceased'));
const gd293=gedcom(d,role145(baby293,'deceased'));const babyGed293=gd293.split(/\r?\n0 /).find(x=>x.includes('1 UID '+role145(baby293,'deceased')));assert(babyGed293);assert.equal((babyGed293.match(/^1 DEAT$/gm)||[]).length,1);assert.equal((babyGed293.match(/^1 BURI$/gm)||[]).length,1);assert(gd293.includes('file-1654827'));assert(gd293.includes('file-1806639'));
for(const l of ['en','uk','pl','ru'])assert(translations[l].burial_officiant_reference);
console.log('Roman 3592 deaths: 303 valid death entries, 300 burials, 114 preserved event identities including refined/corrected dates, separate house designations, same named priest, family relationships and source-linked GEDCOM; four cancelled/outside rows excluded from public events.');

for(const [id,date,old] of [['e107f507-d8e4-5f16-839a-b3eecd0b0295','1875-01-21','4db8bf7c-9aed-5c19-8b9d-8553f6c84334'],['f41c006f-1a7b-5f77-991d-b6a2a41cafe4','1883-02-03','b8963a35-6bf2-55a5-889f-d3ba96811d98']]){const ev=d.events.find(e=>e.id===id);assert.equal(ev.date_normalized,date);assert(ix.records.get(old).fields.some(f=>f.field_key==='earlier_qualified_death_reading'&&f.verification==='uncertain'));assert(d.record_equivalence.some(x=>x.comparison_record_id===old&&x.original_record_id===ev.source_record_id));}


// Original 1886–1893 death register: each re-read margin remains citable.
for(const [p,row,date] of [[143,'left row 3','1887-06-04'],[144,'left row 4','1888-12-10'],[147,'right page 139 row 3','1889-07-29'],[148,'left row 5','1890-06-28'],[143,'left row 5','1890-10-21'],[142,'right row 2','1890-11-26'],[152,'left row 5','1892-04-26'],[152,'left row 6','1892-09-02'],[136,'left row 1','1892-10-04']]){
 const ann=da270.find(r=>r.page_locator===`Image ${p}`&&r.row_locator===row+' death annotation');assert(ann);const ev=deathForAnnotation293(ann);assert.equal(ev.date_normalized,date);assert.equal(ev.date_precision,'day');assert(ix.records.get(ann.id).fields.some(f=>f.field_key==='earlier_qualified_death_reading'));
}
const fireMaria294=d.events.find(e=>e.id==='968f8400-79aa-5faa-8cac-2a7b3d311fa7');assert(fireMaria294);assert.equal(fireMaria294.date_normalized,'1890-08-29');
const firePerson294=role145(fireMaria294,'deceased');assert.equal(d.events.filter(e=>e.event_type==='death'&&role145(e,'deceased')===firePerson294).length,1);assert(!d.events.some(e=>e.source_record_id===fireMaria294.source_record_id&&e.event_type==='burial'));assert(d.record_equivalence.some(q=>q.original_record_id===fireMaria294.source_record_id));
const still294=rd293.find(r=>r.page_locator==='Image 58'&&r.exact_transcription.includes('non viva proles'));assert(still294);assert.equal(re293.filter(e=>e.source_record_id===still294.id&&e.event_type==='death').length,1);assert(!re293.some(e=>e.source_record_id===still294.id&&e.event_type==='burial'));
console.log('Original 1886–1893 deaths: nine corrected margins, preserved date disagreements and identifiers, separately cited fire victim, unnamed stillbirth without invented burial.');

const newborn294=d.events.find(e=>e.id==='d66444d0-b2f9-5b82-b6e1-b523e6fcc48c');assert.equal(newborn294.date_normalized,'1891-05');assert.equal(newborn294.date_precision,'month');assert(ix.records.get(newborn294.source_record_id).fields.some(f=>f.field_key==='baptism_day_conflict'&&f.verification==='qualified'));assert.equal(role145(newborn294,'child'),role145(e293(57,'right row 4'),'deceased'));

// Original Roman Catholic death register through July 1906: all local rows,
// a separate contemporary certificate, and precise cross-register identities.
assert.equal(rd293.filter(r=>Number(r.page_locator.split(' ').at(-1))>=59).length,123);
assert(!rd293.some(r=>r.page_locator==='Image 64'&&['left row 1','left row 2','left row 3','left row 4'].includes(r.row_locator)));
assert(!d.records.some(r=>r.record_type==='regional_obituary'));
assert(!re293.some(e=>e.date_normalized&&e.date_normalized>'1906-12-31'));
const cert295=d.records.find(r=>r.id==='1e83bc41-4d8d-56b4-8118-213df31ad5b5');assert(cert295&&cert295.record_type==='medical_death_certificate');
const target295=e293(59,'left row 5');assert.equal(target295.date_normalized,'1894-11-25');
assert(d.record_equivalence.some(r=>r.comparison_record_id===cert295.id&&r.original_record_id===target295.source_record_id));
assert(ix.records.get(cert295.id).fields.some(f=>f.field_key==='burial_permission_date'&&f.value_normalized==='1894-11-27'));
assert(!d.events.some(e=>e.source_record_id===cert295.id));
const certP295=ix.profile(role145(target295,'deceased'));assert(certP295.names.some(n=>n.name==='Anna Woźniak'));assert.equal(certP295.timeline.filter(e=>e.event_type==='death'&&e.date_normalized==='1894-11-25').length,1);
const certGed295=gedcom(d,certP295.id);assert.equal((certGed295.match(/Contemporary independent medical death certificate/g)||[]).length,1);for(const l of ['en','uk','pl','ru'])assert(translations[l].medicalDeathCertificate);
for(const [p1,r1,p2,r2] of [[60,'right row 1',60,'right row 6'],[64,'left row 6',64,'right row 9']]){
 const husband=e293(p1,r1),wife=e293(p2,r2);assert.equal(role145(husband,'deceased'),role145(wife,'prior_spouse_reference'));assert.equal(role145(wife,'deceased'),role145(husband,'spouse'));
}
for(const [p,row,person] of [[61,'left row 5','060aebcf-1ad5-51df-85cd-1fd2f9cfc323'],[60,'right row 2','f19598f7-d699-5845-917a-23bb85ea9d3c'],[63,'right row 5','5983826e-3851-5dcf-a352-0a7810bc9d86']])assert.equal(role145(e293(p,row),'deceased'),person);
assert.equal(role145(e293(65,'right row 3'),'deceased'),role145(e293(65,'right row 11'),'father'));
assert.equal(role145(e293(65,'right row 3'),'spouse'),role145(e293(65,'right row 11'),'mother'));
const cune295=ix.profile('2b17e856-c32f-539e-8fc6-d46acea8af4f');assert(cune295.names.some(n=>n.name==='Cunegunda Badecka'));assert(!cune295.names.some(n=>n.name==='Genowefa Badecka'));assert.equal(role145(e293(67,'left row 7'),'deceased'),'834519bf-cbad-573a-b82f-8fcb69416d05');assert.equal(ix.profile('28430099-60e8-556e-a1c2-2c6ad1f7368d').id,cune295.id);
console.log('Roman 3592 through 1906: 123 additional local deaths, precise reciprocal spouses, marriage bridges, independent medical certificate and six non-local regional obituaries withheld from the personal graph.');

const fiscal298=ix.villageHistory({type:'fiscal_register_entry',limit:20}).entries;
assert.deepEqual(fiscal298.map(e=>e.date_normalized),['1515','1589-07-28','1589-08-02']);
assert.deepEqual(fiscal298.map(e=>e.date_precision),['year','day','day']);
assert.deepEqual(fiscal298.map(e=>new Set(e.participants.map(o=>o.person_id)).size),[0,1,2]);
assert.equal(new Set(fiscal298.flatMap(e=>e.participants.map(o=>o.person_id))).size,3);
assert(fiscal298.every(e=>e.record.archive_ref.startsWith('AGAD 1/7/0/3/20')&&e.record.citation.includes('/skan/-/skan/')&&!e.house_number_original&&e.record.comparison_record_ids.length===1));
assert(fiscal298.every(e=>ix.records.get(e.record.comparison_record_ids[0]).record_type==='fiscal_register_edition'));
assert(fiscal298[0].record.exact_transcription.includes('vii lan'));
assert(fiscal298[1].record.exact_transcription.includes('Korythko'));
assert(fiscal298[2].record.exact_transcription.includes('Inquilini pauperes tres'));
assert(!d.relationships.some(r=>fiscal298.some(e=>e.id===r.event_id)));
for(const l of ['en','uk','pl','ru'])for(const k of ['fiscal_register_entry','fiscalRegisterEdition','fiscal_share_holder','fiscal_tenure_mentioned'])assert(translations[l][k]);
console.log('Original 1515 and 1589 fiscal entries: exact separate dates, three named people, explicit unknown tenure, no invented population or kinship, one linked printed comparison per event.');

const regest299=ix.villageHistory({type:'charter_confirmation_abstract',limit:20}).entries;
assert.equal(regest299.length,1);const re299=regest299[0];
assert.equal(re299.date_normalized,'1691-02-14');assert.equal(re299.record.row_locator,'Entry 6095');
assert(re299.record.notes.includes('not an inspected original charter')&&re299.record.notes.includes('No date for the earlier privilege'));
assert.equal(new Set(re299.participants.map(o=>o.person_id)).size,3);
assert(re299.participants.some(o=>o.role==='charter_beneficiary_reference'&&o.name_as_written==='Korytce'));
assert(re299.record.fields.some(f=>f.field_key==='original_archive_catalog'&&f.value_normalized==='https://archium.tsdial.archives.gov.ua/files/265332/'));
assert(!d.relationships.some(r=>r.event_id===re299.id));
console.log('1691 qualified printed regest: exact date, named royal roles, surname-only beneficiary, original catalogue link, no invented foundation or kinship.');

assert(copies297.find(r=>r.record_type==='charter_transcript').citation.includes('2777f1bb-d863-4e8b-89cd-d7f7b30974ff'));assert(copies297.find(r=>r.record_type==='charter_transcript').notes.includes('byte-identical'));assert(copies297.find(r=>r.record_type==='charter_endorsement').citation.includes('139c88aa-f11f-44fb-bd29-de94a2e194d8'));

// Six manually reviewed explicit spouse-reference duplicates. Twins and sibling records must remain separate.
const spouseRefs300 = [{"canonical": "cca0dae5-5c86-5dc2-9e26-ea4716f4a568", "merged": "9ee430fc-a5e0-58d6-b119-281a1904735b", "target": "260c8e5a-fb34-511c-afd2-d6dfd0dbe5be", "records": ["1f29e8d5-fd93-5e9a-8f11-ebeb298494f6", "0fbeeec7-a785-5075-be31-b6c3bd116024"], "children": ["5bc87d0e-3668-5293-8d24-b4874f7e7588", "dad9e4fb-2d2b-55d1-b3ef-c2824aef2ea0"], "reason": "TsDIAL 201/4a/956 Image 4712 right row 4: visually verified single 13 Jan 1889 entry of twins Basilius and Melania Iwachow at house 55 names one godmother Maria uxor Joannis Lew and one co-sponsor Joannes Iwachow. Duplicate spouse-reference observations generated by splitting the twin entry refer to the same Joannes Lew; both children and both observations remain distinct."}, {"canonical": "4b91e354-4ac6-5912-9d8b-09bd52bd26ed", "merged": "7e1eb29d-a2ee-5d3e-b551-b26000540dbd", "target": "32ce2bb4-fe92-5cbf-8526-4b09371c167a", "records": ["f5af2baf-fbb8-5b07-bb83-2f7c3321307c", "c750101c-4cb9-5ec4-a423-a48c91823b0f"], "children": ["eb67c730-bd03-59de-9874-8b4e6c955ff3", "db33ca26-8caf-5b4c-8fc5-54793dda41f6"], "reason": "TsDIAL 201/4a/956 Image 4712 right row 2 (Sophia 5 Jan 1889) and Image 4723 right row 8 (Ahafia 8 Feb 1891), both at house 230: visually verified same parents Demetrius Lew and Maria Necypor, same four grandparents and both explicitly name godparents Theodorus Necypor and Catharina uxor Basilii Pawluch; Catholic register repeats the same reconciled godmother and co-sponsor. Merge only her two identical spouse references to Basilius Pawluch; keep siblings distinct."}, {"canonical": "58a65379-68a3-5586-9f27-a372894484df", "merged": "233a2190-6453-51d3-8fb3-8986eb06088a", "target": "da3989ec-b5ef-510e-8fad-2a8a72b3b15f", "records": ["95648361-4eb5-57f1-a9eb-041d125911b9", "f0883f80-7e97-57bc-8fdd-58255fa5073b"], "children": ["278094ba-ec9e-567a-b296-01e9bdf8d5d5", "9b539c45-860c-574c-aaa1-4c93b1c40c0c"], "reason": "TsDIAL 201/4a/956 Image 4737 left row 2 (serial 9): visually verified single 28 Jan 1896 twin birth Joannes and Catharina Iwachow at house 4 names one godmother Anna uxor Josephi Czajka and one co-sponsor Joannes Iwachow. Duplicate spouse-reference observations refer to the same Josephus Czajka; both children and observations remain distinct."}, {"canonical": "cfaac7b3-5033-5677-9ffa-b19a68796554", "merged": "e2b84bc9-bac4-5fa2-a114-6293928a3ccd", "target": "3e0e43de-3b3b-563e-a0f2-e150297017f1", "records": ["d2bc7661-79ad-5e7c-85ed-aff1c3d80e4a", "e8814da5-eda8-5cb1-84ac-b9c2b84dd579"], "children": ["044c050a-263f-5b02-bf45-0f42f7182b6f", "320e6b67-cc05-5559-b885-7a47c7ce9f92"], "reason": "TsDIAL 201/4a/956 Image 4740 left row 1 (serial 54): visually verified single 13 Nov 1896 twin birth Cosma and Damianus to Macrina Necypor at house 146 names one godmother Irina uxor Andreae Czerezko and one co-sponsor Joannes Lew. Duplicate spouse-reference observations refer to the same Andreas Czerezko; both children separate, father not inferred."}, {"canonical": "9a87c96e-300a-53ea-baee-efc61fe79072", "merged": "9b6f3c06-9581-5cdd-9c65-1692c62987c2", "target": "deb8da82-f07f-5e7c-b24a-ee817ecce01f", "records": ["4a9668ba-870d-57e1-a73a-3e07f44fecd4", "0d6c1299-4ceb-59cd-97bf-c38b63718000"], "children": ["de603f2e-d4bb-568d-be25-458e8278d2a6", "ba039f6a-b2b8-5aec-97f5-7944b4e26fdb"], "reason": "TsDIAL 201/4a/6360 Image 8847 right row 6: visually verified single 22 Mar 1870 twin birth Julianna and Natalia at house 118 names one godmother Францишка жена Павла Смолинского and one co-sponsor Андрей Маликъ. Duplicate spouse references refer to the same named husband Павла Смолинского; both children separate."}, {"canonical": "8444e43e-666a-5a8b-b173-1c24720921ee", "merged": "c36f14a7-3075-5dec-ab21-c29e6451c96f", "target": "152c6d2d-b66c-542d-8a2f-f43e88f684d2", "records": ["78fa6e3d-af21-5f3a-834d-f2343bda7abc", "a18e5d7e-4c24-5a05-8250-c1fa41c93c64"], "children": ["2a771caa-0d73-5b70-bd4e-127366eea79c", "9fd6b5f5-cf4a-5faf-8b9e-4107d723f6df"], "reason": "TsDIAL 201/4a/6360 Image 8847 right row 9: visually verified single 3 Apr 1870 twin birth Peter and Onufrii at house 165 names one godmother Пелагія жена Іоанна Макаревича and one co-sponsor Іоаннъ Степешинъ. Duplicate spouse references refer to the same named husband Іоанна Макаревича; both children and separate death annotations stay distinct."}];
for (const m of spouseRefs300) {
 assert.equal(d.redirects[m.merged], m.canonical);
 assert.equal(ix.profile(m.merged).id, m.canonical);
 const refs=d.observations.filter(o=>o.role==='sponsor_spouse_reference'&&m.records.includes(o.source_record_id)&&o.person_id===m.canonical);
 assert.equal(refs.length,2);
 assert(m.records.every(r=>refs.some(o=>o.source_record_id===r)));
 assert(m.records.every(r=>d.relationships.some(x=>x.record_id===r&&x.subject_person_id===m.canonical&&x.object_person_id===m.target&&x.predicate==='spouse_of')));
 assert.equal(new Set(m.children).size,2);
 assert(m.children.every((id,i)=>d.observations.some(o=>o.source_record_id===m.records[i]&&o.role==='child'&&o.person_id===id)));
}
console.log('Six spouse-reference reconciliations: explicit shared godmother, five twin rows and one sibling pair; no child identity merges.');

// Visually reviewed 1889 Badecki household deaths and corrected fractional ages.
const household301 = [["12153560-3986-5639-9b3a-b191757e9e7e", "6dbbe2b0-8f51-59db-aa34-0b3766b5e7cf", "Original 6360 image 8929 right row 3: Catharina born 13 Aug 1884 at Voloshcha h303, father Joannes Badecki and mother Anna Matyk; 956 death image 4719 right row 6: Catharina daughter Joannes at same h303 died 28 Jan 1889 aged 4 1/2 (visually verified, not 4/12). Her sister Julianna died 7 Feb 1889 at same h303, both angina; original register 8960 right row 4 records a second Catharina born 22 Apr 1890 to same parents, kept distinct. No competing same-aged birth found."], ["9f0a26c3-04d5-551d-955f-bbaa80bacb7b", "3bd05b18-df0c-5ea8-bee6-0d4e4b2c878c", "Original 6360 image 8943 left row 3 Julianna born 26 Apr 1887 at Voloshcha h303 to Joannes Badecki and Anna Matyk bears +7/2 1889, visually verified; certified 956 image 4719 right row 8 states death 7 Feb 1889, h303, Joannes as father, age 1 9/12. Corrected annotation and certificate agree; original margin attached as a parallel source, not a second death."], ["627d1e25-c818-55e2-8191-a6d20b391215", "8d840029-ed82-56cc-ab07-147dd94de44b", "Original 6360 birth rows 8929 right 3, 8943 left 3, 8960 right 4: same couple Joannes Badecki son of Sebastian and Agnes Gabrysz, Anna Matyk daughter of Cosma and Catharina Steczyszyn, house 303. Certified 956 death rows 4719 right 6 and right 8 identify father Joannes Badecki, same shared father UUID in both deaths, same two children and ages; Julianna original annotation +7/2 1889 matches exact death. Reconcile father, preserve three separate children."]];
for (const [canonical,merged] of household301) {
 assert.equal(d.redirects[merged],canonical);
 assert.equal(ix.profile(merged).id,canonical);
}
const cath301=ix.profile(household301[0][0]),jul301=ix.profile(household301[1][0]),dad301=household301[2][0];
assert.equal(cath301.timeline.filter(e=>e.event_type==='death'&&e.role==='deceased').length,1);
assert(cath301.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1889-01-28'));
assert(jul301.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1889-02-07'&&e.id==='424709db-9dad-5eb1-b5b0-a751d87f1aad'));
assert.equal(jul301.timeline.filter(e=>e.event_type==='death'&&e.role==='deceased').length,1);
assert(ix.records.get('81d0f12a-9156-59b3-8bd6-7bc645d731ab').fields.some(f=>f.field_key==='burial_literal'&&f.value_normalized==='1889-02-09'));
assert(!d.events.some(e=>e.id==='5049c254-5b77-53f2-9eeb-90757a76aad6'));
const julDeath301=ix.records.get('81d0f12a-9156-59b3-8bd6-7bc645d731ab');
assert(julDeath301.comparison_record_ids.some(id=>ix.records.get(id).exact_transcription==='Julianna; +7/2 1889'));
const laterCath301='b24018b8-24e0-5f2e-b2d4-d40f12692d12';
assert.equal(ix.profile(laterCath301).id,laterCath301);
assert.equal(new Set([laterCath301,cath301.id,jul301.id]).size,3);
for (const id of [laterCath301,cath301.id,jul301.id]) assert(d.relationships.some(r=>r.predicate==='father_of'&&r.subject_person_id===dad301&&r.object_person_id===id));
for(const [rid,age] of [['727b3c20-b121-58b4-8209-102b4449a04d','6 4/12 annor.'],['dcf7a20f-b9bd-52d5-be18-e8107aab2773','4 1/2 annor.'],['81d0f12a-9156-59b3-8bd6-7bc645d731ab','1 9/12 annor.']]) {
 assert(ix.records.get(rid).fields.some(f=>f.field_key==='age'&&f.value_as_written===age&&f.verification==='clear'));
 assert(d.observations.some(o=>o.source_record_id===rid&&o.role==='deceased'&&o.age_literal===age));
}
assert.equal(ix.profile('149eab96-dff6-565b-9e2f-0f6ef3e9e3be').id,'149eab96-dff6-565b-9e2f-0f6ef3e9e3be');
assert.equal(ix.profile('fed0ce12-a4da-5f29-b5e3-2d42a7a74c84').id,'fed0ce12-a4da-5f29-b5e3-2d42a7a74c84');
console.log('House 303 sisters: corrected age fractions and original death annotation corroborated by certificate; father and two children reconciled, later namesake distinct, ambiguous Maria held.');
// Previously transcribed explicit burial columns now appear in timelines and exports.
const burialReview301=fs.readFileSync(new URL('../data/burial_event_review.tsv',import.meta.url),'utf8').trim().split('\n').slice(1).map(line=>line.split('\t'));
assert.equal(burialReview301.length,349);
assert.equal(new Set(burialReview301.map(r=>r[0])).size,349);
for(const [rid,volume,archive,page,row,literal,date,death] of burialReview301){
 const r=ix.records.get(rid); assert(r&&r.archive_ref===archive&&r.page_locator===page&&r.row_locator===row);
 assert(r.fields.some(f=>f.field_key==='burial_literal'&&f.value_as_written===literal&&f.value_normalized===date&&f.verification==='clear'));
 const events=d.events.filter(e=>e.source_record_id===rid);
 const b=events.filter(e=>e.event_type==='burial'),dt=events.filter(e=>e.event_type==='death');
 assert.equal(b.length,1);assert.equal(dt.length,1);
 assert.equal(b[0].date_normalized,date);assert.equal(dt[0].date_normalized,death);
 assert.equal(b[0].date_original,literal);
 assert(!b[0].locality_normalized&&!b[0].house_number_original);
 assert.equal(role145(b[0],'deceased'),role145(dt[0],'deceased'));
}
assert(jul301.timeline.some(e=>e.event_type==='burial'&&e.date_normalized==='1889-02-09'));
assert(gedcom(d,jul301.id).includes('1 BURI\n2 DATE 9 FEB 1889'));
console.log('349 clear burial columns promoted to dated events, same deceased/source, no inferred burial location or house, GEDCOM includes burial.');
// Roman parent-column reread: precise original spellings and explicit reference relations.
const names302=JSON.parse(fs.readFileSync(new URL('../data/reviewed-name-updates.json',import.meta.url),'utf8'));
const parents302=JSON.parse(fs.readFileSync(new URL('../data/reviewed-parent-merges.json',import.meta.url),'utf8'));
assert.equal(names302.births.length,15);assert.equal(names302.deaths.length,5);assert.equal(parents302.length,10);
for(const a of names302.births){
 const r=ix.records.get(a.record_id);assert(r);
 for(const ch of a.changes){
  assert(r.fields.some(f=>f.field_key===ch.field&&f.value_as_written===ch.new&&f.verification==='clear'));
  assert(r.fields.some(f=>f.field_key==='earlier_transcription_'+ch.field&&f.value_as_written===ch.old&&f.verification==='uncertain'));
  assert(d.observations.some(o=>o.source_record_id===a.record_id&&o.role===ch.role&&o.name_as_written===ch.new));
  if(ch.proposed_surname)assert(r.fields.some(f=>f.field_key===ch.field+'_proposed_surname'&&f.value_as_written===ch.proposed_surname&&f.verification==='qualified'));
 }
}
for(const a of names302.deaths){
 const r=ix.records.get(a.record_id);assert(r.fields.some(f=>f.field_key==='mother'&&f.value_as_written===a.new));
 assert(r.fields.some(f=>f.field_key==='name_phrase'&&f.value_as_written===a.new_phrase));
 assert(d.observations.some(o=>o.source_record_id===a.record_id&&o.role==='mother'&&o.name_as_written===a.new));
 assert(d.record_equivalence.some(x=>x.comparison_record_id===a.annotation_record_id&&x.original_record_id===a.record_id));
}
for(const a of parents302){
 assert.equal(d.redirects[a.merged],a.canonical);
 assert.equal(ix.profile(a.merged).id,a.canonical);
 assert.equal(ix.profile(a.child).id,a.child);
 for(const [rid,name] of [[a.birth,a.birth_name],[a.death,a.death_name]]){
  assert(d.observations.some(o=>o.source_record_id===rid&&o.role===a.role&&o.name_as_written===name&&o.person_id===a.canonical));
  assert(d.relationships.some(r=>r.record_id===rid&&r.predicate===a.role+'_of'&&r.subject_person_id===a.canonical&&r.object_person_id===a.child));
 }
}
for(const [id,name] of [['5687ee29-2650-5b65-a09f-0af34de6d114','Ahnesa Kiwacka'],['5db13cb5-53ea-526d-b92c-3c2925b3d0b7','Kateryna Kiwacka'],['a4f2b1b7-8a4e-5bda-96ea-cc552692dc6d','Yuliia Iwachow']]){
 const p=ix.profile(id);assert(p.names.some(n=>n.kind==='latin_alias'&&n.name===name));assert(!p.names.some(n=>/Swachow|Kisacka|Tirwacka|Isachów/.test(n.name)));
}
assert.equal(new Set(parents302.map(r=>r.child)).size,5);
console.log('15 Roman birth maternal fields and five death mothers reread, exact literal versus supplied surname preserved; both parents independently reconciled for five distinct children.');
// Houses 7 and 104: independently reviewed original births, death rows and parent columns.
const h104Names304=JSON.parse(fs.readFileSync(new URL('../data/reviewed-house104-name-updates.json',import.meta.url),'utf8'));
const householdMerges304=JSON.parse(fs.readFileSync(new URL('../data/reviewed-household-merges.json',import.meta.url),'utf8'));
assert.equal(h104Names304.length,4);assert.equal(h104Names304.flatMap(r=>r.changes).length,12);assert.equal(householdMerges304.length,8);
for(const a of h104Names304){
 const r=ix.records.get(a.record_id);assert(r);
 for(const ch of a.changes){
  assert(r.fields.some(f=>f.field_key===ch.field&&f.value_as_written===ch.new&&f.verification===ch.verification));
  assert(r.fields.some(f=>f.field_key==='earlier_transcription_'+ch.field&&f.value_as_written===ch.old&&f.verification==='uncertain'));
  const o=d.observations.find(o=>o.id===ch.observation_id);assert(o&&o.name_as_written===ch.new&&o.source_record_id===a.record_id);
 }
}
for(const a of householdMerges304){assert.equal(ix.profile(a.merged).id,a.canonical);assert.equal(d.redirects[a.merged],a.canonical);}
const roman304=ix.profile('d2a3d0b5-e1e3-5869-a21a-92dbae16b0f3');
assert(roman304.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1800-01-18'));
assert(roman304.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1800-06-09'));
const christina304=ix.profile('e2051dd9-980d-58b9-8412-1197d8e1444a');
assert(christina304.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1888-12-24'));
assert(christina304.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1896-09-16'));
assert(christina304.timeline.some(e=>e.event_type==='burial'&&e.date_normalized==='1896-09-18'));
const dad304='c27f23e3-2cd5-532f-9500-407f0f418646',mom304='74e79434-a316-574f-8228-86a6ed32e859';
const siblings304=['25ba50af-b258-50c1-aa65-aa3ca3e6f6fa','4016719d-4a46-5c2c-a98d-d5bcc9a19f0d','a7c22859-e7aa-51c6-8b65-50658ae7e69b','ae2f6691-ed5f-57f2-9aef-d011c8cac17a','b3c62f6c-cf88-554a-8c8d-5058441fcf45','7413e7d4-7f1b-54a8-80bd-da1482b1646b',christina304.id];
assert.equal(new Set(siblings304.map(id=>ix.profile(id).id)).size,7);
for(const id of siblings304){assert(d.relationships.some(r=>r.predicate==='father_of'&&r.subject_person_id===dad304&&r.object_person_id===id));assert(d.relationships.some(r=>r.predicate==='mother_of'&&r.subject_person_id===mom304&&r.object_person_id===id));}
console.log('House 104 seven siblings with source-corrected parents and distinct births; Christina and Roman birth/death links confirmed.');
// Restore the original parent UUIDs from two precisely identified erroneous cross-house merges.
const h86Restore306=JSON.parse(fs.readFileSync(new URL('../data/reviewed-h86-restorations.json',import.meta.url),'utf8'));
assert.equal(h86Restore306.pairs.length,2);
for(const p of h86Restore306.pairs){
 assert.equal(ix.profile(p.restore).id,p.restore);
 assert(!d.redirects[p.restore]);assert.equal(ix.profile(p.old).id,p.old);
 assert(d.observations.some(o=>o.id===p.oid&&o.person_id===p.restore&&o.name_as_written===p.literal));
 assert(d.relationships.some(r=>r.record_id===h86Restore306.record&&r.subject_person_id===p.restore&&r.object_person_id===h86Restore306.child&&r.predicate===p.predicate));
 assert(!d.relationships.some(r=>r.subject_person_id===p.old&&r.object_person_id===h86Restore306.child));
 assert(!d.identity_decisions.some(q=>q.id===p.prior));
 for(const child of ['c87f522c-57de-58fe-bb56-4c41cd335942','d68ac8f9-5ccc-5978-85c4-52d1d18c2afe'])assert(d.relationships.some(r=>r.subject_person_id===p.old&&r.object_person_id===child&&r.predicate===p.predicate));
}
const cath306=ix.profile('b735a452-6ec7-51b8-b118-c8c6fe1e61d8');
assert.equal(ix.profile('9b751107-d6cb-57c6-90a7-c37789629990').id,cath306.id);
assert(cath306.timeline.some(e=>e.event_type==='birth'&&e.date_normalized==='1791-11-03'));
assert(cath306.timeline.some(e=>e.event_type==='death'&&e.date_normalized==='1793-06-16'));
assert.equal(ix.profile('bafb4405-5d40-5580-925c-caa0fc3276d9').id,'f800bb2f-4b44-50ce-acb3-d1dcf3513e21');
assert.equal(ix.profile('d0cdd7a7-1c9c-5c98-8abd-c2e7e17084f5').id,'d0cdd7a7-1c9c-5c98-8abd-c2e7e17084f5');
assert.equal(ix.profile('dc7cc947-85ed-5980-b850-e2375867858e').id,'dc7cc947-85ed-5980-b850-e2375867858e');
console.log('Two erroneous h23/h86 parent targets withdrawn; both valid families and separate children preserved; Catharina birth and death linked.');
// Derived historical cause evidence, no invented records, diagnoses or individuals.
const smallpox305=JSON.parse(fs.readFileSync(new URL('../data/reviewed-early-smallpox.json',import.meta.url),'utf8'));
assert.equal(smallpox305.length,46);assert.equal(new Set(smallpox305.map(a=>a.event_id)).size,46);
assert.equal(smallpox305.filter(a=>a.cause_as_written.toLowerCase()==='ospa').length,43);
assert.equal(smallpox305.filter(a=>a.context_record_id).length,3);
assert.equal(smallpox305.filter(a=>a.date.startsWith('1800')).length,18);
for(const a of smallpox305){
 const r=ix.records.get(a.record_id);assert(r&&r.page_locator===a.page&&r.row_locator===a.row&&r.citation===a.source);
 assert(r.fields.some(f=>f.field_key==='cause_of_death'&&f.value_as_written===a.cause_as_written&&f.value_normalized==='smallpox'));
 const e=d.events.find(e=>e.id===a.event_id);assert(e&&e.source_record_id===a.record_id&&e.event_type==='death'&&e.date_normalized===a.date);
 if(a.context_record_id){
  assert(r.fields.some(f=>f.field_key==='cause_context_record_id'&&f.value_as_written===a.context_record_id));
  const anchor=ix.records.get(a.context_record_id);assert(anchor.fields.some(f=>f.field_key==='cause_of_death'&&f.value_as_written.toLowerCase()==='ospa'));
 }
}
assert.equal(smallpox305.filter(a=>a.house_as_written==='145'&&a.date.startsWith('1807-01')).length,4);
console.log('46 source-cited historical smallpox entries, including three context-linked ditto marks; record counts not inferred persons.');

const wig=ix.villageHistory({type:'historical_topographic_map',limit:200}).entries;assert.equal(wig.length,5);assert.deepEqual(wig.map(e=>e.date_normalized),['1879','1880','1933','1934','1935']);assert(wig.every(e=>!e.participants.length&&!e.house_number_original));assert.equal(pf274(wig[4]).mapped_settlement_house_count,'459');assert.equal(pf274(wig[4]).Zady_count_inclusion,'not specified');assert(!pf274(wig[0]).mapped_settlement_house_count);assert(!d.house_observations.some(h=>wig.some(e=>h.record_id===e.source_record_id)));for(const l of ['en','uk','pl','ru'])assert(translations[l].historical_topographic_map);console.log('Five source-only historical maps, verified 459 house count and exact privacy allowlist.');


// Three original directory editions: preserve distinct source coverage and census scope.
const statRefs=['1868 Lwów government statistical directory — Wołoszcza cadastral commune','1872 Orzechowski statistical-topographical directory — Wołoszcza and Zady','1877 Stupnicki postal directory — Wołoszcza and Zady'];
const statRows=d.records.filter(r=>statRefs.includes(r.archive_ref));
assert.equal(statRows.length,8);
assert.deepEqual(statRefs.map(ref=>statRows.filter(r=>r.archive_ref===ref).length),[4,2,2]);
const statEvents=d.events.filter(e=>statRows.some(r=>r.id===e.source_record_id));
assert.equal(statEvents.length,8); assert(statEvents.every(e=>!e.house_number_original));
const statFields=r=>Object.fromEntries(d.fields.filter(f=>f.record_id===r.id).map(f=>[f.field_key,f.value_as_written]));
const statRow=(ref,loc)=>statRows.find(r=>r.archive_ref===ref&&r.row_locator===loc);
const land1868=statRow(statRefs[0],'Wołoszcza — registered holder and cadastral land');
const land1872=statRow(statRefs[1],'Wołoszcza z Zadami — registered holder and land');
const pop1857=statRow(statRefs[0],'Wołoszcza — 1857 population column');
const pop1870=statRow(statRefs[1],'Wołoszcza z Zadami — 1870 population column');
assert.equal(statFields(pop1857).population_present,'1351');
assert.equal(statFields(pop1870).population_present,'1610');
assert.equal(statFields(pop1857).publication_year,'1868');
assert.equal(statEvents.find(e=>e.source_record_id===pop1857.id).date_normalized,'1857');
assert.equal(statEvents.find(e=>e.source_record_id===pop1870.id).date_normalized,'1870');
assert(statFields(pop1870).source_independence.includes('matches combined 1869'));
assert.equal(statFields(land1868).land_total_as_printed,'6939');
assert.equal(statFields(land1872).known_area_sum_derived,'6939');
for(const key of ['arable_larger_property','arable_smaller_property','meadow_garden_larger_property','meadow_garden_smaller_property','pasture_larger_property','pasture_smaller_property','forest_larger_property'])assert.equal(statFields(land1868)[key],statFields(land1872)[key]);
const statObs=d.observations.filter(o=>statRows.some(r=>r.id===o.source_record_id));
assert.equal(statObs.length,2);assert(statObs.every(o=>o.person_id==='d9a7b2eb-8edc-529e-b2a4-66430135ec16'&&o.role==='estate_holder'));
const heirs1877=statRow(statRefs[2],'Wołoszcza z Zadami — postal directory');
assert.equal(statFields(heirs1877).owner_as_written,'Brückmann br. spadk.');
assert.equal(statFields(heirs1877).post_distance_km,'8.6');
assert(!statObs.some(o=>o.source_record_id===heirs1877.id));
assert(!d.house_observations.some(h=>statRows.some(r=>r.id===h.record_id)));
for(const ref of [statRefs[0],statRefs[2]])assert(statRows.some(r=>r.archive_ref===ref&&r.exact_transcription.includes('do Wołoszczy')));
console.log('Three original statistical/postal directories, scoped populations, named holder corroboration, and unnamed heirs without identity inflation.');


const toll1537=ix.villageHistory({type:'royal_decree',limit:20}).entries.find(e=>e.date_normalized==='1537-03-05');
const toll1540=ix.villageHistory({type:'charter_confirmation',limit:20}).entries.find(e=>e.date_normalized==='1540-03-04');
assert(toll1537&&toll1540);assert.notEqual(toll1537.source_record_id,toll1540.source_record_id);
assert(toll1537.calendar.startsWith('Julian')&&toll1540.calendar.startsWith('Julian'));
assert(toll1537.record.notes.includes('brothers')&&toll1540.record.notes.includes('distinct dated act'));
const tollBrothers=toll1537.participants.filter(o=>o.role==='court_party'&&o.name_as_written.includes('Wolosieczki'));
assert.equal(tollBrothers.length,2);assert.notEqual(tollBrothers[0].person_id,tollBrothers[1].person_id);
assert(d.relationships.some(r=>r.predicate==='brother_of'&&r.record_id===toll1537.source_record_id&&tollBrothers.some(x=>x.person_id===r.subject_person_id)&&tollBrothers.some(x=>x.person_id===r.object_person_id)));
assert(tollBrothers.every(x=>toll1540.participants.some(p=>p.role==='petitioner'&&p.person_id===x.person_id)));
assert(tollBrothers.every(x=>gedcom(d,x.person_id).includes('2 DATE JULIAN 5 MAR 1537')&&gedcom(d,x.person_id).includes('2 DATE JULIAN 4 MAR 1540')));
assert.equal(toll1537.record.fields.filter(f=>f.field_key.startsWith('related_source_folio_')).length,8);
for(const l of ['en','uk','pl','ru'])assert(translations[l].royal_decree&&translations[l].brother_of);
console.log('1537 royal decree and 1540 confirmation: explicit brothers, related but distinct acts, eight original folios, no inferred parents.');

const parish1873=ix.villageHistory({type:'parish_directory',year_from:1873,year_to:1873,limit:200}).entries.find(e=>e.record.archive_ref==='Przemyśl Greek Catholic directory 1873 — Voloshcha entry');
assert(parish1873);const p1873=Object.fromEntries(parish1873.record.fields.map(f=>[f.field_key,f.value_as_written]));assert.equal(p1873.mother_church_greek_catholics,'1286');assert.equal(p1873.daughter_church_greek_catholics,'263');assert.equal(p1873.total_parish_greek_catholics,'1549');assert.equal(p1873.priest_ordination_year,'1846');assert(p1873.population_scope.includes('Zady combined'));assert(parish1873.citation.endsWith('#page=94'));assert.equal(parish1873.house_number_original,null);
assert(parish1873.participants.some(o=>o.role==='parish_priest'&&o.person_id==='a3d6c440-e7cf-5e91-bd0a-35d5e20d246d'));assert(parish1873.participants.some(o=>o.role==='parish_patron'&&o.person_id==='5cd99d0b-e2c5-5184-831b-8f31ba7cb1e4'));
assert(!d.relationships.some(r=>r.record_id===parish1873.source_record_id));console.log('1873 original directory: correct parish scopes, qualified patron continuity, priest continuity, no inferred kinship or ownership.');

const changes1910=ix.villageHistory({type:'estate_directory',year_from:1908,year_to:1908,limit:200}).entries.filter(e=>e.archive_ref==='1910 official landholding supplement — Wołoszcza estates');assert.equal(changes1910.length,3);assert(changes1910.every(e=>!e.participants.length&&!e.house_number_original&&pf274(e).exact_transfer_date==='not stated'));assert.deepEqual(changes1910.map(e=>pf274(e).earlier_1905_register_number).sort(),['707','708','710']);console.log('Three estate end-of-1908 snapshots, no actual transfer dates or person/house links.');

const vet1914=ix.villageHistory({type:'livestock_disease_report',year_from:1914,year_to:1914,limit:200}).entries;assert.equal(vet1914.length,7);assert.deepEqual(vet1914.map(e=>e.date_normalized),['1914-05-09', '1914-05-16', '1914-05-23', '1914-05-30', '1914-06-06', '1914-06-13', '1914-06-20']);assert(vet1914.every(e=>!e.participants.length&&!e.house_number_original&&pf274(e).affected_farmsteads==='1'&&e.record.notes.includes('not outbreak onset')));assert.equal(pf274(vet1914[1]).disease_as_written,'Wąglik');assert.equal(pf274(vet1914[1]).publication_date_page_footer,'1914-05-18');assert(vet1914.filter((e,i)=>i!==1).every(e=>pf274(e).disease_as_written==='Świerzb u koni'));assert(!d.house_observations.some(h=>vet1914.some(e=>h.record_id===e.source_record_id)));console.log('Seven original 1914 veterinary status snapshots, not unique holdings or onset dates.');

const vetOther1913=ix.villageHistory({type:'livestock_disease_report',year_from:1913,year_to:1913,limit:200}).entries;assert.equal(vetOther1913.length,1);assert.equal(vetOther1913[0].date_normalized,'1913-07-19');assert.equal(pf274(vetOther1913[0]).disease_as_written,'Wąglik');assert.equal(pf274(vetOther1913[0]).affected_farmsteads,'1');const vetOther1917=ix.villageHistory({type:'livestock_disease_report',year_from:1917,year_to:1917,limit:200}).entries;assert.equal(vetOther1917.length,1);assert.equal(vetOther1917[0].date_normalized,'1917-10-27');assert.equal(pf274(vetOther1917[0]).disease_as_written,'Pryszczyca');assert.equal(pf274(vetOther1917[0]).affected_farmsteads,'5');assert(vetOther1917[0].record.notes.includes('not five animals or people'));assert([...vetOther1913,...vetOther1917].every(e=>!e.participants.length&&!e.house_number_original));assert(!d.house_observations.some(h=>[...vetOther1913,...vetOther1917].some(e=>h.record_id===e.source_record_id)));console.log('1913 anthrax and 1917 foot-and-mouth disease aggregate snapshots, no personal or house attribution.');

const extraDir2027=ix.villageHistory({type:'parish_directory',year_from:1831,year_to:1836,limit:200}).entries;
const d31=extraDir2027.find(e=>e.record.archive_ref==='Przemyśl Greek Catholic directory 1831 — Voloshcha entry');
const d36=extraDir2027.find(e=>e.record.archive_ref==='Przemyśl Greek Catholic directory 1836 — Voloshcha entry');
assert(d31&&d36);assert.equal(pf274(d31).mother_parish_greek_catholic_population,'913');assert.equal(pf274(d31).combined_Majnycz_Zady_population,'280');assert.equal(pf274(d31).total_parish_greek_catholic_population,'1193');assert.equal(pf274(d36).combined_mother_parish_Zady_population,'956');assert.equal(pf274(d36).Majnycz_greek_catholic_population,'242');assert.equal(pf274(d36).total_parish_greek_catholic_population,'1198');assert.equal(d31.participants.length,3);assert.equal(d36.participants.length,2);assert(d31.participants.some(o=>o.role==='parish_priest'&&o.person_id==='44b59f11-2912-5698-a60f-12c32c3b14d0'));assert(d31.participants.some(o=>o.role==='school_adjunct'&&o.person_id==='a06e1954-7018-555b-a1c0-12bcfd465684'));assert(d36.participants.some(o=>o.role==='parish_patron'&&o.person_id==='9f6d8da4-8e10-5eb3-bf78-3a8e0af0d38f'));assert(!d36.participants.some(o=>o.role==='school_adjunct'));
const admin1934=ix.villageHistory({type:'administrative_boundary_change',limit:200}).entries;assert.equal(admin1934.length,2);assert.deepEqual(admin1934.map(e=>e.date_normalized),['1934-06-15','1934-08-01']);assert.equal(pf274(admin1934[0]).previous_county_as_written,'samborski');assert.equal(pf274(admin1934[0]).new_county_as_written,'drohobycki');assert.equal(pf274(admin1934[1]).new_commune_as_written,'Dobrowlany');assert.equal(pf274(admin1934[1]).commune_seat_as_written,'Dobrowlany');assert(admin1934.every(e=>!e.participants.length&&!e.house_number_original));
const school74=ix.villageHistory({type:'school_vacancy_notice',limit:200}).entries;assert.equal(school74.length,1);assert.equal(pf274(school74[0]).application_deadline,'1874-05-15');
const draft07=ix.villageHistory({type:'conscription_schedule_notice',limit:200}).entries;assert.equal(draft07.length,1);assert.equal(pf274(draft07[0]).scheduled_date,'1907-04-05');assert(draft07[0].record.notes.includes('not evidence'));
const tax06_09=ix.villageHistory({type:'fiscal_auction_notice',year_from:1906,year_to:1909,limit:200}).entries;assert.equal(tax06_09.length,2);assert.equal(pf274(tax06_09[0]).fiscal_price_crowns,'1135.90');assert.equal(pf274(tax06_09[1]).starting_bid_crowns,'804');assert.equal(pf274(tax06_09[1]).number_of_localities,'18');
assert([...school74,...draft07,...tax06_09,...admin1934].every(e=>!e.participants.length&&!e.house_number_original&&!d.house_observations.some(h=>h.record_id===e.source_record_id)));for(const l of ['en','uk','pl','ru'])assert(translations[l].school_vacancy_notice&&translations[l].conscription_schedule_notice&&translations[l].administrative_boundary_change);
console.log('1831 and 1836 parish-directory identities and population scope; four notices and two 1934 administrative changes, narrow personless publication.');

const sozID='c752c9da-b291-52c4-b203-be65b135e640',sozFamily='6ec9f786-f7d5-57ca-81db-812f1c445176';
const soz=ix.profile(sozID),sozDir=ix.villageHistory({type:'parish_directory',year_from:1906,year_to:1906,limit:200}).entries.find(e=>e.record.archive_ref==='Przemyśl Greek Catholic directory 1906 — Voloshcha entry');
assert(sozDir);const sozf=pf274(sozDir);assert.equal(sozf.publication_year,'1905');assert.equal(sozf.church_construction_year_reported,'1777');assert.equal(sozf.priest_birth_year,'1858');assert.equal(sozf.priest_ordination_year,'1882');assert.equal(sozf.combined_mother_parish_Zady_population,'1600');assert.equal(sozf.Majnycz_greek_catholic_population,'405');assert.equal(sozf.total_parish_greek_catholic_population,'2005');assert(sozDir.record.notes.includes('without proving physical building continuity'));assert.equal(sozDir.participants.length,1);assert.equal(sozDir.participants[0].person_id,sozID);
const sozRows=fs.readFileSync(new URL('../data/review_sozanski1906.tsv',import.meta.url),'utf8').trim().split('\n').slice(1).map(line=>line.split('\t'));assert.equal(sozRows.length,191);
for(const [old,oid,rid,eid,date,pg,sha,rel,child] of sozRows){
 assert.equal(d.redirects[old],sozID);assert.equal(ix.profile(old).id,sozID);
 assert(d.observations.some(o=>o.id===oid&&o.person_id===sozID&&o.role==='baptizing_priest'&&o.event_id===eid));
 assert(d.relationships.some(r=>r.subject_person_id===sozID&&r.object_person_id===child&&r.predicate==='baptized_child'&&r.record_id===rid&&r.status==='observed'));
 const decision=soz.identity_decisions.find(a=>a.source_observation_id===oid&&a.candidate_person_id===sozID&&a.disposition==='accepted');assert(decision);assert.equal(decision.evidence.length,3);assert.deepEqual(new Set(decision.evidence),new Set([rid,sozFamily,sozDir.source_record_id]));
}
assert.equal(soz.timeline.filter(e=>e.role==='baptizing_priest'&&e.event_type==='baptism').length,191);
assert(soz.timeline.some(e=>e.event_type==='birth'&&e.role==='father'&&e.source_record_id===sozFamily));
assert(!soz.timeline.some(e=>e.role==='baptizing_priest'&&e.source_record_id===sozFamily));
assert(!d.relationships.some(r=>r.subject_person_id===r.object_person_id));
assert(!d.events.some(e=>e.date_normalized&&e.date_normalized.slice(0,4)>'1906'&&e.source_record_id===sozDir.source_record_id));
console.log('1906 directory and bounded priest identity review: 191 terminal redirects, three supporting sources per decision, original baptism edges and family roles preserved.');

const jd=(year)=>ix.villageHistory({type:'parish_directory',year_from:year,year_to:year,limit:200}).entries.find(e=>e.record.archive_ref===`Przemyśl Greek Catholic directory ${year} — Voloshcha entry`);
const jd28=jd(1828),jd47=jd(1847),jd52=jd(1852);assert(jd28&&jd47&&jd52);
const jdRole=(ev,r)=>ev.participants.find(o=>o.role===r),janID='44b59f11-2912-5698-a60f-12c32c3b14d0',paulID='e431bf98-b5cf-5ebb-900f-52503715c16b',wilID='63b80329-43cb-5f6d-af39-971977736530';
assert.equal(pf274(jd28).total_parish_greek_catholic_population,'1195');
assert.equal(jdRole(jd28,'parish_priest').person_id,janID);
assert(!['9f6d8da4-8e10-5eb3-bf78-3a8e0af0d38f','5cd99d0b-e2c5-5184-831b-8f31ba7cb1e4'].includes(jdRole(jd28,'parish_patron').person_id));
assert.equal(pf274(jd47).combined_mother_parish_Zady_population,'1220');assert.equal(pf274(jd47).Majnycz_greek_catholic_population,'241');assert.equal(pf274(jd47).total_parish_greek_catholic_population,'1461');assert.equal(pf274(jd47).coadjutor_ordination_year,'1846');assert.equal(pf274(jd47).parish_school_youth_count,'12');assert(jdRole(jd47,'school_adjunct'));assert.equal(jdRole(jd47,'parish_coadjutor').person_id,paulID);assert.equal(jdRole(jd47,'parish_patron').person_id,wilID);
assert.equal(pf274(jd52).combined_mother_parish_Zady_population,'1130');assert.equal(pf274(jd52).Majnycz_greek_catholic_population,'230');assert.equal(pf274(jd52).total_parish_greek_catholic_population,'1360');assert.equal(jdRole(jd52,'parish_coadjutor').person_id,paulID);assert.equal(jdRole(jd52,'parish_priest_as_listed').person_id,janID);assert(!jdRole(jd52,'parish_priest'));assert(jd52.record.notes.includes('not proof'));
const jdRoster=ix.villageHistory({type:'clergy_death_roster',year_from:1851,year_to:1851,limit:200}).entries;assert.equal(jdRoster.length,1);assert.equal(jdRole(jdRoster[0],'deceased_priest').person_id,janID);assert.equal(pf274(jdRoster[0]).publication_year,'1852');assert.equal(pf274(jdRoster[0]).reported_death_year,'1851');assert(jdRoster[0].record.citation.includes('#page=176'));assert(jdRoster[0].record.notes.includes('not a second death event'));
const janTimeline=ix.profile(janID).timeline;assert(janTimeline.some(e=>e.event_type==='death'&&e.role==='deceased'&&e.date_normalized==='1851-11-17'));assert(!janTimeline.some(e=>e.event_type==='death'&&e.source_record_id===jdRoster[0].source_record_id));assert(![jd28,jd47,jd52,...jdRoster].some(e=>e.house_number_original||d.house_observations.some(h=>h.record_id===e.source_record_id)));
for(const l of ['en','uk','pl','ru'])for(const k of ['clergy_death_roster','deceased_priest','parish_coadjutor','parish_priest_as_listed'])assert(translations[l][k]);
console.log('1828, 1847 and 1852 original directory rows and independent 1851 clergy death roster; exact counts, bounded clergy identities, no false death or service claims.');

const jd40=jd(1840),jd70=jd(1870);assert(jd40&&jd70);assert.equal(pf274(jd40).combined_mother_parish_Zady_population,'1009');assert.equal(pf274(jd40).Majnycz_greek_catholic_population,'209');assert.equal(pf274(jd40).total_parish_greek_catholic_population,'1218');assert.equal(jdRole(jd40,'parish_priest').person_id,'1acbd225-6ca1-5c18-aab8-d6aaf9199b54');assert.notEqual(jdRole(jd40,'parish_priest').person_id,janID);assert.equal(jdRole(jd40,'parish_patron').person_id,wilID);assert(jd40.record.exact_transcription.includes('Iwanowski'));
assert.equal(pf274(jd70).combined_mother_parish_Zady_population,'1245');assert.equal(pf274(jd70).Majnycz_greek_catholic_population,'247');assert.equal(pf274(jd70).total_parish_greek_catholic_population,'1492');assert.equal(jdRole(jd70,'parish_priest').person_id,'a3d6c440-e7cf-5e91-bd0a-35d5e20d246d');assert.equal(jdRole(jd70,'parish_patron').person_id,'d9a7b2eb-8edc-529e-b2a4-66430135ec16');assert(jd70.record.notes.includes('relationship to June 1870 village fire unknown'));
const profiles=ix.villageHistory({type:'historical_village_profile',limit:200}).entries;assert.equal(profiles.length,2);
const gp93=profiles.find(e=>e.date_normalized==='1893'),gp68=profiles.find(e=>e.date_normalized==='1968');assert(gp93&&gp68);
const gp93f=pf274(gp93),gp68f=pf274(gp68);
assert.equal(gp93f.population_report_year,'1890');assert.equal(gp93f.reported_commune_houses,'315');assert.equal(gp93f.reported_commune_population,'1745');assert.equal(gp93f.reported_manorial_area_population,'63');assert.equal(pf274(est274).population_present,'41');assert(gp93.record.notes.includes('conflicts with 41'));assert.equal(gp93f.reported_roman_catholic_wooden_church_construction_year,'1703');assert.equal(gp93f.reported_roman_catholic_church_consecration_year,'1858');assert.equal(gp93f.reported_communal_loan_fund_capital_zlr,'2107');
assert.equal(gp68f.reported_population,'1590');assert.equal(gp68f.reported_collective_farm_agricultural_land_ha,'2031');assert.equal(gp68f.reported_collective_farm_arable_land_ha,'750');assert.equal(gp68f.reported_reclaimed_marshland_ha,'1376');assert.equal(gp68f.reported_wartime_forced_labor_removal_youth_count,'383');assert(gp68.record.notes.includes('not a census'));assert(gp68.record.exact_transcription.includes('not transcription'));
assert(profiles.every(e=>!e.participants.length&&!e.house_number_original&&!d.observations.some(o=>o.source_record_id===e.source_record_id)&&!d.relationships.some(r=>r.record_id===e.source_record_id)&&!d.house_observations.some(h=>h.record_id===e.source_record_id)));
const laterAll=d.events.filter(e=>e.date_normalized?.slice(0,4)>'1906');assert.equal(laterAll.length,30);assert(laterAll.every(e=>!e.house_number_original&&!d.observations.some(o=>o.source_record_id===e.source_record_id)&&!d.relationships.some(r=>r.record_id===e.source_record_id)&&!d.house_observations.some(h=>h.record_id===e.source_record_id)));
for(const l of ['en','uk','pl','ru'])assert(translations[l].historical_village_profile);
console.log('1840/1870 original directories and 1893/1968 historical profiles: preserve printed Iwanowski, census discrepancy, publication vs observation dates, and strict personless later-source boundary.');

const chronicle=ix.villageHistory({type:'historical_village_chronicle',limit:200}).entries;
assert.equal(chronicle.length,3);
assert.deepEqual(chronicle.map(e=>e.date_normalized),['1906-07-08','1906-07-15','1906-07-22']);
assert(chronicle.every(e=>e.record.citation.startsWith('https://archive.org/')&&!e.house_number_original&&(e.record.notes.includes('Publication date')||e.date_normalized==='1906-07-22'&&e.record.notes.includes('Concluding installment'))));
const [ch1,ch2,ch3]=chronicle.map(pf274);
assert.equal(ch1.palace_demolition_time_as_written,'przed kilkunastu laty');
assert.equal(ch1.reported_palace_demolition_actor,'Józef Diamantstein');
assert(ch1.palace_construction_attribution.includes('Probably'));
assert(ch1.local_tradition_Zady_origin.includes('tradition'));
assert.equal(ch2.reported_widow_death_year,'1831');
assert(ch2.reported_widow_death_circumstance.includes('no certified cause'));
assert(ch2.reported_masonry_chapel_construction_relative.includes('approximately 1832'));
assert(ch2.editorial_qualification.includes('questions prior banknote allegation'));
assert(ch3.editorial_correction.includes('questions prior banknote fabrication claim'));
assert(ch3.reported_castle_manor_site_1906.includes('no coordinate'));
assert(ch3.reported_Szajnocha_birthplace_oral_claim.includes('no original baptism verified'));
assert.deepEqual(chronicle.map(e=>e.participants.length),[5,5,8]);
const unresolvedKorytko=chronicle[0].participants.find(p=>p.name_as_written==='Franciszka Korytki');assert(unresolvedKorytko&&!korytkos1688.some(p=>p.id===unresolvedKorytko.person_id));assert(ix.find('Franciszek Korytko').some(p=>p.id===unresolvedKorytko.person_id));
assert(chronicle.every(e=>e.participants.every(p=>p.role==='reported_person')));
assert.equal(chronicle[0].participants.find(p=>p.name_as_written==='Józefa Diamantsteina').person_id,'d7da88ff-9c4f-5d07-b509-e3fb2ce97624');
assert.equal(chronicle[2].participants.find(p=>p.name_as_written==='Wilhelm').person_id,'63b80329-43cb-5f6d-af39-971977736530');
const artifacts=ix.villageHistory({type:'historical_artifact_listing',limit:200}).entries;
assert.equal(artifacts.length,2);
const a34=artifacts.find(e=>pf274(e).catalogue_item_number==='34'),a40=artifacts.find(e=>pf274(e).catalogue_item_number==='40');
assert(a34&&a40);
assert.equal(pf274(a34).autograph_as_reported,'z własnoręcznym podpisem');
assert(!pf274(a40).autograph_as_reported);
assert(a34.record.citation.endsWith('#page=14')&&a40.record.citation.endsWith('#page=15'));
assert(artifacts.every(e=>e.date_normalized==='1888'&&e.date_precision==='year'&&pf274(e).consecration_date==='not specified'&&e.participants.length===1&&e.participants[0].role==='reported_consecrator'&&!e.house_number_original));
assert.notEqual(a34.participants[0].person_id,a40.participants[0].person_id);
assert.equal(a34.participants[0].name_as_written,'Maksymiliana Ryłłę');
assert.equal(a40.participants[0].name_as_written,'Leona Szeptyckiego');
assert(gedcom(d,a34.participants[0].person_id).includes('historical_artifact_listing (reported_consecrator)'));
for(const e of [...chronicle,...artifacts]){
 assert(!d.relationships.some(r=>r.record_id===e.source_record_id));
 assert(!d.house_observations.some(h=>h.record_id===e.source_record_id));
}
for(const l of ['en','uk','pl','ru'])assert(translations[l].historical_village_chronicle&&translations[l].historical_artifact_listing&&translations[l].reported_consecrator);
console.log('Three original 1906 chronicle installments and two distinct 1888 liturgical artifacts: publication dates, evidence-qualified claims, editorial correction, source-linked named mentions, no invented relationships, buildings or event dates.');

const chapelDirs=ix.villageHistory({type:'parish_directory',year_from:1882,year_to:1883,limit:200}).entries.filter(e=>e.archive_ref==='Przemyśl Greek Catholic directory 1882 — Voloshcha entry'||e.archive_ref==='Przemyśl Greek Catholic directory 1883 — Voloshcha entry');
assert.equal(chapelDirs.length,3);
const cd82=chapelDirs.find(e=>e.date_normalized==='1882'),cd83a=chapelDirs.find(e=>e.record.citation.endsWith('#page=162')),cd83b=chapelDirs.find(e=>e.record.citation.endsWith('#page=163'));
assert(cd82&&cd83a&&cd83b);
assert(cd82.record.citation.endsWith('#page=176'));
assert.equal(pf274(cd82).total_parish_greek_catholic_population,'1670');
assert.equal(pf274(cd83a).total_parish_greek_catholic_population,'1696');
assert(!pf274(cd83b).total_parish_greek_catholic_population);
for(const x of [cd82,cd83b]){
 const f=pf274(x);assert.equal(f.reported_annual_chapel_services,'5');assert.equal(f.reported_consistory_approval_date,'1864-06-04');assert.equal(f.reported_governor_approval_date,'1864-06-16');assert.equal(f.reported_governor_approval_number,'29362');assert.equal(f.reported_Jewish_population,'56');assert.equal(f.reported_state_school_zlr,'300');
}
assert.equal(pf274(cd82).reported_consistory_approval_number,'1723');
assert.equal(pf274(cd83b).reported_consistory_approval_number,'1728');
assert(pf274(cd82).parallel_1883_approval_reference_as_printed.includes('1728'));
assert(pf274(cd83b).parallel_1882_approval_reference_as_read.includes('1723'));
const donor82=cd82.participants.find(p=>p.role==='reported_donor'),donor83=cd83b.participants.find(p=>p.role==='reported_donor');
assert.equal(donor82.person_id,donor83.person_id);
assert.equal(donor82.name_as_written,'Міхаиломъ Грущакомъ');
assert.equal(donor83.name_as_written,'Міхаиломъ Грушакомъ');
assert.equal(cd82.participants.find(p=>p.role==='parish_priest').person_id,'a3d6c440-e7cf-5e91-bd0a-35d5e20d246d');
assert.equal(cd83a.participants.find(p=>p.role==='parish_priest').person_id,'a3d6c440-e7cf-5e91-bd0a-35d5e20d246d');
for(const e of chapelDirs){assert(!e.house_number_original&&!d.relationships.some(r=>r.record_id===e.source_record_id)&&!d.house_observations.some(h=>h.record_id===e.source_record_id));assert.equal(e.date_precision,'year');}
assert.equal(ix.profile(donor82.person_id).timeline.filter(e=>e.event_type==='parish_directory').length,2);
assert(gedcom(d,donor82.person_id).includes('parish_directory (reported_donor)'));
for(const l of ['en','uk','pl','ru'])assert(translations[l].reported_donor);
console.log('Original 1882 and 1883 parish descriptions: exact local counts, chapel donor named across two source reports, conflicting approval reference retained, no fabricated death, house, construction or kinship.');

const rb1877=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1082 — Sambor Jewish births, 1877'&&e.row_locator==='Consecutive entry 38, pp. 17–18');
assert.equal(rb1877.length,2);
const rbBirth={...rb1877.find(e=>e.event_type==='birth')},rbNaming=rb1877.find(e=>e.event_type==='jewish_naming');
rbBirth.participants=d.observations.filter(o=>o.event_id===rbBirth.id);
assert(rbBirth&&rbNaming);assert.equal(rbBirth.date_normalized,'1877-03-08');assert.equal(rbNaming.date_normalized,'1877-03-10');
assert.equal(rbBirth.source_record_id,rbNaming.source_record_id);
const rbRecord=ix.records.get(rbBirth.source_record_id);
assert(rbRecord.citation.endsWith('PL_1_300_1082_0009.jpg'));assert(rb1877.every(e=>!e.house_number_original&&e.locality_original==='Woloszcza'));
const rbChild=rbBirth.participants.find(p=>p.role==='child'),rbMother=rbBirth.participants.find(p=>p.role==='mother'),rbGrandfather=rbBirth.participants.find(p=>p.role==='maternal_grandfather_reference'),rbGrandmother=rbBirth.participants.find(p=>p.role==='maternal_grandmother_reference');
assert.equal(rbChild.name_as_written,'Ruchel Diamantstein');assert.equal(rbMother.name_as_written,'Feige Diamantstein');assert.equal(rbGrandfather.person_id,'d7da88ff-9c4f-5d07-b509-e3fb2ce97624');assert.equal(rbGrandmother.name_as_written,'Lea Diamantstein');
assert(!rbBirth.participants.some(p=>p.role==='father'));assert.equal(rbBirth.participants.find(p=>p.role==='mother_employer_reference').name_as_written,'Israel Weinfeld');
const rbRels=d.relationships.filter(r=>r.record_id===rbBirth.source_record_id);
assert.equal(rbRels.length,3);
for(const [a,p,b] of [[rbMother,'mother_of',rbChild],[rbGrandfather,'father_of',rbMother],[rbGrandmother,'mother_of',rbMother]])assert(rbRels.some(r=>r.subject_person_id===a.person_id&&r.predicate===p&&r.object_person_id===b.person_id));
assert(!d.house_observations.some(h=>h.record_id===rbBirth.source_record_id));
assert(gedcom(d,rbChild.person_id).includes('jewish_naming (child)'));
for(const l of ['en','uk','pl','ru'])assert(translations[l].jewish_naming&&translations[l].mother_employer_reference&&translations[l].naming_witness);
console.log('Original Sambor Jewish birth and naming entry: exact dates, explicit maternal pedigree, existing estate-holder identity, no invented father or household, independent naming in GEDCOM.');

const entry235=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1082 — Sambor Jewish births, 1877'&&e.row_locator==='Consecutive entry 235, pp. 123–124');
assert.equal(entry235.length,2);const entry235birth=entry235.find(e=>e.event_type==='birth'),entry235ritual=entry235.find(e=>e.event_type==='jewish_circumcision');
assert.equal(entry235birth.date_normalized,'1877-10-25');assert.equal(entry235ritual.date_normalized,'1877-10-31');
const entry235record=ix.records.get(entry235birth.source_record_id);assert(entry235record.citation.endsWith('PL_1_300_1082_0068.jpg'));
assert.equal(entry235record.fields.find(f=>f.field_key==='birth_house_column').value_as_written,'1/2');assert(entry235.every(e=>!e.house_number_original));assert(!d.house_observations.some(h=>h.record_id===entry235birth.source_record_id));
const eb=d.observations.filter(o=>o.event_id===entry235birth.id),er=d.observations.filter(o=>o.event_id===entry235ritual.id),ec=eb.find(o=>o.role==='child'),em=eb.find(o=>o.role==='mother'),eg=eb.find(o=>o.role==='maternal_grandfather_reference');
assert.equal(ec.name_as_written,'Berisch');assert.equal(em.name_as_written,'Reche Badian');assert.equal(eg.person_id,er.find(o=>o.role==='sandek_or_witness').person_id);assert(!eb.some(o=>o.role==='father'));
const r235=d.relationships.filter(r=>r.record_id===entry235birth.source_record_id);assert.equal(r235.length,4);assert(!r235.some(r=>r.predicate==='father_of'&&r.object_person_id===ec.person_id));assert(gedcom(d,ec.person_id).includes('jewish_circumcision (child)'));
const entry236=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1082 — Sambor Jewish births, 1877'&&e.row_locator==='Consecutive entry 236, pp. 123–124');assert.equal(entry236.length,1);assert.equal(entry236[0].event_type,'historical_residence_reference');assert.equal(entry236[0].locality_normalized,'Voloshcha');assert(!entry236[0].house_number_original);const e236o=d.observations.filter(o=>o.event_id===entry236[0].id);assert.equal(e236o.length,1);assert.equal(e236o[0].name_as_written,'Moses Kirschner');assert(!d.relationships.some(r=>r.record_id===entry236[0].source_record_id));assert(gedcom(d,e236o[0].person_id).includes('historical_residence_reference (named_resident)'));
for(const l of ['en','uk','pl','ru'])assert(translations[l].jewish_circumcision&&translations[l].historical_residence_reference&&translations[l].mother_religious_spouse_reference);
console.log('Original October 1877 register: local birth/circumcision and distinct residence reference, no inferred father or house links.');

const d483=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1081 — Sambor Jewish births, 1862–1876'&&e.row_locator==='Retrospective entry 483 ex 866, renumbered p. 124');
assert.equal(d483.length,1);
const e483=d483[0], rec483=ix.records.get(e483.source_record_id);
assert.equal(e483.event_type,'birth');assert.equal(e483.date_normalized,'1866');assert.equal(e483.date_precision,'year');assert.equal(e483.locality_original,'Wołoszczy');assert.equal(e483.locality_normalized,'Voloshcha');assert(!e483.house_number_original);
assert(rec483.citation.endsWith('PL_1_300_1081_0067.jpg'));
assert(rec483.fields.find(f=>f.field_key==='surname_correction').value_as_written.includes('Diamantstein, a nie Diamantenstein'));
const o483=d.observations.filter(o=>o.event_id===e483.id), c483=o483.find(o=>o.role==='child'), m483=o483.find(o=>o.role==='mother'), f483=o483.find(o=>o.role==='father');
assert.equal(o483.length,3);assert.equal(c483.name_as_written,'Dwora');assert.equal(m483.name_as_written,'Leja Altbach');assert.equal(f483.name_as_written,'Józef Diamantenstein');
assert.notEqual(f483.person_id,rbGrandfather.person_id);assert.notEqual(m483.person_id,rbGrandmother.person_id);
const rel483=d.relationships.filter(r=>r.record_id===e483.source_record_id);
assert.equal(rel483.length,3);for(const [a,p,b] of [[m483,'mother_of',c483],[f483,'father_of',c483],[f483,'spouse_of',m483]])assert(rel483.some(r=>r.subject_person_id===a.person_id&&r.predicate===p&&r.object_person_id===b.person_id));
assert(!d.house_observations.some(h=>h.record_id===e483.source_record_id));assert(gedcom(d,c483.person_id).includes('1866'));assert(!gedcom(d,c483.person_id).includes('1 JAN 1866'));
console.log('Retrospective 1866 local birth: year-only precision, explicit parents, later surname correction and external marriage context; no invented date, house or cross-record match.');
const d830=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1081 — Sambor Jewish births, 1862–1876'&&e.row_locator==='Retrospective entry 830, renumbered p. 130');assert.equal(d830.length,1);
const e830=d830[0],r830=ix.records.get(e830.source_record_id),o830=d.observations.filter(o=>o.event_id===e830.id);
assert.equal(e830.date_normalized,'1869');assert.equal(e830.date_precision,'year');assert.equal(e830.locality_original,'Wołoszczy');assert.equal(e830.locality_normalized,'Voloshcha');assert(!e830.house_number_original);
assert.equal(o830.length,3);assert.equal(o830.find(o=>o.role==='child').name_as_written,'Dawid Leib');assert.notEqual(o830.find(o=>o.role==='child').person_id,c483.person_id);
assert.equal(o830.find(o=>o.role==='father').person_id,f483.person_id);assert.equal(o830.find(o=>o.role==='mother').person_id,m483.person_id);
assert(r830.citation.endsWith('PL_1_300_1081_0072.jpg'));assert(r830.fields.find(f=>f.field_key==='father_surname_correction').value_as_written.includes('Diamantstein, a nie Diamantenstein'));
assert(r830.fields.find(f=>f.field_key==='parent_marriage_context').value_normalized.startsWith('1892-01-07'));
assert(rec483.fields.find(f=>f.field_key==='parent_marriage_context').value_normalized.includes('certificate'));
assert.equal(d.relationships.filter(r=>r.record_id===e830.source_record_id).length,3);assert(!d.house_observations.some(h=>h.record_id===e830.source_record_id));
console.log('Retrospective 1869 local birth: same parents based on exact marriage certificate, year-only date, distinct child, and surname correction verified.');

const d130=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1081 — Sambor Jewish births, 1862–1876'&&e.row_locator==='Retrospective entry 130, renumbered p. 144');assert.equal(d130.length,1);
const e130=d130[0],r130=ix.records.get(e130.source_record_id),o130=d.observations.filter(o=>o.event_id===e130.id);
assert.equal(e130.date_normalized,'1875');assert.equal(e130.date_precision,'year');assert.equal(e130.locality_original,'Wołoszczy');assert.equal(e130.locality_normalized,'Voloshcha');assert(!e130.house_number_original);
assert.equal(o130.length,3);assert.equal(o130.find(o=>o.role==='child').name_as_written,'Scheindel');
assert.notEqual(o130.find(o=>o.role==='child').person_id,c483.person_id);
assert.notEqual(o130.find(o=>o.role==='child').person_id,o830.find(o=>o.role==='child').person_id);
assert.equal(o130.find(o=>o.role==='father').person_id,f483.person_id);assert.equal(o130.find(o=>o.role==='mother').person_id,m483.person_id);
assert(r130.citation.endsWith('PL_1_300_1081_0084.jpg'));assert(r130.fields.find(f=>f.field_key==='father_surname_correction').value_as_written.includes('Diamantstein, a nie Diamantenstein'));
assert.equal(d.relationships.filter(r=>r.record_id===e130.source_record_id).length,3);assert(!d.house_observations.some(h=>h.record_id===e130.source_record_id));
console.log('Retrospective 1875 local birth: precise source citation, three distinct siblings, same parents from independent certificate references, no invented exact dates or household.');

const itzigEvents=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1083 — Sambor Jewish births, 1878'&&e.row_locator==='Consecutive entry 90, Blatt 23');
assert.equal(itzigEvents.length,2);
const ib=itzigEvents.find(e=>e.event_type==='birth'),ic=itzigEvents.find(e=>e.event_type==='jewish_circumcision');
assert.equal(ib.date_normalized,'1878-04-02');assert.equal(ic.date_normalized,'1878-04-09');
assert.equal(ib.locality_normalized,'Zady (hamlet of Voloshcha)');assert.equal(ic.locality_normalized,'Voloshcha');
const ir=ix.records.get(ib.source_record_id);assert(ir.citation.endsWith('PL_1_300_1083_0024.jpg'));
assert.equal(ir.fields.find(f=>f.field_key==='birth_house_column').value_as_written,'228');
assert.equal(ir.fields.find(f=>f.field_key==='circumcision_house_column').value_as_written,'228');
assert(!d.house_observations.some(h=>h.record_id===ib.source_record_id));assert(itzigEvents.every(e=>!e.house_number_original));
const io=d.observations.filter(o=>o.event_id===ib.id),ichild=io.find(o=>o.role==='child');
assert.equal(ichild.name_as_written,'Itzig');assert(!io.some(o=>o.role==='father'));
const irels=d.relationships.filter(r=>r.record_id===ib.source_record_id);assert.equal(irels.length,4);assert(!irels.some(r=>r.predicate==='father_of'&&r.object_person_id===ichild.person_id));
assert(gedcom(d,ichild.person_id).includes('jewish_circumcision (child)'));
console.log('Original Jewish birth entry 90: distinct Zady birth and Voloshcha circumcision, qualified house readings, no presumed paternity or property continuity.');
const remainingJewish1878=[
 [287,72,'0075','Sosie','1878-09-29','1878-09-30','jewish_naming','na podgard [qualified reading]'],
 [292,73,'0076','Dwore Rifka','1878-10-04','1878-10-05','jewish_naming','in der M…dirie [uncertain nonnumeric reading]'],
 [300,75,'0078','Berl','1878-10-16','1878-10-20','jewish_circumcision','20'],
 [309,78,'0081','Mendel','1878-10-29','1878-11-06','jewish_circumcision','233'],
 [357,90,'0093','Sure','1878-12-12','1878-12-14','jewish_naming','274'],
];
for(const [no,blatt,scan,name,bdate,ndate,kind,house] of remainingJewish1878){
 const es=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1083 — Sambor Jewish births, 1878'&&e.row_locator===`Consecutive entry ${no}, Blatt ${blatt}`);
 assert.equal(es.length,2);
 const b=es.find(e=>e.event_type==='birth'),n=es.find(e=>e.event_type===kind);
 assert.equal(b.date_normalized,bdate);assert.equal(n.date_normalized,ndate);
 assert(es.every(e=>e.locality_normalized==='Voloshcha'&&!e.house_number_original));
 const rec=ix.records.get(b.source_record_id);
 assert(rec.citation.endsWith(`PL_1_300_1083_${scan}.jpg`));
 assert.equal(rec.fields.find(f=>f.field_key==='birth_house_column').value_as_written,house);
 assert(!d.house_observations.some(h=>h.record_id===b.source_record_id));
 const obs=d.observations.filter(o=>o.event_id===b.id),ch=obs.find(o=>o.role==='child');
 assert.equal(ch.name_as_written,name);assert(!obs.some(o=>o.role==='father'));
 const rels=d.relationships.filter(r=>r.record_id===b.source_record_id);
 assert.equal(rels.length,4);assert(!rels.some(r=>r.predicate==='father_of'&&r.object_person_id===ch.person_id));
 assert(gedcom(d,ch.person_id).includes(kind+' (child)'));
}
console.log('Five original 1878 Jewish entries: precise source, birth/naming dates, literal house columns, explicitly scoped religious spouse and maternal relatives, no inferred paternity.');
const jewish1879 = [
  [71,24,'0025','Lipe Dawid','1879-03-09','1879-03-16','jewish_circumcision','Voloshcha'],
  [152,51,'0052','Ruchel','1879-06-10','1879-06-14','jewish_naming','Zady (hamlet of Voloshcha)'],
  [265,88,'0089','Ettel','1879-10-15','1879-10-18','jewish_naming','Voloshcha'],
  [317,105,'0106','Eisig Hersch','1879-12-02','1879-12-09','jewish_circumcision','Voloshcha'],
];
for (const [no,blatt,scan,name,bdate,ndate,kind,locality] of jewish1879) {
  const es=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1084 — Sambor Jewish births, 1879'&&e.row_locator===`Consecutive entry ${no}, Blatt ${blatt}`);
  assert.equal(es.length,2);
  const b=es.find(e=>e.event_type==='birth'),n=es.find(e=>e.event_type===kind);
  assert.equal(b.date_normalized,bdate);assert.equal(n.date_normalized,ndate);
  assert(es.every(e=>e.locality_normalized===locality&&!e.house_number_original));
  const rec=ix.records.get(b.source_record_id);assert(rec.citation.endsWith(`PL_1_300_1084_${scan}.jpg`));
  assert.equal(rec.fields.find(f=>f.field_key==='father_column').value_as_written,'[blank]');
  assert(!d.house_observations.some(h=>h.record_id===b.source_record_id));
  const obs=d.observations.filter(o=>o.event_id===b.id),ch=obs.find(o=>o.role==='child');
  assert.equal(ch.name_as_written,name);assert(!obs.some(o=>o.role==='father'));
  const rels=d.relationships.filter(r=>r.record_id===b.source_record_id);
  assert.equal(rels.length,4);assert(!rels.some(r=>r.predicate==='father_of'&&r.object_person_id===ch.person_id));
  assert(gedcom(d,ch.person_id).includes(kind+' (child)'));
}
console.log('Four original 1879 Jewish entries: certified image citations, exact localities and dates, explicit maternal parentage, no assumed paternity or numbered houses.');
const badianRecords = ['06b002fe-aafa-5a44-8798-b9c72f5fc9cd','41532a0f-c02b-5577-8c3d-d6579c338396'];
const badianPairs = [
 ['4c2177d9-b332-55d4-9d19-3c4f28c00c18','41cf36fd-7ee3-58d9-8e39-13dd507e7250','mother'],
 ['1d7230e8-82b2-5f15-83ff-28429e62668f','c121c562-12c4-5a3a-a39c-69d55a99dcf5','maternal_grandfather_reference'],
 ['03ee33a1-3ea2-54ce-93c4-5fab2d906e5c','204a1850-4c55-5a9c-a83c-5ebd0a90bc1f','maternal_grandmother_reference'],
 ['52a87475-c97c-59ac-a398-0db7b5d51ad3','7086961f-4e8f-5696-8925-0806e8410ca4','mother_religious_spouse_reference'],
];
for(const [canonical,merged,role] of badianPairs) {
 assert.equal(d.redirects[merged],canonical);assert.equal(ix.profile(merged).id,canonical);
 const obs=d.observations.filter(o=>o.role===role&&o.person_id===canonical&&badianRecords.includes(o.source_record_id));
 assert.deepEqual(new Set(obs.map(o=>o.source_record_id)),new Set(badianRecords));
 const accepted=ix.profile(canonical).identity_decisions.filter(x=>x.candidate_person_id===canonical&&x.disposition==='accepted');
 assert(accepted.some(x=>badianRecords.every(r=>x.evidence.includes(r))));
}
const badianChildren=['f06ba637-d156-51e0-a7fc-e135c329786c','232421c7-1893-5997-b231-5837f8a91f4b'];
for(const ch of badianChildren) {assert(!d.redirects[ch]);assert(d.relationships.some(r=>r.predicate==='mother_of'&&r.subject_person_id===badianPairs[0][0]&&r.object_person_id===ch));assert(!d.relationships.some(r=>r.predicate==='father_of'&&r.object_person_id===ch));}
console.log('Two independent Badian family entries: four adult redirects supported by both originals; distinct children, no biological father inference.');
const diamRecords=['c33011f3-670e-5790-99ce-c599a98f87e6','346ae57c-70e2-57ff-9bc3-c5f56e24ad80','cc5ce32a-7ecd-5243-bb34-d688733a89b7'];
const diamIds=[
 ['b9b58b6a-b553-57e0-941c-8994bd67b4c2','193cccf2-e0d1-590b-963e-29dce69b7746','967c00b5-7b3a-5ef0-b985-ef5a238cda5f','mother'],
 ['d7da88ff-9c4f-5d07-b509-e3fb2ce97624','68add077-403e-581d-940d-ce497543c6b6','a5468d58-4d4b-5241-be09-04dc0349cc43','maternal_grandfather_reference'],
 ['f1dfb8d1-5be9-55c8-9322-822336b702bb','0adb09f5-938f-5773-9e8d-c72690af0c62','7f54e9d5-bea4-5a98-a55c-e1e7f6b18635','maternal_grandmother_reference'],
 ['8d0151d0-a0bb-504e-adb5-5724ecd5d6e5','46f40f90-2bf4-53e9-8746-8240f7399bca','ffd499ff-f04a-5b72-8c18-2c3e26077a63',null]
];
for(const [canonical,b,c,role] of diamIds){assert.equal(d.redirects[b],canonical);assert.equal(d.redirects[c],canonical);assert.equal(ix.profile(b).id,canonical);assert.equal(ix.profile(c).id,canonical);
 const obs=d.observations.filter(o=>o.person_id===canonical&&(!role||o.role===role)&&diamRecords.includes(o.source_record_id));assert.deepEqual(new Set(obs.map(o=>o.source_record_id)),new Set(diamRecords));
 const decisions=ix.profile(canonical).identity_decisions.filter(x=>x.candidate_person_id===canonical&&x.disposition==='accepted');assert(decisions.some(x=>diamRecords.every(r=>x.evidence.includes(r))));
}
for(const ch of ['b128cdd3-d760-58df-b85d-23f8fdc103b1','317ecdc4-62fe-54af-8d6d-622f33f5c020','280d9ecc-e629-5f11-9cb6-f61757be3bab']){assert(!d.redirects[ch]);assert(d.relationships.some(r=>r.predicate==='mother_of'&&r.subject_person_id===diamIds[0][0]&&r.object_person_id===ch));assert(!d.relationships.some(r=>r.predicate==='father_of'&&r.object_person_id===ch));}
for(const separate of ['d8f80715-7327-50ca-8187-2dd05385ef28','b4d66160-d949-5dc3-9f6c-100ab7a29be3'])assert(!d.redirects[separate]);
console.log('Diamantstein family: three independent original records corroborate eight adult redirects; children, role variants and separate Weinfeld readings preserved.');

const eisigRecord=d.records.find(r=>r.archive_ref==='AGAD PL 1/300/1084 — Sambor Jewish births, 1879'&&r.row_locator==='Consecutive entry 317, Blatt 105');
assert(eisigRecord);const eisigEvents=d.events.filter(e=>e.source_record_id===eisigRecord.id);assert.equal(eisigEvents.length,2);
assert(ix.records.get(eisigRecord.id).fields.some(f=>f.field_key==='death_annotation'&&f.value_as_written.includes('Exact death date unresolved')));
const eisigObs=d.observations.filter(o=>o.source_record_id===eisigRecord.id);assert(eisigObs.some(o=>o.name_as_written==='Hudie Blumenkranz'&&o.role==='mother'));
const spouse317=eisigObs.find(o=>o.role==='mother_religious_spouse_reference'),sandek317=eisigObs.find(o=>o.role==='sandek_or_witness');assert.equal(spouse317.person_id,sandek317.person_id);
assert(eisigObs.some(o=>o.role==='circumciser'&&o.name_as_written.includes('Elias')));assert(!d.redirects[spouse317.person_id]);
console.log('Eisig Hersch: native-cited birth and circumcision, explicit blank father, qualified death annotation, independent source identities.');

const death303=d.records.find(r=>r.archive_ref==='AGAD PL 1/300/178 — Drohobycz Jewish deaths, 1881'&&r.row_locator==='Consecutive entry 303, Blatt 57');
assert(death303);const de303=d.events.filter(e=>e.source_record_id===death303.id);assert.equal(de303.length,2);
const dead303=de303.find(e=>e.event_type==='death'),bur303=de303.find(e=>e.event_type==='burial');assert.equal(dead303.date_normalized,'1881-11-27');assert.equal(bur303.date_normalized,'1881-11-29');assert(de303.every(e=>e.locality_normalized==='Drohobycz'&&!e.house_number_original));
const birthChild317=eisigObs.find(o=>o.role==='child');const deathObs303=d.observations.filter(o=>o.source_record_id===death303.id);
assert(deathObs303.some(o=>o.role==='deceased'&&o.name_as_written==='Eisig Blumenkranz'&&o.person_id===birthChild317.person_id));
assert(deathObs303.some(o=>o.role==='mother'&&o.person_id===eisigObs.find(o=>o.role==='mother').person_id));assert(deathObs303.some(o=>o.role==='named_adult_reference'&&o.person_id===spouse317.person_id));assert(!deathObs303.some(o=>o.role==='father'));
assert.equal(ix.records.get(eisigRecord.id).fields.find(f=>f.field_key==='death_annotation_verified_record').value_normalized,death303.id);assert.equal(ix.records.get(death303.id).fields.find(f=>f.field_key==='cross_reference_birth_record').value_normalized,eisigRecord.id);
assert(!d.relationships.some(r=>r.record_id===death303.id&&r.predicate==='father_of'));
assert(!d.house_observations.some(h=>h.record_id===death303.id));
console.log('Directly cross-referenced death entry 303: stable child identity, original surname, two dates, maternal evidence and no inferred paternity or house association.');

const jewish1880 = [
  [52,18,'0018','Sojne','1880-02-02','1880-02-09','jewish_circumcision','N° 3'],
  [63,21,'0021','Ettie','1880-02-15','1880-02-16','jewish_naming','N° 4'],
  [148,50,'0051','Pinches Moses [first given name qualified]','1880-05-09','1880-05-16','jewish_circumcision','N° 15'],
];
for(const [no,blatt,scan,name,bdate,ndate,kind,house] of jewish1880){
 const es=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1085 — Sambor Jewish births, 1880'&&e.row_locator===`Consecutive entry ${no}, Blatt ${blatt}`);assert.equal(es.length,2);
 const b=es.find(e=>e.event_type==='birth'),n=es.find(e=>e.event_type===kind);assert.equal(b.date_normalized,bdate);assert.equal(n.date_normalized,ndate);assert(es.every(e=>e.locality_normalized==='Voloshcha'&&!e.house_number_original));
 const rec=ix.records.get(b.source_record_id);assert(rec.citation.endsWith(`PL_1_300_1085_${scan}.jpg`));assert.equal(rec.fields.find(f=>f.field_key==='father_column').value_as_written,'[blank]');assert.equal(rec.fields.find(f=>f.field_key==='birth_house_column').value_as_written,house);assert(!d.house_observations.some(h=>h.record_id===b.source_record_id));
 if(no===52)assert(rec.fields.find(f=>f.field_key==='birth_date').value_as_written.includes('day reading qualified'));
 const obs=d.observations.filter(o=>o.event_id===b.id),ch=obs.find(o=>o.role==='child');assert.equal(ch.name_as_written,name);assert(!obs.some(o=>o.role==='father'));assert(!d.redirects[ch.person_id]);
 const rels=d.relationships.filter(r=>r.record_id===b.source_record_id);assert.equal(rels.length,4);assert(!rels.some(r=>r.predicate==='father_of'&&r.object_person_id===ch.person_id));assert(gedcom(d,ch.person_id).includes(kind+' (child)'));
}
console.log('Three original 1880 Jewish entries: literal house columns, qualified dates, distinct children and no inferred paternity or house equivalence.');

const r148=d.events.find(e=>e.archive_ref==='AGAD PL 1/300/1085 — Sambor Jewish births, 1880'&&e.row_locator==='Consecutive entry 148, Blatt 50'&&e.event_type==='birth');
assert(r148);
const o148=d.observations.filter(o=>o.event_id===r148.id);
assert.equal(o148.find(o=>o.role==='mother').person_id,'d80655fa-8924-58ba-9376-6c42f3d0c023');
assert.equal(o148.find(o=>o.role==='mother_religious_spouse_reference').person_id,'adc7059e-6b55-50dd-9b73-3d11ce9de9a8');
const g148=ix.records.get(r148.source_record_id).fields.find(f=>f.field_key==='maternal_grandparents_context');
assert(g148.value_as_written.includes('identities remain unresolved'));
console.log('1880 entry 148: corroborated mother and religious spouse linked; conflicting maternal grandparents preserved independently.');

const late1880=[
 [271,91,'0094','Ruchel','1880-10-18','1880-10-18','Woloszcza','Woloszcza','Voloshcha','N° 26','57726a7e-9c25-5108-be5a-19a4bd8bb6e2','6d790e0c-f28c-50ec-bfae-73fb105d17d3'],
 [300,100,'0105','Rifka','1880-11-19','1880-11-20','Zade bei Woloszcza','Zade','Zady (hamlet of Voloshcha)','N° 1/2','4c2177d9-b332-55d4-9d19-3c4f28c00c18','52a87475-c97c-59ac-a398-0db7b5d51ad3'],
];
const lateChildren=new Set();
for(const [no,blatt,scan,name,bdate,ndate,bl,nl,loc,house,mid,sid] of late1880){
 const es=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1085 — Sambor Jewish births, 1880'&&e.row_locator===`Consecutive entry ${no}, Blatt ${blatt}`);
 assert.equal(es.length,2);
 const b=es.find(e=>e.event_type==='birth'),n=es.find(e=>e.event_type==='jewish_naming');
 assert(b&&n);assert.equal(b.date_normalized,bdate);assert.equal(n.date_normalized,ndate);assert.equal(b.locality_original,bl);assert.equal(n.locality_original,nl);
 assert(es.every(e=>e.locality_normalized===loc&&!e.house_number_original));
 const rec=ix.records.get(b.source_record_id);assert(rec.citation.endsWith(`PL_1_300_1085_${scan}.jpg`));
 assert.equal(rec.fields.find(f=>f.field_key==='father_column').value_as_written,'[blank]');
 for(const key of ['birth_house_column','naming_house_column'])assert.equal(rec.fields.find(f=>f.field_key===key).value_as_written,house);
 assert(rec.fields.find(f=>f.field_key==='death_annotation').value_as_written.includes('independent original not yet verified'));
 assert(!d.house_observations.some(h=>h.record_id===b.source_record_id));
 const obs=d.observations.filter(o=>o.event_id===b.id),nobs=d.observations.filter(o=>o.event_id===n.id),ch=obs.find(o=>o.role==='child');
 assert.equal(ch.name_as_written,name);assert.equal(ch.person_id,nobs.find(o=>o.role==='child').person_id);assert(!d.redirects[ch.person_id]);lateChildren.add(ch.person_id);
 assert.equal(obs.find(o=>o.role==='mother').person_id,mid);assert.equal(obs.find(o=>o.role==='mother_religious_spouse_reference').person_id,sid);
 assert(!obs.some(o=>o.role==='father'));const rels=d.relationships.filter(r=>r.record_id===b.source_record_id);assert.equal(rels.length,4);assert(!rels.some(r=>r.predicate==='father_of'&&r.object_person_id===ch.person_id));
 if(no===271)assert(rec.fields.find(f=>f.field_key==='maternal_grandparents_context').value_as_written.includes('retain independently attributed observations'));
 if(no===300){
  assert.equal(obs.find(o=>o.role==='maternal_grandfather_reference').person_id,'1d7230e8-82b2-5f15-83ff-28429e62668f');
  assert.equal(obs.find(o=>o.role==='maternal_grandmother_reference').person_id,'03ee33a1-3ea2-54ce-93c4-5fab2d906e5c');
  assert.equal(nobs.find(o=>o.role==='sandek_or_witness').person_id,sid);
 }
}
assert.equal(lateChildren.size,2);
console.log('1880 entries 271 and 300: corroborated adults, distinct children, original locality and fractional house, witness/spouse reuse, no unverified death or paternity.');

const new1881=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1086 — Sambor Jewish births, 1881'&&e.row_locator==='Consecutive entry 30, Blatt 10');
assert.equal(new1881.length,2);assert(new1881.every(e=>e.date_normalized==='1881-02-14'&&e.locality_normalized==='Voloshcha'&&!e.house_number_original));
const birth1881=new1881.find(e=>e.event_type==='birth'),name1881=new1881.find(e=>e.event_type==='jewish_naming');assert(birth1881&&name1881);
const rr1881=ix.records.get(birth1881.source_record_id);assert(rr1881.citation.endsWith('PL_1_300_1086_0010.jpg'));
for(const field of ['birth_house_column','naming_house_column'])assert.equal(rr1881.fields.find(f=>f.field_key===field).value_as_written,'N° 274');
assert.equal(rr1881.fields.find(f=>f.field_key==='father_column').value_as_written,'[blank]');
assert(!d.house_observations.some(h=>h.record_id===birth1881.source_record_id));
const ob1881=d.observations.filter(o=>o.event_id===birth1881.id),child1881=ob1881.find(o=>o.role==='child');assert.equal(child1881.name_as_written,'Malke');
assert.notEqual(child1881.person_id,'77695529-d7c0-5b50-9250-2a60a9375581');
assert.equal(ob1881.find(o=>o.role==='mother').person_id,'343362d9-eb97-5e37-b204-59785753bd1d');
assert.equal(ob1881.find(o=>o.role==='mother_religious_spouse_reference').person_id,'ac856612-a1f6-5d33-8825-96906a44777e');
assert.equal(ob1881.find(o=>o.role==='maternal_grandfather_reference').person_id,'2f7d4f75-d5ea-5505-8305-fec6fc49f7f4');
assert.notEqual(ob1881.find(o=>o.role==='maternal_grandmother_reference').person_id,'6f3f348f-bdc7-5606-922e-943fa6ccec08');
assert(!ob1881.some(o=>o.role==='father'));assert(!d.relationships.some(r=>r.record_id===birth1881.source_record_id&&r.predicate==='father_of'&&r.object_person_id===child1881.person_id));
console.log('1881 entry 30: original birth and naming, corroborated three adults, independent grandmother, no inferred paternity or house equivalence.');

const osiasEvents=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1086 — Sambor Jewish births, 1881'&&e.row_locator==='Consecutive entry 319, Blatt 106');
assert.equal(osiasEvents.length,2);
const osiasBirth=osiasEvents.find(e=>e.event_type==='birth'),osiasNaming=osiasEvents.find(e=>e.event_type==='jewish_circumcision');
assert(osiasBirth&&osiasNaming);assert.equal(osiasBirth.date_normalized,'1881-12-17');assert.equal(osiasNaming.date_normalized,'1881-12-24');
assert(osiasEvents.every(e=>e.locality_normalized==='Voloshcha'&&!e.house_number_original));
const osiasRecord=ix.records.get(osiasBirth.source_record_id);assert(osiasRecord.citation.endsWith('PL_1_300_1086_0106.jpg'));
for(const field of ['birth_house_column','circumcision_house_column'])assert.equal(osiasRecord.fields.find(f=>f.field_key===field).value_as_written,'N° 1');
assert.equal(osiasRecord.fields.find(f=>f.field_key==='father_column').value_as_written,'[blank]');
assert(!d.house_observations.some(h=>h.record_id===osiasBirth.source_record_id));
const osiasObs=d.observations.filter(o=>o.event_id===osiasBirth.id),osiasCeremonyObs=d.observations.filter(o=>o.event_id===osiasNaming.id),osiasChild=osiasObs.find(o=>o.role==='child');
assert.equal(osiasChild.name_as_written,'Osias');
assert.equal(osiasObs.find(o=>o.role==='mother').person_id,'4c2177d9-b332-55d4-9d19-3c4f28c00c18');
assert.equal(osiasObs.find(o=>o.role==='mother_religious_spouse_reference').person_id,'52a87475-c97c-59ac-a398-0db7b5d51ad3');
assert.equal(osiasObs.find(o=>o.role==='maternal_grandfather_reference').person_id,'1d7230e8-82b2-5f15-83ff-28429e62668f');
assert.equal(osiasObs.find(o=>o.role==='maternal_grandmother_reference').person_id,'03ee33a1-3ea2-54ce-93c4-5fab2d906e5c');
assert.notEqual(osiasCeremonyObs.find(o=>o.role==='circumciser').person_id,osiasObs.find(o=>o.role==='maternal_grandfather_reference').person_id);
assert(!osiasObs.some(o=>o.role==='father'));const osiasRels=d.relationships.filter(r=>r.record_id===osiasBirth.source_record_id);
assert.equal(osiasRels.length,4);assert(!osiasRels.some(r=>r.predicate==='father_of'&&r.object_person_id===osiasChild.person_id));
console.log('1881 entry 319: correct birth/circumcision and literal house, corroborated four adults, independent role observations, no inferred paternity.');

const taubeEvents=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1086 — Sambor Jewish births, 1881'&&e.row_locator==='Consecutive entry 339, Blatt 113');
assert.equal(taubeEvents.length,2);
const taubeBirth=taubeEvents.find(e=>e.event_type==='birth'),taubeNaming=taubeEvents.find(e=>e.event_type==='jewish_naming');
assert(taubeBirth&&taubeNaming);assert.equal(taubeBirth.date_normalized,'1881-12-31');assert.equal(taubeNaming.date_normalized,'1882-01-01');
assert.equal(taubeBirth.locality_normalized,'Zady (hamlet of Voloshcha)');assert.equal(taubeNaming.locality_normalized,'Voloshcha');
assert(taubeEvents.every(e=>!e.house_number_original));const taubeRecord=ix.records.get(taubeBirth.source_record_id);assert(taubeRecord.citation.endsWith('PL_1_300_1086_0113.jpg'));
for(const k of ['birth_house_column','naming_house_column'])assert.equal(taubeRecord.fields.find(f=>f.field_key===k).value_as_written,'N° 1');
assert.equal(taubeRecord.fields.find(f=>f.field_key==='father_column').value_as_written,'[blank]');
assert(taubeRecord.fields.find(f=>f.field_key==='death_annotation').value_as_written.includes('independent original not yet verified'));
assert(!d.house_observations.some(h=>h.record_id===taubeBirth.source_record_id));
const taubeObs=d.observations.filter(o=>o.event_id===taubeBirth.id),taubeChild=taubeObs.find(o=>o.role==='child');
assert.equal(taubeChild.name_as_written,'Taube');assert.notEqual(taubeChild.person_id,'fd380e24-412c-54a3-b7b1-68e289eea219');
for(const [role,id] of Object.entries({mother:'d3ddd21d-8fbd-5211-931c-431507513c43',mother_religious_spouse_reference:'ab46ae73-ff79-5016-bae9-7b8c38a13c1c',maternal_grandfather_reference:'3542efb5-16b1-5c36-b1c4-0f0ba3e2f112',maternal_grandmother_reference:'6f174784-71ff-545a-b244-edba78a50cbe'}))assert.equal(taubeObs.find(o=>o.role===role).person_id,id);
assert(!taubeObs.some(o=>o.role==='father'));assert(!d.relationships.some(r=>r.record_id===taubeBirth.source_record_id&&r.predicate==='father_of'&&r.object_person_id===taubeChild.person_id));
console.log('1881 entry 339: independently corroborated four adults; separate Zady birth and Voloshcha naming; unverified death annotation retained, no inferred paternity.');

for(const q of [
 {row:'Consecutive entry 19, Blatt 7',scan:'0007',name:'Pessel',birth:'1882-01-13',ceremony:'1882-01-14',type:'jewish_naming',house:'N° 3',adults:{mother:'b9b58b6a-b553-57e0-941c-8994bd67b4c2',mother_religious_spouse_reference:'8d0151d0-a0bb-504e-adb5-5724ecd5d6e5',maternal_grandfather_reference:'d7da88ff-9c4f-5d07-b509-e3fb2ce97624',maternal_grandmother_reference:'f1dfb8d1-5be9-55c8-9322-822336b702bb'}},
 {row:'Consecutive entry 27, Blatt 9',scan:'0009',name:'Owadie Dawid [first name reading qualified]',birth:'1882-01-20',ceremony:'1882-01-27',type:'jewish_circumcision',house:'N° 20',adults:{mother:'5888a63e-1632-5e1b-8ea8-4da0fd63503a',mother_religious_spouse_reference:'0fef1ed5-4143-5782-a2f1-420c826083cc',maternal_grandfather_reference:'95f640a8-fdde-59ed-befd-49773759a77d',maternal_grandmother_reference:'45d87100-77ab-5e49-bc8d-3585dbcda990'}}
]){
 const e=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1087 — Sambor Jewish births, 1882'&&e.row_locator===q.row);assert.equal(e.length,2);
 const b=e.find(e=>e.event_type==='birth'),n=e.find(e=>e.event_type===q.type);assert(b&&n);assert.equal(b.date_normalized,q.birth);assert.equal(n.date_normalized,q.ceremony);assert(e.every(x=>x.locality_normalized==='Voloshcha'&&!x.house_number_original));
 const rr=ix.records.get(b.source_record_id);assert(rr.citation.endsWith('PL_1_300_1087_'+q.scan+'.jpg'));assert.equal(rr.fields.find(x=>x.field_key==='father_column').value_as_written,'[blank]');
 assert.equal(rr.fields.find(x=>x.field_key==='birth_house_column').value_as_written,q.house);assert.equal(rr.fields.find(x=>x.field_key===(q.type==='jewish_naming'?'naming_house_column':'circumcision_house_column')).value_as_written,q.house);
 assert(rr.fields.find(x=>x.field_key==='death_annotation').value_as_written.includes('independent original not yet verified'));
 assert(!d.house_observations.some(h=>h.record_id===b.source_record_id));
 const obs=d.observations.filter(o=>o.event_id===b.id),child=obs.find(o=>o.role==='child');assert.equal(child.name_as_written,q.name);
 for(const [role,id] of Object.entries(q.adults)){assert.equal(obs.find(o=>o.role===role).person_id,id);assert.notEqual(child.person_id,id);}
 assert.notEqual(child.person_id,'d8c85bc5-92de-5f8b-8260-bee2cde22bce');assert(!obs.some(o=>o.role==='father'));assert(!d.relationships.some(r=>r.record_id===b.source_record_id&&r.predicate==='father_of'&&r.object_person_id===child.person_id));
}
console.log('1882 entries 19 and 27: native cited births/naming, adult identities corroborated, distinct children, literal houses, qualified death annotations; no inferred paternity.');

{
 const ev=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1087 — Sambor Jewish births, 1882'&&e.row_locator==='Consecutive entry 161, Blatt 54');
 assert.equal(ev.length,2);const b=ev.find(e=>e.event_type==='birth'),n=ev.find(e=>e.event_type==='jewish_naming');
 assert(b&&n);assert.equal(b.date_normalized,'1882-05-23');assert.equal(n.date_normalized,'1882-05-24');assert(ev.every(e=>e.locality_normalized==='Voloshcha'&&!e.house_number_original));
 const r=ix.records.get(b.source_record_id);assert(r.citation.endsWith('PL_1_300_1087_0054.jpg'));
 const f=Object.fromEntries(r.fields.map(x=>[x.field_key,x.value_as_written]));assert.equal(f.birth_house_column,'N° 41');assert.equal(f.naming_house_column,'N° 41');assert.equal(f.father_column,'[blank]');assert.equal(f.birth_status,'nieślubne');assert(!f.death_annotation);assert(f.sandek_or_witness.includes('not yet confidently deciphered'));
 const o=d.observations.filter(x=>x.event_id===b.id),child=o.find(x=>x.role==='child');assert.equal(child.name_as_written,'Sittle [qualified reading]');assert.notEqual(child.person_id,'32d8061b-ff4f-5237-8542-d240173bd1e5');
 for(const [role,id] of Object.entries({mother:'753da910-3958-5eac-9186-05e37c7542d5',mother_religious_spouse_reference:'f3062b05-619c-5516-8477-05e1e80c0863',maternal_grandfather_reference:'6728f3e8-19db-54db-b33d-d0a60aa817f0',maternal_grandmother_reference:'f08a9479-cdc9-5750-bdaa-a253d9d00538'})){assert.equal(o.find(x=>x.role===role).person_id,id);assert.notEqual(child.person_id,id);}
 assert(!o.some(x=>x.role==='father'));assert(!d.observations.some(x=>x.event_id===n.id&&x.role==='sandek_or_witness'));assert(!d.house_observations.some(x=>x.record_id===b.source_record_id));assert(!d.relationships.some(x=>x.record_id===b.source_record_id&&x.predicate==='father_of'&&x.object_person_id===child.person_id));
}
console.log('1882 entry161: Polish register columns, corroborated adult identities, distinct child, no fictional witness, father, death or property link.');

{
 const ev=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1087 — Sambor Jewish births, 1882'&&e.row_locator==='Consecutive entry 275, Blatt 92');
 assert.equal(ev.length,2);const b=ev.find(e=>e.event_type==='birth'),n=ev.find(e=>e.event_type==='jewish_circumcision');
 assert(b&&n);assert.equal(b.date_normalized,'1882-10-02');assert.equal(n.date_normalized,'1882-10-09');assert(ev.every(e=>e.locality_normalized==='Voloshcha'&&!e.house_number_original));
 const r=ix.records.get(b.source_record_id);assert(r.citation.endsWith('PL_1_300_1087_0096.jpg'));
 const f=Object.fromEntries(r.fields.map(x=>[x.field_key,x.value_as_written]));assert.equal(f.birth_house_column,'N° 8');assert.equal(f.circumcision_house_column,'N° 8');assert.equal(f.father_column,'[blank]');assert.equal(f.birth_status,'nieślubne');assert(f.death_annotation.includes('pending independent original verification'));assert(f.maternal_grandparents_context.includes('Badian'));
 const o=d.observations.filter(x=>x.event_id===b.id),child=o.find(x=>x.role==='child');assert.equal(child.name_as_written,'Moses Salomon');assert.notEqual(child.person_id,'e8ba595f-dbcb-53fb-ac23-85ac50d219d8');
 for(const [role,id] of Object.entries({mother:'80f1fce4-51ee-519a-bb7c-967deb6cd6f7',mother_religious_spouse_reference:'9341869f-c61d-5bf1-8531-24500b3ec0d7',maternal_grandfather_reference:'93b2c9a6-5753-51d4-8b87-14c0db37ae6f',maternal_grandmother_reference:'346dac48-29eb-5fc1-aab4-d71245035874'})){assert.equal(o.find(x=>x.role===role).person_id,id);assert.notEqual(child.person_id,id);}
 assert(o.find(x=>x.role==='maternal_grandmother_reference').name_as_written.includes('Blumenkranz'));
 assert(d.observations.some(x=>x.person_id==='346dac48-29eb-5fc1-aab4-d71245035874'&&x.name_as_written.includes('Badian')));
 assert(!o.some(x=>x.role==='father'));assert(!d.house_observations.some(x=>x.record_id===b.source_record_id));assert(!d.relationships.some(x=>x.record_id===b.source_record_id&&x.predicate==='father_of'&&x.object_person_id===child.person_id));
}
console.log('1882 entry 275: distinct child and original sources, corroborated adults with conflicting surname evidence, literal house, no inferred father/death/property identity.');

for(const [entry,blatt,scan,dates,house,roles] of [[298,99,'0103',['1882-10-24','1882-10-31'],'N° 133',{'sandek_or_witness':'8488a7ce-1d72-5921-9ce0-948f25196da1'}],[349,116,'0120',['1882-12-22','1882-12-29'],'N° 17',{'mother':'57726a7e-9c25-5108-be5a-19a4bd8bb6e2','mother_religious_spouse_reference':'6d790e0c-f28c-50ec-bfae-73fb105d17d3','maternal_grandfather_reference':'4f1893da-1844-5634-9747-d377c93bc295','maternal_grandmother_reference':'210fe86c-8d87-571c-ab20-f1b214b5fb7a'}]]) {
 const ev=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1087 — Sambor Jewish births, 1882'&&e.row_locator===`Consecutive entry ${entry}, Blatt ${blatt}`);
 assert.equal(ev.length,2); const b=ev.find(e=>e.event_type==='birth'),n=ev.find(e=>e.event_type==='jewish_circumcision');assert(b&&n);assert.deepEqual([b.date_normalized,n.date_normalized],dates);assert(ev.every(e=>e.locality_normalized==='Voloshcha'&&!e.house_number_original));
 const r=ix.records.get(b.source_record_id);assert(r.citation.endsWith(`PL_1_300_1087_${scan}.jpg`));const f=Object.fromEntries(r.fields.map(x=>[x.field_key,x.value_as_written]));assert.equal(f.birth_house_column,house);assert.equal(f.circumcision_house_column,house);assert.equal(f.father_column,'[blank]');assert.equal(f.birth_status,'nieślubne');
 const o=d.observations.filter(x=>x.record_id===b.source_record_id||ev.some(e=>e.id===x.event_id));const child=o.find(x=>x.role==='child');assert(child);for(const [role,id] of Object.entries({...roles,circumciser:'cc9f8c10-8953-5f56-a85c-ea7de5dd0a3c',naming_attendant_reference:'31b1f3c6-bd59-5fd9-86ce-5fb461dabbc5'})){assert.equal(o.find(x=>x.role===role).person_id,id);assert.notEqual(child.person_id,id);}
 assert(!o.some(x=>x.role==='father'));assert(!d.house_observations.some(x=>x.record_id===b.source_record_id));assert(!d.relationships.some(x=>x.record_id===b.source_record_id&&x.predicate==='father_of'&&x.object_person_id===child.person_id));if(entry===349)assert(f.death_annotation.includes('independent source pending'));
}
console.log('1882 entries 298 and 349: distinct records, corroborated recurring adults, source-only house and death references.');
for (const [entry,blatt,scan,dates,house,rite,ack] of [[16,6,'0006',['1883-01-11','1883-01-18'],'N° 274','jewish_circumcision',false],[43,15,'0015',['1883-02-02','1883-02-08'],'N° 1','jewish_naming',true]]) {
 const ev=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1088 — Sambor Jewish births, 1883'&&e.row_locator===`Consecutive entry ${entry}, Blatt ${blatt}`);assert.equal(ev.length,2);
 const b=ev.find(e=>e.event_type==='birth'),n=ev.find(e=>e.event_type===rite);assert(b&&n);assert.deepEqual([b.date_normalized,n.date_normalized],dates);assert(ev.every(e=>e.locality_normalized==='Voloshcha'&&!e.house_number_original));
 const r=ix.records.get(b.source_record_id);assert(r.citation.endsWith(`PL_1_300_1088_${scan}.jpg`));const f=Object.fromEntries(r.fields.map(x=>[x.field_key,x.value_as_written]));assert.equal(f.birth_house_column,house);assert.equal(f[(ack?'naming':'circumcision')+'_house_column'],house);assert.equal(f.birth_status,'nieślubne');
 const o=d.observations.filter(x=>x.record_id===b.source_record_id||ev.some(e=>e.id===x.event_id));const child=o.find(x=>x.role==='child');assert(child);assert(!d.house_observations.some(x=>x.record_id===b.source_record_id));const father=d.relationships.filter(x=>x.record_id===b.source_record_id&&x.predicate==='father_of'&&x.object_person_id===child.person_id);assert.equal(father.length,ack?1:0);
 if(ack){assert(f.paternity_acknowledgment.includes('declared himself father'));assert(f.marriage_annotation.includes('independent marriage record pending'));assert.equal(o.find(x=>x.role==='father').person_id,o.find(x=>x.role==='mother_religious_spouse_reference').person_id);assert.equal(o.find(x=>x.role==='maternal_grandfather_reference').person_id,'d7da88ff-9c4f-5d07-b509-e3fb2ce97624');assert.notEqual(o.find(x=>x.role==='naming_attendant_reference').person_id,'c3c6d997-4d03-503a-9c52-f442141d9a2f');}else{assert.equal(f.father_column,'[blank]');assert.equal(o.find(x=>x.role==='mother').person_id,'343362d9-eb97-5e37-b204-59785753bd1d');assert.notEqual(child.person_id,'2f7d4f75-d5ea-5505-8305-fec6fc49f7f4');}
}
console.log('1883 entries 16 and 43: distinct source observations, express paternity acknowledgment separated from nonmarital status and unverified marriage annotation.');

{
 const ev=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1088 — Sambor Jewish births, 1883'&&e.row_locator==='Consecutive entry 98, Blatt 33');assert.equal(ev.length,2);
 const b=ev.find(e=>e.event_type==='birth'),n=ev.find(e=>e.event_type==='jewish_naming');assert(b&&n);assert.deepEqual([b.date_normalized,n.date_normalized],['1883-04-16','1883-04-21']);assert(ev.every(e=>e.locality_normalized==='Voloshcha'&&!e.house_number_original));
 const r=ix.records.get(b.source_record_id);assert(r.citation.endsWith('PL_1_300_1088_0033.jpg'));const f=Object.fromEntries(r.fields.map(x=>[x.field_key,x.value_as_written]));assert.equal(f.birth_house_column,'N° 20');assert.equal(f.naming_house_column,'N° 20');assert.equal(f.father_column,'[blank]');assert.equal(f.birth_status,'nieślubne');
 const o=d.observations.filter(x=>x.record_id===b.source_record_id||ev.some(e=>e.id===x.event_id));const child=o.find(x=>x.role==='child');assert(child);for(const [role,id] of Object.entries({'mother':'5888a63e-1632-5e1b-8ea8-4da0fd63503a','mother_religious_spouse_reference':'0fef1ed5-4143-5782-a2f1-420c826083cc','maternal_grandfather_reference':'95f640a8-fdde-59ed-befd-49773759a77d','maternal_grandmother_reference':'45d87100-77ab-5e49-bc8d-3585dbcda990','naming_attendant_reference':'31b1f3c6-bd59-5fd9-86ce-5fb461dabbc5'})){assert.equal(o.find(x=>x.role===role).person_id,id);assert.notEqual(child.person_id,id);}
 assert(!o.some(x=>x.role==='father'));assert(!d.house_observations.some(x=>x.record_id===b.source_record_id));assert(!d.relationships.some(x=>x.record_id===b.source_record_id&&x.predicate==='father_of'&&x.object_person_id===child.person_id));assert(f.maternal_grandparents_context.includes('farmers'));
}
console.log('1883 entry 98: new distinct child, corroborated adult family and attendant, source-only house, no inferred father.');

{
 const ev=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1089 — Sambor Jewish births, 1885'&&e.row_locator==='Consecutive entry 213, Blatt 71');assert.equal(ev.length,2);
 const b=ev.find(e=>e.event_type==='birth'),n=ev.find(e=>e.event_type==='jewish_circumcision');assert(b&&n);assert.deepEqual([b.date_normalized,n.date_normalized],['1885-09-07','1885-09-15']);assert(ev.every(e=>e.locality_normalized==='Voloshcha'&&!e.house_number_original));
 const r=ix.records.get(b.source_record_id);assert(r.citation.endsWith('PL_1_300_1089_0072.jpg'));const f=Object.fromEntries(r.fields.map(x=>[x.field_key,x.value_as_written]));assert.equal(f.birth_house_column,'N° 274');assert.equal(f.circumcision_house_column,'N° 274');assert.equal(f.father_column,'[blank]');assert.equal(f.birth_status,'nieślubne');assert(f.death_annotation.includes('independent original pending'));
 const o=d.observations.filter(x=>x.record_id===b.source_record_id||ev.some(e=>e.id===x.event_id));const child=o.find(x=>x.role==='child');assert(child);for(const [role,id] of Object.entries({'mother':'343362d9-eb97-5e37-b204-59785753bd1d','mother_religious_spouse_reference':'ac856612-a1f6-5d33-8825-96906a44777e','maternal_grandfather_reference':'2f7d4f75-d5ea-5505-8305-fec6fc49f7f4','maternal_grandmother_reference':'11610435-d773-5c6a-9799-c44ea0b7487c','sandek_or_witness':'8d0151d0-a0bb-504e-adb5-5724ecd5d6e5'})){assert.equal(o.find(x=>x.role===role).person_id,id);assert.notEqual(child.person_id,id);}
 assert(!o.some(x=>x.role==='father'));assert(!d.house_observations.some(x=>x.record_id===b.source_record_id));assert(!d.relationships.some(x=>x.record_id===b.source_record_id&&x.predicate==='father_of'&&x.object_person_id===child.person_id));
}
console.log('1885 entry 213: distinct child, corroborated household and witness; no inferred paternity or separate death event.');

{
 const by=n=>d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1089 — Sambor Jewish births, 1885'&&e.row_locator.startsWith(`Consecutive entry ${n},`));
 const a=by(220),b=by(254);assert.equal(a.length,2);assert.equal(b.length,2);const ab=a.find(e=>e.event_type==='birth'),bb=b.find(e=>e.event_type==='birth');assert.equal(ab.date_normalized,'1885-09-20');assert.equal(bb.date_normalized,'1885-11-02');assert.equal(a.find(e=>e.event_type==='jewish_naming').date_normalized,'1885-09-24');assert.equal(b.find(e=>e.event_type==='jewish_circumcision').date_normalized,'1885-11-09');
 const ao=d.observations.filter(x=>x.record_id===ab.source_record_id||a.some(e=>e.id===x.event_id)),bo=d.observations.filter(x=>x.record_id===bb.source_record_id||b.some(e=>e.id===x.event_id));const childA=ao.find(x=>x.role==='child'),childB=bo.find(x=>x.role==='child');assert.notEqual(childA.person_id,childB.person_id);assert.equal(ao.find(x=>x.role==='naming_attendant_reference').person_id,bo.find(x=>x.role==='naming_attendant_reference').person_id);assert.equal(ao.filter(x=>x.role==='sandek_or_witness').length,2);assert.equal(bo.find(x=>x.role==='mother').person_id,'b9b58b6a-b553-57e0-941c-8994bd67b4c2');
 assert.equal(d.relationships.filter(x=>x.record_id===ab.source_record_id&&x.predicate==='father_of'&&x.object_person_id===childA.person_id).length,1);assert.equal(d.relationships.filter(x=>x.record_id===bb.source_record_id&&x.predicate==='father_of'&&x.object_person_id===childB.person_id).length,0);assert(!d.house_observations.some(x=>[ab.source_record_id,bb.source_record_id].includes(x.record_id)));assert(ix.records.get(ab.source_record_id).fields.some(x=>x.field_key==='marriage_annotation'&&x.value_as_written.includes('independent marriage record pending')));
}
console.log('1885 entries220 and254: distinct children, explicit attributed father only for220, two witnesses retained, recognized recurring birth attendant.');

{
 const ev=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1090 — Sambor Jewish births, 1886'&&e.row_locator==='Consecutive entry 30, Blatt 10');assert.equal(ev.length,2);const b=ev.find(e=>e.event_type==='birth'),n=ev.find(e=>e.event_type==='jewish_naming');assert.deepEqual([b.date_normalized,n.date_normalized],['1886-01-27','1886-01-30']);
 const r=ix.records.get(b.source_record_id);assert(r.citation.endsWith('PL_1_300_1090_0010.jpg'));const f=Object.fromEntries(r.fields.map(x=>[x.field_key,x.value_as_written]));assert.equal(f.birth_house_column,'N° 20');assert.equal(f.naming_house_column,'N° 20');assert.equal(f.father_column,'[blank]');
 const o=d.observations.filter(x=>x.record_id===b.source_record_id||ev.some(e=>e.id===x.event_id));const child=o.find(x=>x.role==='child');for(const [role,id] of Object.entries({'mother':'5888a63e-1632-5e1b-8ea8-4da0fd63503a','mother_religious_spouse_reference':'0fef1ed5-4143-5782-a2f1-420c826083cc','maternal_grandfather_reference':'95f640a8-fdde-59ed-befd-49773759a77d','maternal_grandmother_reference':'45d87100-77ab-5e49-bc8d-3585dbcda990','naming_attendant_reference':'31b1f3c6-bd59-5fd9-86ce-5fb461dabbc5'})){assert.equal(o.find(x=>x.role===role).person_id,id);assert.notEqual(child.person_id,id);}
 assert(!o.some(x=>x.role==='father'));assert(!d.house_observations.some(x=>x.record_id===b.source_record_id));assert(!d.relationships.some(x=>x.record_id===b.source_record_id&&x.predicate==='father_of'&&x.object_person_id===child.person_id));
}
console.log('1886 entry30: distinct Liebe, corroborated household, no inferred biological father or physical property.');

{
 const ev=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1090 — Sambor Jewish births, 1886'&&e.row_locator==='Consecutive entry 48, Blatt 16');assert.equal(ev.length,2);const b=ev.find(e=>e.event_type==='birth'),n=ev.find(e=>e.event_type==='jewish_circumcision');assert.deepEqual([b.date_normalized,n.date_normalized],['1886-02-18','1886-02-25']);
 const r=ix.records.get(b.source_record_id);assert(r.citation.endsWith('PL_1_300_1090_0016.jpg'));const f=Object.fromEntries(r.fields.map(x=>[x.field_key,x.value_as_written]));assert.equal(f.birth_house_column,'N° 3');assert.equal(f.circumcision_house_column,'N° 3');assert.equal(f.father_column,'[blank]');assert(f.maternal_grandfather.includes('unresolved'));assert(f.circumciser.includes('surname unresolved'));const o=d.observations.filter(x=>x.record_id===b.source_record_id||ev.some(e=>e.id===x.event_id));const child=o.find(x=>x.role==='child');assert.equal(o.find(x=>x.role==='naming_attendant_reference').person_id,'31b1f3c6-bd59-5fd9-86ce-5fb461dabbc5');assert.equal(new Set(o.map(x=>x.person_id)).size,8);assert(!o.some(x=>x.role==='father'));assert(!d.house_observations.some(x=>x.record_id===b.source_record_id));assert(!d.relationships.some(x=>x.record_id===b.source_record_id&&x.predicate==='father_of'&&x.object_person_id===child.person_id));
}
console.log('1886 entry48: Nachim, qualified uncertain readings, reused birth attendant; no inferred paternity or physical house.');

{
 const ev=d.events.filter(e=>e.archive_ref==='AGAD PL 1/300/1090 — Sambor Jewish births, 1886'&&e.row_locator==='Consecutive entry 160, Blatt 53');assert.equal(ev.length,2);const b=ev.find(e=>e.event_type==='birth'),n=ev.find(e=>e.event_type==='jewish_naming');assert.deepEqual([b.date_normalized,n.date_normalized],['1886-06-23','1886-06-26']);const r=ix.records.get(b.source_record_id);assert(r.citation.endsWith('PL_1_300_1090_0053.jpg'));const f=Object.fromEntries(r.fields.map(x=>[x.field_key,x.value_as_written]));assert.equal(f.birth_house_column,'N° 1');assert.equal(f.naming_house_column,'N° 1');assert.equal(f.father_column,'[blank]');const o=d.observations.filter(x=>x.record_id===b.source_record_id||ev.some(e=>e.id===x.event_id));const child=o.find(x=>x.role==='child');for(const [role,id] of Object.entries({'mother':'4c2177d9-b332-55d4-9d19-3c4f28c00c18','mother_religious_spouse_reference':'52a87475-c97c-59ac-a398-0db7b5d51ad3','maternal_grandfather_reference':'1d7230e8-82b2-5f15-83ff-28429e62668f','maternal_grandmother_reference':'03ee33a1-3ea2-54ce-93c4-5fab2d906e5c'})){assert.equal(o.find(x=>x.role===role).person_id,id);assert.notEqual(child.person_id,id);}assert.notEqual(o.find(x=>x.role==='sandek_or_witness').person_id,o.find(x=>x.role==='maternal_grandfather_reference').person_id);assert(!o.some(x=>x.role==='father'));assert(!d.house_observations.some(x=>x.record_id===b.source_record_id));assert(!d.relationships.some(x=>x.record_id===b.source_record_id&&x.predicate==='father_of'&&x.object_person_id===child.person_id));
}
console.log('1886 entry160: Freide, corroborated maternal family, witness distinct, duplicate photograph excluded.');
