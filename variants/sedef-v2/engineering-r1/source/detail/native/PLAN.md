# Static NX assembly

Build a flat, fixed assembly from the named solids in the parametric millimetre master. This is a derived publication. The source journal and master own the feature history. The assembly records a single pose without simulated motion.

1. Compare named solids and visible feature counts with result.json. Require a successful journal and one unique name per body. Never save the source.
2. Export each body separately with UF_PART_export_with_options in remove-parameters mode. Preserve the body location, attributes and exact B-rep. Use nx-journal-core §3 and §5 for the part lifecycle and measured checks.
3. Follow nx-assemblies §2 and §4. Place a named occurrence of each part in the assembly at the global origin in the identity orientation. Use the Entire Part reference set and one solved Fix constraint per occurrence. Keep all files as siblings.
4. Close the assembly and reopen it with full loading. For each occurrence compare its bounds, measured prototype volume, fixed state, degrees of freedom, name, transform and single-body health with the source. Check component count, assembly feature errors, load status and source hash. See nx-assemblies §6. The electronic, structural, thermal and valve module plans govern design features. The multibody STEP review covers interferences.
5. Keep native binaries local. Siemens embeds machine- and operator-specific metadata. Share the script and path-free verification report separately if required.

The generator requires the NX 2206 v2 launcher with NXH_DIR, plus three journal arguments in order. Pass the source .prt, its original NX result.json and a fresh output folder. Use the launcher’s WorkDir for that folder. The output assembly is Sedef-02-static.prt. Open it with its siblings present. The report is native-review.json and the status field is result. An untranslated donor remains absent and is listed explicitly.
