from geometry import Model
import advanced_architecture
import heritage


def assemble(design, lod):
    model = Model(design,lod)
    builder = heritage if design['era']=='medieval' else advanced_architecture
    builder.build(model)
    return model.finish()
