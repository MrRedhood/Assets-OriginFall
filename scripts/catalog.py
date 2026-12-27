"""Private, read-only source resolution. No network or repository writes."""
import argparse
import csv
import gzip
import hashlib
import json
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

from architecture import PROFILES, plan

# Ordered, specific features before broad building functions.
RULES = [
    ('yard','shipyard|baggage handling station|cargo station'),
    ('barrier','sea wall|breakwater|traffic diversion control|hitching post'),
    ('dock','berth|river lock|repair slip'),
    ('pond','canal basin|river ford'),
    ('shelter','wagon station|mule station|hostel|pavilion|field station|ranger post|monitoring station'),
    ('solar','renewable microgrid station'),
    ('pad','vertiport|launch field'),
    ('portal','airlock'),
    ('hall','coast guard station|collection room|studio|public bathhouse|chamber|bank branch|council'),
    ('tower','lookout|broadcasting station|communication array|warning station'),
    ('garden','seed trial plot|trial field|farm|greenhouse'),
    ('shed','smokehouse|cellar|dyehouse|cold chain'),
    ('modern_apartment','dormitories'),
    ('modern_factory','kiln|brickworks|glassworks|power station|reactor|hydroelectric station'),
    ('market','barter ground'),
    ('campus','libraries|scriptoria|conservatory'),
    ('future_habitat','habitat module|visitor habitat'),
    ('yard','timber yard|stockyard|construction yard|maintenance yard'),
    ('terminal','brt station|metro station|rail platform|coach station|railway station'),
    ('roundabout','roundabout|turning loop'),
    ('shelter','nomadic seasonal residence|survey and siting station|surveillance station|surveillance post|trailhead'),
    ('shed','fire station|ambulance station|fire brigade station|flood rescue station|truck weigh station|caravanserai'),
    ('tower','satellite ground station|radio relay|telecommunications'),
    ('kiosk','locker|ticket machine|assistance desk|emergency phone|feeder|waymarker|signal cabinet'),
    ('tank','gas station|water pump|pumping station|waterworks|compressor|heating station'),
    ('yard','battery swap station|microhub|staging post'),
    ('pond','drainage|wetland|intake|filtration bed'),
    ('courtyard','residence|compound'),
    ('campus','repository|teaching|academy|scriptorium|museum|archive'),
    ('wind','turbine'),
    ('modern_hospital','ward|blood bank'),
    ('modern_factory','generating station|disassembly|gasifier|fabrication|foundry'),
    ('garden','garden|nursery|orchard|plantation'),
    ('arena','stadium|arena|amphitheater'),
    ('stairs','stairway|escalator|stairs'),
    ('barrier','barrier|gantry|checkpoint|fare gate'),
    ('portal','underpass|tunnel portal'),
    ('crossing','crossing|junction|traffic calming'),
    ('pond','pond|retention basin|waterworks|pool|trough'),
    ('tank','digester|fuel reserve|fuel station|fueling station'),
    ('parking','lot|forecourt|car park|apron|layover bay|staging area|plaza|assembly area|turning loop|deicing bay'),
    ('stop','stop|pickup|halt|waiting zone|rest area'),
    ('road','taxiway|towpath|boardwalk|sidewalk|promenade|route|bike lane|greenway|motorway|switchback|ramp'),
    ('dock','landing|ferry slip'),
    ('tower','observatory|watch post'),
    ('shelter','refuge|outpost|restroom|washroom|first aid post|police post|coop|stable|bus wash'),
    ('hall','archive|registry|court|treasury|chamber|courthouse|barracks|magazine|toilet block'),
    ('campus','lab|laboratories|universities'),
    ('terminal','airport|railway station|rail station|bus terminal|terminal|concourse|interchange|boarding platform'),
    ('yard','pen|substation|worksite|training ground'),
    ('shed','warehouse|hangar|garage|depot'),
    ('bridge','bridge|footbridge|overpass|viaduct'),
    ('stop','bus stop|bus shelter|transit stop|shuttle stop|taxi rank|taxi stand|tram stop'),
    ('rail','railway track|rail track|guideway|rail line|tram track'),
    ('road','road|expressway|highway|street|cycleway|path|footpath|track|trail|runway|airstrip|corridor'),
    ('parking','parking|staging lot|stand|charging hub'),
    ('dock','dock|pier|jetty|wharf|quay|harbor|port|marina|seaport|boat ramp'),
    ('pad','helipad|heliport|landing pad|drone port'),
    ('tower','tower|lighthouse|beacon|mast|relay station'),
    ('tank','silo|tank|fuel farm|reservoir|cistern'),
    ('solar','solar|photovoltaic'),
    ('wind','windmill|wind turbine'),
    ('well','well|fountain'),
    ('courtyard','courtyard|adobe|hacienda'),
    ('fort','castle|fort|fortress|citadel|bastion'),
    ('market','market|bazaar|stall|vendor|fairground'),
    ('future_habitat','space habitat|biosphere|dome'),
    ('future_research','space lab|orbital laboratory'),
    ('future_arcology','arcology|megastructure'),
    ('future_transit','maglev|vacuum transit|spaceport|orbital transit'),
    ('alpine_chalet','chalet|alpine home'),
    ('village_inn','inn|tavern|guesthouse'),
    ('stone_farmhouse','farmhouse|farmstead'),
    ('merchant_house','shop|merchant|storefront'),
    ('forest_lodge','lodge|cabin|longhouse'),
    ('coastal_cottage','coastal cottage|beach house'),
    ('timber_cottage','cottage|house|home|dwelling'),
    ('modern_apartment','apartment|housing|tenement|hotel|dormitory'),
    ('modern_hospital','hospital|clinic|infirmary|health center'),
    ('modern_office','office|skyscraper|headquarters|bureau'),
    ('modern_factory','factory|factories|manufacturing|refinery|smelter|industrial|mill|processing|production|plant|fabrication'),
    ('rustic_workshop','workshop|forge|smithy|pottery|craft'),
    ('yard','yard|loading|freight|container|dispatch|cargo|stockpile'),
    ('shed','warehouse|depot|garage|hangar|storage|granary|barn|shed'),
    ('shelter','hut|shelter|camp|tent|kiosk|booth'),
    ('campus','school|academy|college|university|library|museum|institute|laboratory|research'),
    ('hall','facility|center|centre|hall|complex|base|agency|building|household|maintenance|service|administration|exchange|management|hub|works|site|operations|compound'),
]
PATTERNS = [(k,re.compile(r'\b(?:'+p+r')(?:s|es)?\b')) for k,p in RULES]


