# G01 Mode I MATLAB evidence

MATLAB R2026a Update 5 executed the local MCP call stored in the receipt. The call read the three pinned evidence files, checked the fully recorded V11 saved states and reported the V12 matched-mesh status. V11's 50 nm support separation produced a 36.8782 pm sampled normal opening, an 87.6337 pm Bernstein upper bound and zero reported cohesive damage. The nominal conditional virgin-law onset opening was 100.0919 pm. The 50 nm saved-state bound was therefore 87.55% of the onset opening. The V12 mesh preserves the 794.7638 µm² cohesive footprint, with 881 facets awaiting native solution at the time of the call. [Exact call and MCP response](G01_INITIATION_SCREEN_MATLAB_MCP.json)

The affine estimates at 57.108 and 135.706 nm extrapolate two different opening measures beyond the saved load range. Their scope is a sensitivity calculation on the fixed virgin law. Physical initiation, continuously resolved load history and an expanded test load require separate evidence.

From the SHC-Research root, verify the input hashes and saved-state arithmetic without starting MATLAB.

```powershell
rtk proxy .\.venv\Scripts\python.exe -B .\multiphysics\STAGE7_MODE_I_COMPLETION_v01\matlab\replay_g01_initiation_screen.py
```

Adding `--rerun` executes the exact MATLAB command through the existing local MCP server, subject to the shared nonblocking lock, process and RAM checks. It prints reproduced metrics and leaves the archived receipt intact.
