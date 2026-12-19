# Image interpretation limits demonstrated by actual tests

Execution ID: `phone_research_20261108_01`. Date: 2026-11-08.
Input: `ENGINEERING_IMAGE_OBSERVATIONS.json`; model/source identities and qualification
are recorded there and in `VISION_QUALIFICATION.json`.

The installed local model passed the controlled red-rectangle/letter-A smoke.
This verifies image transport and a small recognition example only.

Its actual native ANSYS stress-contour response contains errors: it described the
visible quadrilateral mesh as triangular and misread the exponent/range of the
legend. The original labels show S1, Pa in the title, and extrema `.128E+08` and
`.169E+08`; its response instead described a range up to `1.69E+08` and called the
units/quantity unclear. The raw response is preserved. These image values were
not imported into the material database or used in any calculation.

Engineering numerical extraction is therefore **NOT QUALIFIED / REQUIRES REVIEW**.
Use original solver exports and manually checked graph/table data for numbers.
Image observations are unreviewed proposals and must not trigger material-law
adoption, a rupture claim or simulation work. The graph's initial semantic request
was blocked by the unchanged12 GiB RAM admission guard; that failure is also retained.
The PDF/image storage/decoder acceptance tests are separate from semantic accuracy.