def family(namespace, name, role):
    def has(pattern):
        return re.search(pattern,(name+' '+role).lower())
    if namespace in ('MIC','VIR'):
        return 'ui'
    if namespace=='DOM':
        return 'link'
    if namespace=='SPC':
        return 'figure'
    if namespace=='FAU':
        if re.search(r'\b(bat|flying fox|penguin|ostrich|kiwi)\b',name.lower()):
            return 'review'
        if has('alligator|salamander|frog|turtle|seal |walrus|sea lion'):
            return 'quadruped'
        if has('insect|beetle|bee |butterfly|moth|ant |spider|dragonfly|damselfly'):
            return 'insect'
        if has('tuna|piranha|grouper|orca|fish|shark|salmon|trout|carp|dolphin|whale|aquatic fauna'):
            return 'fish'
        if has('bird|avian|eagle|hawk|owl|swan|duck|pigeon|falcon'):
            return 'bird'
        if has('snake|python|viper|cobra|serpent'):
            return 'serpent'
        if has('mammal|terrestrial|land /|quadruped'):
            return 'quadruped'
        return 'review'
    if namespace=='CLT':
        if has('loom|machine|spindle|press|bench|workshop|mill'):
            return 'loom'
        if re.search('coat|tunic|shirt|jacket|robe|dress|wrap|cloak|vest|suit|cape|mantle',name.lower()):
            return 'garment'
        return 'review'
    if namespace=='VEH':
        if re.search('military|artillery|armored|battle tank|defensive|fighter|combat|reconnaissance',name.lower()):
            return 'review'
        for key,pattern in [('rotor','rotor|helicopter|drone|vertical.lift'),('rocket','rocket|booster'),
                            ('aircraft','aircraft|airplane|aeroplane|biplane|bush plane|spaceplane|jet |aviation|glider'),
                            ('ship','ship|boat|ferry|tanker|barge|marine|watercraft|canoe|raft'),
                            ('train','rail|train|locomotive|tram'),
                            ('cycle','cycle|scooter|two.wheel'),
                            ('truck','truck|lorry|van |ambulance|bus |tractor|motor car|road motor'),
                            ('cart','cart|wagon|chariot|carriage')]:
            if has(pattern):
                return key
        return 'review'
    if namespace not in ('BLD','MOB','HSP','INF'):
        return 'review'
    title=name.split(' — ')[0].lower().replace('-',' ')
    if namespace=='BLD' and ': ' in title:
        title=title.split(': ',1)[1]
    if re.search('military|artillery|missile|weapon|battle tank',title):
        return 'review'
    if re.search('maglev|vacuum transit|spaceport|orbital transit',title):
        return 'future_transit'
    for key,pattern in PATTERNS:
        if pattern.search(title):
            return key
    return 'review'


