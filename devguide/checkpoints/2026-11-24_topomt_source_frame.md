# Retain the verified source frame through TopoMT box use — 2026-11-24

The TopoMT #73 archive supplies the original H5MSM and saved provider bundle.
The bundle contains the submitted PDB and original result records. The
supplied artifact set contains no prepared PDBQT for the exact case with its
preparation and writer correspondence. The final positive prepared-payload
check for this case remains open under [BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43).
[Provider disposition](https://git.uibcdf.org/MolI/topomt/src/commit/04e71ad0a09f8352d8d3b2e051146a2481477a82/devguide/archive/bindingmt_saved_pocketeer_receiving.md)

## Source-frame witness at actual use

BindingMT `af8958a` verified the original source when capturing the box.
After placement, changing a detector-input atom outside the 84 fixed members
left the existing member-position check satisfied. The actual public problem
constructor and backend-box export both admitted that changed source.

The source-bound TopoMT placement now emits `site_domain_application` 0.2.
It records the positional SHA-256 of the original selected frame in full
source atom order, using the same canonical nanometer coordinates as the
member witness. These witnesses use MolSysMT's native `Structures.get_coordinates`
to avoid a round trip through the session's display standard. Actual problem
construction and backend export check the frame digest again. Final
staged-payload admission uses the same actual-input check.
The witness covers positions on the selected frame. Owner recovery, atom
correspondence and consistent chemistry retain their separate authority.

The earlier TopoMT-derived 0.1 box remains readable as history. Its live
use needs a recapture through `to_search_domain` with the original bundle.
Independent native member and declared geometry applications continue under
their respective admitted contracts.
[Native application contract](../binding_site_application.md)

## Verification

At `af8958a26708a445fa843c1dde27eaaf561e4981`, both new mutation regression
cases failed because no error was raised. After the correction, the complete
selection `tests/test_site_topomt.py tests/test_site_application.py
tests/test_site_footprint.py` passed **261 checks under each of nm/ps and
pm/fs**, using `pytest --receptor=llm`. It covers both newly guarded public
boundaries, older record reading and recapture, and the existing prepared
writer and containment tests on their separate software controls. Each run
retained two previously observed Pint/NumPy shape deprecation warnings.

The first full-frame implementation passed both independent policies and
refused an unchanged source in a cross-policy replay. `msm.get` had
standardized the coordinates before the hash converted them back to nm.
The native reader correction keeps exact digests stable in both policy
directions. An independent export of `af8958a` produced a genuine 0.1 box
that the current reader accepted as history and refused for live use until
recapture. That run also verified a recaptured nm/ps box under pm/fs.

The final tests used `MolI_dev@3.14`, TopoMT `04e71ad`, MolSysMT `be9aadc06`
and PyUnitWizard `4b68ca4e`. The adapter archive and native extension match
the [preceding source receipt](2026-11-24_topomt_site_application.md#verification).
The changed application source SHA-256 was
`622c1f39fc12ac6e8bc0e579f50367d2b44f5a33a23648226f2486ce1768f367`.
The supplemental test file SHA-256 was
`aefcbc65e85d9126cf4afeae34f40a97611b3b645cb9c36d07a48e53a46abd6d`.
The serial cells used one logical CPU and one worker, peaked below 357 MiB
sampled owned RSS, and monitored a 13 GiB available-memory stop threshold.
Raw attempts and source receipts are under
`.molsyssuite/site-topomt-source-frame-20261124/`.

The next prepared-payload receiving step needs actual normalized and prepared
input identities, direct retained-member correspondence and the exact owner
writer bytes for the admitted source frame. Its positive stage then verifies
contained positions using those actual inputs. Installed, hosted and broader
consumer qualification retain their own evidence.
