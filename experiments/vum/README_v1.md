# V.1 — morphological overlay of CB4202 on JRC2018F

Purpose: check whether the FlyWire candidate TH-VUM (CB4202, root
720575940621875821) sits where Marella et al. 2012 place TH-VUM — unpaired, on
the midline, with broad arbors in the ventral anterior SEZ — so that the
identity claim can be stated or qualified in the preprint.

Pipeline (run in this order, from a scratch directory):

1. `v1_fetch_skeleton.py ROOT_ID OUT.swc [n_jobs]`
   Streams one skeleton out of the Zenodo supplement of Schlegel et al. 2024
   (10.5281/zenodo.10877326, 5.3 GB parquet) without downloading the whole
   file: it reads the footer, finds the row group whose root-id range covers
   ROOT_ID, and writes SWC incrementally.
   Result here: 36,134 nodes.

2. `v1_register_jrc2018f.py`
   navis `xform_brain` FAFB14 -> JRC2018F. The bridging path is
   FAFB14 -> JRCFIB2022M -> BANC -> BANCum -> JRC2018F and ends in an
   ElastixTransform, so `elastix` must be on PATH (apt package `elastix`).
   `flybrains.download_jefferislab_transforms()` provides the registrations;
   `download_jrc_transforms()` is not needed for this path.
   Result here: cable 19,093.8 um; JRC2018F bbox (um)
   x 232.5-400.6, y 147.2-255.1, z 54.6-157.5; no soma in the skeleton.

3. `v1_plot_overlay.py`
   Three panels (frontal, ventral, lateral) of the registered skeleton inside
   the JRC2018F mesh, with the brain midline dashed and a 50 um scale bar.
   Note the y axis is inverted on the frontal and lateral panels: navis plots
   JRC2018F with y increasing dorsally, and without the flip the neuron reads
   as dorsal.

Reading of the result (for the lab notebook): the arbor occupies the ventral
half of the brain (y 147-255 against a template range of 17-268), straddles the
midline at x = 313.5 with roughly symmetric left/right spread, and is dense and
broad. That is qualitatively consistent with the published TH-VUM light
microscopy. It is consistent, not identifying: the overlay is with a template
brain, not with the original LM stacks, and no quantitative shape score is
computed (NBLAST against hemibrain is uninformative here because hemibrain does
not contain the SEZ — see V.2).