def read_table(path):
    with gzip.open(path,'rt',encoding='utf-8-sig') as stream:
        result={}
        for r in csv.DictReader(stream):
            key=r['profile_id']
            if key in result or not re.fullmatch('[A-Z]{3}-[0-9]{6}',key):
                raise ValueError('Duplicate or malformed ID '+key)
            result[key]=r
        return result


def records(root):
    docs=(Path(root)/'docs').resolve()
    states=read_table(docs/'assets/asset_checklist.csv.gz')
    routes=read_table(docs/'production/design_routing_index.csv.gz')
    if not routes or routes.keys()!=states.keys():
        raise ValueError('Catalog/checklist ID mismatch')
    @lru_cache(maxsize=40)
    def source(relative):
        path=(docs.parent/relative).resolve()
        if not path.is_relative_to(docs) or 'quarantine' in str(path).lower():
            raise ValueError('Untrusted source path')
        opener=gzip.open if path.suffix=='.gz' else open
        with opener(path,'rt',encoding='utf-8-sig') as stream:
            return stream.read().splitlines()
    for key,r in routes.items():
        ns,num=key.split('-')
        name=r['source_name']
        status=states[key]['status']
        item=dict(id=key,name=name,status=status,source=r['source_path'])
        try:
            lines=source(r['source_path'])
            start,end=int(r['source_start_line']),int(r['source_end_line'])
            if not 1<=start<=end<=len(lines):
                raise ValueError('bad range')
            block='\n'.join(lines[start-1:end])
            ids=re.findall(r'\b([A-Z]{3})-(\d{1,6})\b',block)
            if not ids or ids[0][0]!=ns or int(ids[0][1])!=int(num):
                raise ValueError('source ID mismatch')
            if states[key]['source_name']!=name or name.casefold() not in block.casefold():
                raise ValueError('source name mismatch')
            item.update(lines=[start,end],digest=hashlib.sha256(block.encode()).hexdigest())
            if status!='PENDING_REVIEW':
                item['action']='preserve'
            else:
                k=family(ns,name,r['role_hint_from_source'])
                item.update(family=k,action={'ui':'ui','link':'link','review':'review'}.get(k,'draft'),
                            role=r['role_hint_from_source'],visual=r['visual_hint_from_source'],
                            environment=r['environment_hint_from_source'])
                item['constraints']=[s[:400] for s in block.splitlines()
                                     if re.search('material|construction|era:|era\\*|technology|visual|dimension',s,re.I)][:5]
        except (ValueError,OSError) as exc:
            item.update(action='blocked',error=str(exc))
        recipe_file=docs.parent/'asset_recipes'/(key+'.json')
        if item['action'] in ('draft','review') and recipe_file.is_file():
            from recipes import apply_recipe
            try:
                item=apply_recipe(item,json.loads(recipe_file.read_text()))
            except (OSError,KeyError,TypeError,ValueError) as exc:
                item.update(action='blocked',error='Invalid recipe: '+str(exc))
        yield item


def design(card,attempt=0):
    seed=int(hashlib.sha256((card['id']+card['digest']).encode()).hexdigest()[:8],16)
    k=card['family']
    text=card['name'].lower()
    large=bool(re.search('high.capacity|regional|expanded|metropolitan|high.throughput|large',text))
    source=' '.join(card.get('constraints',[])).lower()
    material=next((s for s in ('adobe','timber','stone','steel','concrete','bamboo')
                   if s in source),'unspecified')
    shape='wide' if large else 'compact' if 'compact' in text else 'auto'
    if k in PROFILES:
        d=plan(seed,k,shape=shape,attempt=attempt)
    else:
        d=dict(seed=seed+attempt,variant=(seed+attempt)%4,archetype=k,era='catalog',
               roof_type='module',width=8,depth=6,height=4,rise=0,scale=1)
    d.update(material_hint=material,capacity=3 if large else 2 if 'standard' in text else 1,
             setting=next((s for s in ('rural','urban','coastal','mountain','desert','industrial')
                           if s in text),'local'))
    return d


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('root')
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    rows=list(records(args.root))
    with args.output.open('x',encoding='utf8') as stream:
        for row in rows:
            print(json.dumps(row,ensure_ascii=False),file=stream)
    print(len(rows),Counter(r['action'] for r in rows))
    print(Counter(r.get('family') for r in rows))
