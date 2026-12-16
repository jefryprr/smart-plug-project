# EASYEDA REOPEN REPORT

## 1. Test sequence

1. Native project saved in the source folder and closed with
   `session close`.
2. Project folder copied to:
   `unified-system-schematic/02_EASYEDA_NATIVE/PROJECT/SMART_PLUG_UNIFIED_SINGLE_SHEET/`
3. Empty `sch/Schematic1` and `sch/Schematic2` folders were removed from the
   copy. They were empty leftovers and were not referenced by the project index.
4. Copied project opened with:
   `easyeda-pro open --path ... --headless true`.
5. Project info, schematics, pages, components, and netlist were read back.
6. Netlist before and after reopen was compared endpoint-by-endpoint.
7. A property and text editability test was run and reverted.

## 2. Readback

| Item | Source project | Reopened copy |
|---|---|---|
| Project name | SMART-PLUG-UNIFIED-SINGLE-SHEET | SMART-PLUG-UNIFIED-SINGLE-SHEET |
| Project UUID | `47f041a2…be190` | `422801e5…a57a8` |
| Schematic documents | 1 (`UNIFIED`) | 1 (`UNIFIED`) |
| Pages | 1 (`SHEET_1`) | 1 (`SHEET_1`) |
| Schematic UUID | `88e7bb563e903bed` | `88e7bb563e903bed` |
| Page UUID | `f0dba9d7a559bbfd` | `f0dba9d7a559bbfd` |
| Components | 46 | 46 |
| Symbol pins | 225 | 225 |
| Mapped pins | 134 | 134 |
| Nets | 23 | 23 |
| Netlist mismatches | 0 | 0 |

## 3. Netlist comparison

```
pre_reopen  : 225 pins, 134 mapped, 23 nets
post_reopen : 225 pins, 134 mapped, 23 nets
diff_count  : 0
identical   : true
```

The full netlist is stored at:

- `03_CONNECTIVITY_DATA/easyeda_unified_netlist_prereopen.json`
- `03_CONNECTIVITY_DATA/easyeda_unified_netlist_reopened.json`

## 4. Editability test

| Operation | Result |
|---|---|
| Get `TB1` component | PASS |
| Update `Engineering Note` property | PASS |
| Read back new value | PASS — `EDITABILITY TEST 2026-12-06` |
| Revert property | PASS |
| Read back original value | PASS — `KF129 fit/rating unverified.` |
| Add temporary text | PASS |
| Remove temporary text | PASS |
| Overall | **PASS** |

The project is not a locked image or imported graphic. Components, properties,
and text objects can be selected and edited.

## 5. UUID note

Copying a folder project to a new filesystem path causes EasyEDA to assign a
new **project** UUID. The schematic UUID and page UUID are retained. This is
expected and does not change connectivity. The delivered copy is the reopened,
tested copy.

## 6. Conclusion

**Reopen test: PASS.**
The native project opens from the delivered folder, retains one schematic and
one sheet, and preserves the exact 23-net / 134-mapped-pin topology.
