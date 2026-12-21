# Phase 4 structured native PAD adapters

Phase 4 expands the authoritative registry from 93 to 123 entries. The 30
Phase 4 identities are joined against the complete 619-record catalog and the
bundled unified evidence records. Native compatibility remains pending until
an independently authorized Windows dialog and commit verification supplies
the missing controls and postconditions.

| Catalog action | Catalog ID | Native action ID | Offline status |
|---|---|---|---|
| Update data table item | pad.action.14e58d05cb3cf32b25ea | Variables.ModifyDataTableItem | Schema and mocked binding |
| Delete duplicate rows from data table | pad.action.c941cb4a17fd2c63bec1 | Variables.DeleteDuplicateRowsFromDataTable | Schema and mocked binding |
| Delete empty rows from data table | pad.action.94bc15fcfcdd22149dc9 | Variables.DeleteEmptyRowsFromDataTable | Schema and mocked binding |
| Delete column from data table | pad.action.25ba34c1660f19540a5b | Variables.DeleteColumnFromDataTable | Schema and mocked binding |
| Retrieve data table column into list | pad.action.dd80691e6e1018e0ce17 | Variables.RetrieveDataTableColumnIntoList | Schema and mocked binding |
| Find common list items | pad.action.aadd3b985a668a4de651 | Variables.FindCommonListItems | Schema and mocked binding |
| Subtract lists | pad.action.686e502c647389f1ff68 | Variables.SubtractLists | Schema and mocked binding |
| Convert JSON to custom object | pad.action.debe166fec739f2711d7 | Variables.ConvertJsonToCustomObject | Schema and mocked binding |
| Convert data table to text | pad.action.3757972eb9e3a3fe1a61 | Variables.ConvertDataTableToCSV | Schema and mocked binding |
| Read from CSV text variable | pad.action.9ef75ab77b063a727623 | Variables.GenerateDataTableFromCSV | Schema and mocked binding |
| Insert column into data table | pad.action.534d2f10058b4b5b6ddc | Variables.AddColumnToDataTable | Schema and mocked binding |
| Merge data tables | pad.action.a7e9a0f1d31f874dc2d7 | Variables.MergeDataTables | Schema only; merge/conflict mapping blocked |
| Convert custom object to JSON | pad.action.adbb9419592b6f978cde | Variables.ConvertCustomObjectToJson | Schema only; input control missing |
| Find or replace in data table | pad.action.2230dec849945a109ce7 | Variables.FindOrReplaceInDataTable | Schema and observed toggles; replacement input pending |
| Join data tables | pad.action.922be209fe2f36e2907f | Variables.JoinDataTable | Schema only; join criteria blocked |
| Get temporary file | pad.action.59b844b3cd18f33666ba | File.GetTempPath | Schema and mocked output binding |
| Move folder | pad.action.9e7ec7a022d3e6290d76 | Folder.Move | Schema and mocked binding |
| Wait for file | pad.action.2a274cd2b6e72f648434 | Wait.File.WaitForFile | Schema only; wait/conflict controls blocked |
| Zip files | pad.action.9f4f15ef33fa9531f688 | Compression.ZipFiles | Schema and observed fields; password blocked |
| Unzip files | pad.action.2bedca9351a5d813f205 | Compression.UnzipFiles | Schema and observed fields; password blocked |
| Hash text | pad.action.6b88f2ca804db334cc94 | Cryptography.HashText | Schema only; algorithm/encoding mapping blocked |
| Hash from file | pad.action.6067e337ee1f41b654f4 | Cryptography.HashFromFile | Schema only; algorithm/encoding mapping blocked |
| Extract text from PDF | pad.action.7b4c3f3095dac735aa7b | Pdf.ExtractTextFromPDF | Schema and mocked binding |
| Extract PDF file pages to new PDF file | pad.action.ad0b68d61c1c8f0f787e | Pdf.ExtractPages | Schema and mocked binding |
| Merge PDF files | pad.action.cbd40466dee0b01c2045 | Pdf.MergeFiles | Schema and mocked binding |
| Extract images from PDF | pad.action.98c1cefc68cb21064bd6 | Pdf.ExtractImagesFromPDF | Schema and mocked binding |
| Extract tables from PDF | pad.action.8b4f11420a35fc676bfa | Pdf.ExtractTablesFromPDF | Schema and mocked binding |
| Read XML from file | pad.action.3672676a8e4ef8739a51 | XML.ReadFromFile | Schema and mocked binding |
| Execute XPath expression | pad.action.c1c1e060ee8c0f1a5bd9 | XML.ExecuteXPathQuery | Schema and mocked toggle |
| Write XML to file | pad.action.867d8d14a3b5ab4d6c91 | XML.WriteXmlToFile | Schema only; XML document input blocked |

## Phase 4 counts

| Count | Value |
|---|---:|
| Registered schemas | 123 |
| Phase 1 through Phase 4 structured registry entries | 123 |
| Schema and parameter-validation-tested Phase 4 entries | 30 |
| Structured execution mappings with observed fields | 24 |
| Blocked by missing mapping evidence | 6 |
| Native-verified Phase 4 entries | 0 |
| Save/reopen-verified Phase 4 entries | 0 |
| Runtime-verified Phase 4 entries | 0 |

The 24 structured mappings are not native verification claims. Unsupported
parameters, unobserved selectors, passwords, protected PDFs, join/merge
criteria and hash selectors fail before mutation.
