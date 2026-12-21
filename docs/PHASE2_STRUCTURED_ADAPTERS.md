# Phase 2 structured native PAD adapters

Phase 2 expands the authoritative registry from 33 to 63 entries. The 30
Phase 2 entries are schema-registered and use the shared PAD authoring path.
Their native status remains `native_compatibility_pending` unless independently
verified in a disposable Windows PAD flow. No live evidence is fabricated.

| Catalog action | Catalog ID | Native action ID | Offline status | Native status | Missing or unsupported evidence |
|---|---|---|---|---|---|
| Launch Excel | pad.action.66a4a5d01b8500555135 | Excel.LaunchExcel | Schema and mocked binding | Pending | Launch-mode, workbook, read-only and instance control behavior |
| Read from Excel worksheet | pad.action.c5aabc717c99500435dd | Excel.ReadFromExcel | Schema and mocked binding | Pending | Excel instance, end range, retrieval mode and worksheet controls |
| Write to Excel worksheet | pad.action.c13f13abaac3d2bc9afb | Excel.WriteToExcel | Schema and mocked binding | Pending | Instance, worksheet mode and table/value control behavior |
| Save Excel | pad.action.f1d5371c3eef77fe12c7 | Excel.SaveExcel | Schema; native mapping pending | Pending | Save mode, destination, format and instance controls |
| Close Excel | pad.action.64abdb1a5712eaea02c9 | Excel.CloseExcel | Schema; native mapping pending | Pending | Save/discard and instance controls |
| Set active Excel worksheet | pad.action.e8a43110de193f21170f | Excel.SetActiveWorksheet | Schema and mocked binding | Pending | Worksheet name/index conditional control |
| Get first free column/row from Excel worksheet | pad.action.cb6c30c33e834d1b1f07 | Excel.GetFirstFreeColumnRow | Schema; native mapping pending | Pending | Two distinct output controls and Excel instance |
| Get all Excel worksheets | pad.action.f80bf297c92c11574797 | Excel.GetAllWorksheets | Schema; native mapping pending | Pending | Excel instance and output control |
| Add new worksheet | pad.action.4a8371466703f0a9c1df | Excel.AddWorksheet | Schema and mocked binding | Pending | Placement and Excel instance controls |
| Get first free row on column from Excel worksheet | pad.action.b85485c5aa99deaee514 | Excel.GetFirstFreeRowOnColumn | Schema and mocked binding | Pending | Excel instance and output control |
| Read from CSV file | pad.action.382dbb723dbe022f28e0 | File.ReadFromCSVFile | Schema and mocked binding | Pending | Encoding, delimiter, custom separator and header controls |
| Write to CSV file | pad.action.b227e9b31906cb6e615e | File.WriteToCSVFile | Schema and mocked binding | Pending | Encoding, delimiter, header and append/overwrite controls |
| Read text from file | pad.action.cbb315e6b47b17aee433 | File.ReadTextFromFile | Schema and mocked binding | Pending | Encoding and read-mode controls |
| Create new data table | pad.action.eff44186f2d9c187dcbc | Variables.CreateNewDatatable | Schema; native mapping pending | Pending | Column definitions and initial rows native grid editor |
| Insert row into data table | pad.action.cdca65a6df5f7cdd60ab | Variables.AddRowToDataTable | Schema and mocked binding | Pending | Row-position and native table/grid representation |
| Delete row from data table | pad.action.054980f69d5ae4ae5f43 | Variables.DeleteRowFromDataTable | Schema and mocked binding | Pending | Complete native row editor and commit evidence |
| Filter data table | pad.action.61cddee60a2598557514 | Variables.FilterDataTable | Schema and mocked binding | Pending | Operators, operands and native condition editor |
| Sort data table | pad.action.3fafd2a0947558ff6e38 | Variables.SortDataTable | Schema and mocked binding | Pending | Sort-column and direction controls |
| Replace text | pad.action.66c32445638fdea2c4bf | Text.Replace | Schema and mocked binding | Pending | Regular-expression, escape and match-selection controls |
| Trim text | pad.action.9870c3f2dc1e29c5727e | Text.Trim | Schema and mocked binding | Pending | Trim-mode control and live commit evidence |
| Change text case | pad.action.ca6641df9285b99d10be | Text.ChangeCase | Schema and mocked binding | Pending | Case-mode control and live commit evidence |
| Get subtext | pad.action.149b738b8f96220067a1 | Text.GetSubtext | Schema and mocked binding | Pending | Live output binding and commit evidence |
| Parse text | pad.action.55ec3c2c8a367b4d5d6d | Text.ParseText | Schema and mocked binding | Pending | Regular-expression and independent multiple-output controls |
| Convert text to number | pad.action.67b888d3d05059beda68 | Text.ToNumber | Schema and mocked binding | Pending | Live conversion control and commit evidence |
| Convert number to text | pad.action.56c7951a9873cb99143d | Text.FromNumber | Schema and mocked binding | Pending | Thousands and decimal-format controls |
| Add to datetime | pad.action.a486353ccf2b3850df0a | DateTime.Add | Schema and mocked binding | Pending | Time-unit control and live commit evidence |
| Subtract dates | pad.action.5a6fa8997d4930c5140a | DateTime.Subtract | Schema and mocked binding | Pending | Difference-unit control and live commit evidence |
| Convert text to datetime | pad.action.fab76c1d4365702bcfe1 | Text.ConvertTextToDateTime | Schema and mocked binding | Pending | Standard/custom format controls |
| Remove duplicate items from list | pad.action.db156118212ab92c4597 | Variables.RemoveDuplicateItemsFromList | Schema and mocked binding | Pending | Ignore-case control and live commit evidence |
| Get subfolders in folder | pad.action.63dcef5956794a195999 | Folder.GetSubfolders | Schema and mocked binding | Pending | Include-subfolders and access-denied controls |

Implementation location: `pad_mcp/authoring.py`, with shared validation in
`pad_mcp/semantic.py`. Execution dispatch, dry-run preflight, fail-closed
unsupported-option checks and post-insertion inventory verification remain in
`Authoring.add` and the shared batch path.

## Coverage counts

| Count | Value |
|---|---:|
| Registered schemas | 63 |
| Phase 1 and Phase 2 structured registry entries | 63 |
| Offline execution-test covered adapters | 30 Phase 2 entries |
| Native-verified adapters | 5 existing adapters |
| Save/reopen-verified adapters | 5 existing adapters; no Phase 2 claim |
| Runtime-verified adapters | 5 existing adapters; no Phase 2 claim |

Native-verified means an independently observed disposable Windows flow.
Catalog registration and mocked UIA binding do not establish native
compatibility, save/reopen persistence or runtime behavior.
