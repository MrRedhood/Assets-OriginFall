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
def plan(index, requested=None, climate=None, function=None, era=None, *,
         size='standard', shape='auto', scale=1, attempt=0):
    eligible = [k for k, v in PROFILES.items()
                if (not era or era_of(k) == era)
                and (not climate or v[1] == climate)
                and (not function or v[0] == function)]
    if requested:
        if requested not in eligible:
            raise ValueError('Incompatible building request: ' + requested)
        eligible = [requested]
    if not eligible:
        raise ValueError('No compatible architectural profile')
    kind = eligible[index % len(eligible)]
    seed = 91000 + index + attempt * 100003
    rng = random.Random(seed)
    purpose, biome, material, roof, w, d, h, rise = PROFILES[kind]
    sizes = {'small': .75, 'standard': 1., 'large': 1.35, 'monumental': 1.8}
    shapes = {'compact': (.94, .88), 'wide': (1.34, .98),
              'deep': (1., 1.38), 'classic': (1., 1.)}
    if shape == 'auto':
        shape = tuple(shapes)[(index // len(eligible) + attempt + 3) % len(shapes)]
    if size not in sizes or shape not in shapes or not .5 <= float(scale) <= 2.:
        raise ValueError('Invalid size, footprint or scale (expected 0.5 to 2)')
    sx, sy = shapes[shape]
    # Keep module proportions stable. Uniform scaling happens only after assembly.
    w *= sx * rng.uniform(.98, 1.02)
    d *= sy * rng.uniform(.98, 1.02)
    h *= rng.uniform(.98, 1.045)
    rise *= (.75 + .25 * sx) * rng.uniform(.97, 1.05)
    variant = (index // len(eligible) + attempt) % 4
    # Different elevations for a series, even when the footprint is locked.
    if kind in ('modern_office','modern_apartment'):
        h += (0,-3.1,3.1,6.2)[variant]
    elif kind == 'future_arcology':
        h *= (1,.91,1.12,1.21)[variant]
    elif kind in ('future_research','future_habitat','future_transit','modern_factory'):
        rise *= (1,.815,1.14,1.3)[variant]
    elif kind == 'modern_hospital':
        d *= (1,.91,1.11,1.23)[variant]
    factor = sizes[size] * float(scale)
    return dict(era=era_of(kind), archetype=kind, function=purpose, climate=biome,
                construction=material, roof_type=roof, width=w*factor, depth=d*factor,
                height=h*factor, rise=rise*factor, scale=factor, shape=shape, size=size,
                variant=variant, seed=seed)
