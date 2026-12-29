import navis, flybrains, numpy as np, pandas as pd
n = navis.read_swc("cb4202.swc", units="1 nanometer", id=720575940621875821)
n.name = "CB4202"
print("nodes", n.n_nodes, "cable um", round(n.cable_length/1000, 1))
print("bbox nm", np.round(n.bbox.T, 0))
j = navis.xform_brain(n, source="FAFB14", target="JRC2018F", verbose=False)
j.name = "CB4202"
navis.write_swc(j, "cb4202_jrc2018f.swc")
print("JRC2018F bbox (um):", np.round(j.bbox.T, 1))
print("soma", j.soma)
