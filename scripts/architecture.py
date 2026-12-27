"""Deterministic architectural planner: function and climate constrain geometry."""
import random
PROFILES={
 'timber_cottage':('residential','temperate','timber_frame','gable',4.6,5.4,3.25,2.05),
 'stone_farmhouse':('agriculture','temperate','stone','gable',5.8,6.2,3.3,1.8),
 'merchant_house':('commerce','urban','timber_frame','gable',4.6,5.8,4.8,2.1),
 'alpine_chalet':('residential','mountain','heavy_timber','steep_gable',5.4,6.0,3.6,2.8),
 'rustic_workshop':('craft','temperate','timber','gable',5.6,4.8,3.3,1.5),
 'village_inn':('hospitality','urban','timber_frame','gable',6.0,6.4,4.7,2.1),
 'coastal_cottage':('residential','coastal','painted_wood','low_gable',4.8,5.0,3.2,1.5),
 'forest_lodge':('residential','forest','heavy_timber','steep_gable',5.2,5.8,3.5,2.6)}
PROFILES.update({
 'modern_apartment':('residential','urban','concrete_glass','flat',12,10,18,0),
 'modern_hospital':('healthcare','urban','concrete_glass','flat',20,14,10,0),
 'modern_factory':('industry','temperate','steel','sawtooth',24,16,8,2),
 'modern_office':('commerce','urban','steel_glass','flat',12,12,24,0),
 'future_arcology':('residential','urban','composite','terraced',20,20,32,0),
 'future_research':('research','temperate','composite','dome',16,16,5,6),
 'future_habitat':('residential','arid','composite','dome',12,12,3,5),
 'future_transit':('transport','urban','composite','arched',24,12,5,4)})
def era_of(kind):
 return 'future' if kind.startswith('future_') else 'modern' if kind.startswith('modern_') else 'medieval'
def plan(index, requested=None, climate=None, function=None, era=None):
 rng=random.Random(91000+index)
 eligible=[k for k,v in PROFILES.items() if (not era or era_of(k)==era) and (not climate or v[1]==climate) and (not function or v[0]==function)]
 if requested:
  if requested not in eligible:raise ValueError('Incompatible building request: '+requested)
  kind=requested
 else:
  if not eligible:raise ValueError('No compatible architectural profile')
  kind=eligible[index%len(eligible)]
 purpose,biome,material,roof,w,d,h,rise=PROFILES[kind]
 return dict(era=era_of(kind),archetype=kind,function=purpose,climate=biome,construction=material,roof_type=roof,width=w*rng.uniform(.96,1.04),depth=d*rng.uniform(.96,1.04),height=h,rise=rise,seed=91000+index)
