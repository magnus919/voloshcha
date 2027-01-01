from playwright.sync_api import sync_playwright
from pathlib import Path
import json,threading,http.server,functools,os
root=Path(__file__).resolve().parents[1]
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root/'dist')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=os.environ.get('SITE_URL',f'http://127.0.0.1:{server.server_address[1]}')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--enable-features=WebMCP','--enable-blink-features=WebMCP'])
 ctx=b.new_context(locale='pl-PL',viewport={'width':390,'height':844})
 page=ctx.new_page()
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(url);page.locator('#stats .stat').first.wait_for()
 assert page.locator('#results .card').count()==0
 assert page.locator('#source-list .source').count()<=24
 assert page.locator('html').get_attribute('lang')=='pl'
 page.select_option('#language','en'); assert page.locator('h1').inner_text()=='Every name has a story.'
 page.fill('#search','Нечипор');assert page.locator('#results .card, #results .name-group').count()>=4
 page.fill('#search','');page.fill('#filter-house','65');assert page.locator('#results .card, #results .name-group').count()>0
 page.fill('#filter-house','');page.fill('#filter-year','1824');assert page.locator('#results .card, #results .name-group').count()>0
 page.fill('#filter-year','');assert page.locator('#results .card').count()==0
 assert page.locator('#house-search').count()==0
 assert page.locator('#house-results a').count()==0
 assert page.locator('#house-browse').get_attribute('open') is None
 page.locator('#house-browse summary').click()
 house=page.locator('#house-results > [data-house-number="65"]')
 house.wait_for()
 assert house.count()==1
 assert house.locator('summary').inner_text().startswith('House 65 (')
 assert page.locator('#house-results > [data-house-number]').count()==int(page.locator('#house-count').inner_text())
 house.locator('summary').click()
 house.locator('a').first.click();page.locator('#house-profile .profile').wait_for();assert page.locator('#house-profile h2').inner_text()=='House 65';assert page.locator('#house-profile .timeline li').count()>0
 page.locator('#house-profile a[href="/#houses"]').click()
 page.locator('#house-results > [data-house-number="65"]').wait_for()
 assert page.locator('#house-browse').get_attribute('open') is not None
 page.goto(url);page.locator('#stats .stat').first.wait_for()
 page.fill('#search','Andrii Nechypor')
 assert page.locator('#results .name-group:not(.mentioned-group)').count()==1
 assert page.locator('#results .name-group').first.get_attribute('open') is not None
 assert page.locator('#results .unresolved-group').count()==1
 assert page.locator('#results .unresolved-group .card').count()==0
 page.locator('#results .unresolved-group summary').click()
 page.locator('#results .unresolved-group .card').first.wait_for()
 page.fill('#search','Daniel Szakali')
 assert page.locator('#results .name-group:not(.mentioned-group)').count()==1
 assert page.locator('#results .name-group:not(.mentioned-group) .group-cards .card').count()>=1
 assert page.locator('#results .mentioned-group').count()==1
 page.fill('#search','Theodorus Necypor');page.locator('#results .card:visible').first.click()
 page.locator('#person .profile').wait_for();assert page.locator('#person .timeline li').count()>0
 assert page.locator('#person a[target="_blank"]').count()>0
 with page.expect_download():page.locator('#person button').click()
 print('Mobile browser search, language switch, person profile, source link, download passed.')
 api=page.evaluate("({manager:!!window.toolManager,legacy:!!document.modelContext,registered:document.documentElement.dataset.webmcp})")
 print('Native WebMCP capability:',api)
 if api['legacy']:
  try:
   print('Native tools:',page.evaluate("async()=>{const a=document.modelContext;return typeof a.getTools==='function'?(await a.getTools()).map(x=>x.name):[]}") )
   result=page.evaluate('''async()=>{const api=document.modelContext;const tools=await api.getTools();const tool=tools.find(x=>x.name==='search_people');const out=await api.executeTool(tool,{query:'Necypor'});return typeof out==='string'?JSON.parse(out):out}''')
   print('Native WebMCP search result type:',type(result).__name__)
   assert result and len(result.get('people',[]))>=4,result
   person=result['people'][0]['id']
   res=page.evaluate('''async(id)=>{const api=document.modelContext;const tool=(await api.getTools()).find(x=>x.name==='get_person');const out=await api.executeTool(tool,{id});return typeof out==='string'?JSON.parse(out):out}''',person)
   assert res['person']['id']==person and res['person']['timeline']
   net=page.evaluate('''async(id)=>{const api=document.modelContext;const tool=(await api.getTools()).find(x=>x.name==='get_relationships');return await api.executeTool(tool,{id,depth:2})}''',person)
   net=json.loads(net) if isinstance(net,str) else net
   assert net['network']['people']
   rid=res['person']['timeline'][0]['source_record_id']
   citation=page.evaluate('''async(id)=>{const api=document.modelContext;const tool=(await api.getTools()).find(x=>x.name==='get_citation');return await api.executeTool(tool,{id})}''',rid)
   citation=json.loads(citation) if isinstance(citation,str) else citation
   assert citation['record']['citation'].startswith('https://')
   cov=page.evaluate('''async()=>{const api=document.modelContext;const tool=(await api.getTools()).find(x=>x.name==='get_coverage');return await api.executeTool(tool,{})}''')
   cov=json.loads(cov) if isinstance(cov,str) else cov
   assert cov['people']>=26
   h=page.evaluate("async()=>{const api=document.modelContext;const t=(await api.getTools()).find(x=>x.name==='search_house_numbers');return await api.executeTool(t,{query:'65'})}")
   h=json.loads(h) if isinstance(h,str) else h
   assert h['houses']
   timeline=page.evaluate("async(id)=>{const api=document.modelContext;const t=(await api.getTools()).find(x=>x.name==='get_house_timeline');return await api.executeTool(t,{id})}",h['houses'][0]['id'])
   timeline=json.loads(timeline) if isinstance(timeline,str) else timeline
   assert timeline['house']['timeline']
   hist=page.evaluate("async()=>{const api=document.modelContext;const t=(await api.getTools()).find(x=>x.name==='get_village_history');return await api.executeTool(t,{type:'population_census',year_from:1921,year_to:1921})}")
   hist=json.loads(hist) if isinstance(hist,str) else hist
   assert hist['total']==1 and hist['entries'][0]['date_normalized']=='1921-09-30' and not hist['entries'][0]['participants'],hist
   page.goto(url);page.locator('#stats .stat').first.wait_for()
   assert page.locator('#history-browse').get_attribute('open') is None
   page.locator('#history-browse summary').click()
   page.locator('#history-results .source').first.wait_for()
   assert page.locator('#history-results .source').count()>0
   assert page.locator('#history-results a[target=_blank]').count()>0
   print('All eight native WebMCP tools executed successfully.')
  except Exception as e: print('Native execution unavailable:',str(e)[:500]);raise

 page.goto(url.rstrip('/')+'/people/e4a1291d-1af8-5dcd-a13b-2ef3da8a6fdb/')
 page.locator('#person .profile').wait_for()
 copy=page.locator('#person .copy-record').first
 copy.wait_for()
 copy.locator('summary').click()
 assert 'Image 4350' in copy.inner_text()
 assert copy.locator('a[target="_blank"]').get_attribute('href').endswith('#file-1012494')
 print('Certified copy links and exact row citation verified on person profile.')
 page.goto(url.rstrip('/')+'/people/c0879be2-883f-57ce-989d-2652dfebbba9/')
 page.locator('#person .profile').wait_for()
 assert 'Date not recorded' not in page.locator('#person .timeline').inner_text()
 assert '1807-07-11' in page.locator('#person .timeline').inner_text()
 assert '1807-08-10' in page.locator('#person .timeline').inner_text()
 page.goto(url.rstrip('/')+'/people/302193d8-56a2-59f5-bcde-76789bd269af/')
 page.locator('#person .profile').wait_for()
 assert 'Date not recorded' in page.locator('#person .timeline').inner_text()
 page.select_option('#language','uk')
 assert 'Дата не вказана' in page.locator('#person .timeline').inner_text()
 page.select_option('#language','en')
 print('Undated baptism correctly displayed in English/Ukrainian; birth and death dates intact.')
 page.goto(url.rstrip('/')+'/people/1b957f12-2ac0-5f72-ad4d-de6c0ce4abc7/')
 page.locator('#person .profile').wait_for()
 assert '1809-02-26' in page.locator('#person .timeline').inner_text()
 assert page.locator('#person .copy-record').count()>=1
 copy=page.locator('#person .copy-record').first
 copy.locator('summary').click()
 assert 'Image 4372' in copy.inner_text()
 assert copy.locator('a[target="_blank"]').get_attribute('href').endswith('#file-1012485')
 print('Parallel baptism date and exact archival row link verified on person profile.')
 page.goto(url.rstrip('/')+'/houses/a968c168-c039-5200-8d1d-60d31ad1c8b1/')
 page.locator('#house-profile .profile').wait_for()
 claim=page.locator('#house-profile .timeline li').filter(has_text='Probable fire association (inferred)')
 assert claim.count()==1
 assert claim.locator('a[href*="/people/"]').count()==1
 assert claim.locator('a[href*="archium.tsdial.archives.gov.ua"]').count()==5
 assert 'repaired or replaced' in claim.inner_text()
 page.goto(url);page.locator('#stats .stat').first.wait_for()
 page.select_option('#language','en')
 page.locator('#history-browse summary').click()
 story=page.locator('#history-results details.source').filter(has=page.get_by_text('Smallpox in the parish register, 1800–1807',exact=True))
 story.wait_for();story.locator('summary').click()
 assert story.locator(':scope > div.note').count()==46
 assert story.locator(':scope > div.note > a[target="_blank"]').count()==49
 assert '18 smallpox entries in 1800 and 28 in 1806–1807' in story.inner_text()
 assert 'not necessarily distinct individuals' in story.inner_text()
 assert story.locator('a[href*="/people/"]').count()>=46
 page.select_option('#language','uk')
 story=page.locator('#history-results details.source').filter(has=page.get_by_text('Віспа в парафіяльному реєстрі, 1800–1807',exact=True))
 assert story.count()==1
 page.goto(url.rstrip('/')+'/people/949ff27b-59c7-5b4c-a622-47c0e38b188c/')
 page.locator('#person .profile').wait_for()
 page.select_option('#language','en')
 assert 'Smallpox (historical register diagnosis) · Ospa' in page.locator('#person .timeline').inner_text()
 page.select_option('#language','uk')
 assert 'Натуральна віспа (діагноз історичного реєстру) · Ospa' in page.locator('#person .timeline').inner_text()
 page.goto(url.rstrip('/')+'/houses/4f6e9b0d-9344-5a64-99cc-720050d8d841/')
 page.locator('#house-profile .profile').wait_for()
 page.select_option('#language','pl')
 assert 'Ospa prawdziwa (rozpoznanie w dawnym rejestrze) · Ospa' in page.locator('#house-profile .timeline').inner_text()
 print('Original smallpox record citations, historical story and localized person/house death causes verified.')
 page.screenshot(path='/tmp/voloshcha-mobile-pilot.png')
 assert not errors,errors
 b.close()
server.shutdown()
