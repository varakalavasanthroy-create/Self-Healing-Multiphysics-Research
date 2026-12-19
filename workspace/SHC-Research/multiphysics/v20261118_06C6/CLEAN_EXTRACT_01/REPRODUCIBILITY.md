# Reproduce Stage 6C6

The bundle includes frozen criteria, source code, native APDL decks, complete solver logs, archived numeric outputs, the verified case registry, plots and all six native plane-strain fracture RST files. The included RST files let the verifier independently extract the strain energy and displacement work without an ANSYS license. Large local Hertz and prism RST and restart files have relative paths, absolute local paths, byte sizes and SHA-256 values in NATIVE_FILE_INDEX.json. They remain in the immutable execution directory.

From the SHC-Research root, verify the full archive, indexed local files and historical sources using the local scientific environment.

    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C6\verify.py --live-root .

From a clean extraction on Windows, use python -B verify.py with compatible Python, NumPy, SciPy and ansys-mapdl-reader. The verifier invokes no solver and uses no network access. It independently checks 12 tests, including a native RST replay of the contact-compatible fracture energy, exact registry identities and the admission gates.

The APDL records preserve the correct executable, working directory, command, resources and hashes for every decision. A full native repeat requires a fresh versioned directory and the licensed ANSYS MAPDL 2026 R1 executable. The guarded solver wrapper will refuse repeat execution in a prior output directory or when the shared process lock is occupied. The revised methodology needs separate scientific approval. Dispatch to Stage 6D or Stage 7 remains disabled.
