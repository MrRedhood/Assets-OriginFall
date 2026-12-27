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
def plan(index, requested=None, climate=None, function=None):
 rng=random.Random(91000+index)
 eligible=[k for k,v in PROFILES.items() if (not climate or v[1]==climate) and (not function or v[0]==function)]
 if requested:
  if requested not in eligible:raise ValueError('Incompatible building request: '+requested)
  kind=requested
 else:
  if not eligible:raise ValueError('No compatible architectural profile')
  kind=eligible[index%len(eligible)]
 purpose,biome,material,roof,w,d,h,rise=PROFILES[kind]
 return dict(archetype=kind,function=purpose,climate=biome,construction=material,roof_type=roof,width=w*rng.uniform(.96,1.04),depth=d*rng.uniform(.96,1.04),height=h,rise=rise,seed=91000+index)
