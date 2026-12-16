# Custom Symbols

**None were created for this revision.**

The native EasyEDA project uses verified system-library symbols. Modules without
a suitable library symbol (PZEM-004T, relay module, CT, Type F plug/socket, PE
stud) are represented by generic connector symbols with pin numbers and net
labels. The static drawings E08/E11/E14 provide the pin names and functions.

## Why

The official EasyEDA Pro 4.1.105 `lib_Symbol.updateDocumentSource` path returned
`false` for a newly created project-library symbol, even for an unmodified
source. Rather than write an unverified custom symbol file and claim it works,
the project uses library symbols with verified pin counts. This is recorded as
a limitation in `09_VALIDATION/VALIDATION_REPORT.md` and `E23`.

## Impact

- Electrical connectivity is correct: 134/134 mapped pins match the canonical
  model.
- Pin names for generic connectors are in the net labels and drawings, not in
  the symbol metadata.
- A future revision should create proper project symbols for U2, K1, P1, X1,
  PE1 and CT1.
