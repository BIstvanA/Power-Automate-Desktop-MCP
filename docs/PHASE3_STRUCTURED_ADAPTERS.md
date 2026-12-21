# Phase 3 structured native PAD adapters

Phase 3 expands the authoritative registry from 63 to 93 entries. The 30
entries below are catalog identities with typed schemas and shared authoring
dispatch. Native status remains `native_compatibility_pending` until
independently observed in an authorized disposable Windows flow.

| Catalog action | Catalog ID | Native action ID | Offline status |
|---|---|---|---|
| Append line to text | pad.action.fbba7044d5b86cfb9a74 | Text.AppendLine | Schema and mocked binding |
| Create HTML content | pad.action.03ef5ed604f71cc734d8 | Text.CreateHTMLContent | Schema; native HTML input mapping pending |
| Create random text | pad.action.afa19538557218bc2f64 | Text.Random | Schema and mocked binding |
| Crop text | pad.action.e9fead36cd3ae817cbb9 | Text.CropText | Schema and mocked binding |
| Escape text for regular expression | pad.action.6ca08b27b257afb60b7f | Text.EscapeForRegularExpression | Schema and mocked binding |
| Join text | pad.action.f569972c1a6013973433 | Text.JoinText | Schema and mocked binding |
| Pad text | pad.action.db51d362dace6ac08768 | Text.Pad | Schema and mocked binding |
| Recognize entities in text | pad.action.fc7d95455d777bcb56b4 | Text.RecognizeEntitiesInText | Schema and mocked binding |
| Reverse text | pad.action.30610a9597f5861fcda4 | Text.Reverse | Schema and mocked binding |
| Clear data table | pad.action.c07b5b0a8ea81eb5969f | Variables.ClearDataTable | Schema and mocked binding |
| Clear list | pad.action.ed2198b84dd0991f7e74 | Variables.ClearList | Schema and mocked binding |
| Decrease variable | pad.action.f5d5209d766464439aaa | Variables.DecreaseVariable | Schema and mocked binding |
| Filter list | pad.action.839c9961fb69e28b9374 | Variables.FilterList | Schema and mocked binding |
| Merge lists | pad.action.61c7c994c322b786d351 | Variables.MergeLists | Schema and mocked binding |
| Remove item from list | pad.action.671bb0515e985811e218 | Variables.RemoveItemFromList | Schema and mocked binding |
| Reverse list | pad.action.eff2ef782e30daf854b0 | Variables.ReverseList | Schema and mocked binding |
| Shuffle list | pad.action.125b003ece9b53edc090 | Variables.ShuffleList | Schema and mocked binding |
| Sort list | pad.action.0acca1672fd0f771374a | Variables.SortList | Schema and mocked binding |
| Truncate number | pad.action.978312d4038561b20078 | Variables.TruncateNumber | Schema and mocked binding |
| Convert Base64 to file | pad.action.9b613babb8b46cc872dc | File.ConvertFromBase64 | Schema and mocked binding |
| Convert binary data to file | pad.action.b3185bea1826da1d4ac7 | File.ConvertFromBinary | Schema; binary-data and conflict mappings pending |
| Convert file to Base64 | pad.action.5c200b8126aa5e4dbd39 | File.ConvertToBase64 | Schema and mocked binding |
| Convert file to binary data | pad.action.a4dfdbb0676aa05f5b6c | File.ConvertToBinary | Schema and mocked binding |
| Copy folder | pad.action.8e19a12f413a21fc7192 | Folder.Copy | Schema and mocked binding |
| Empty folder | pad.action.9d7f115afb84219e4146 | Folder.Empty | Schema and mocked binding |
| Get special folder | pad.action.dc6d7ed5d773ed042383 | Folder.GetSpecialFolder | Schema; native mapping pending |
| Rename folder | pad.action.64dbd2c379f0afa5e268 | Folder.Rename | Schema and mocked binding |
| Clear clipboard contents | pad.action.3b3841f2111011d7255e | Clipboard.Clear | Schema; no-dialog mapping |
| Get clipboard text | pad.action.22fa28319142de78a6be | Clipboard.GetText | Schema and mocked output binding |
| Set clipboard text | pad.action.a8be12710689b7b00209 | Clipboard.SetText | Schema and mocked binding |

## Coverage counts

| Count | Value |
|---|---:|
| Registered schemas | 93 |
| Phase 1, Phase 2 and Phase 3 structured registry entries | 93 |
| Schema and parameter-validation-tested Phase 3 entries | 30 |
| Native-verified Phase 3 entries | 0 |
| Save/reopen-verified Phase 3 entries | 0 |
| Runtime-verified Phase 3 entries | 0 |

The native mappings marked pending were not represented completely in the
bundled dialog evidence. Unsupported parameters are rejected before native
mutation rather than silently substituted or ignored.
