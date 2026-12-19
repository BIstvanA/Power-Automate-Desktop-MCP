# Phase 05 - Unified conditional parameter collection

Status: baseline documented; conditional state verification pending.

31 batches, 93 unique actions, 123 initially observed controls, 0 verified conditional transitions.

| Batch | Category | Action | Controls |
|---|---|---|---:|
| 001 | Mouse and keyboard | Press/release key (MouseAndKeyboard.PressReleaseKey) | 4 |
| 001 | Text | Create random text (Text.Random) | 4 |
| 001 | Variables | Find or replace in data table (Variables.FindOrReplaceInDataTable) | 4 |
| 002 | Word | Find and replace words in Word document (Word.FindAndReplaceWord) | 4 |
| 002 | Excel | Find and replace cells in Excel worksheet (Excel.FindAndReplace) | 3 |
| 002 | FTP | Synchronize directories (FTP.SynchronizeDirectory) | 3 |
| 003 | Message boxes | Display select file dialog (Display.SelectFileDialog) | 3 |
| 003 | Text | Parse text (Text.ParseText) | 3 |
| 003 | Text | Replace text (Text.Replace) | 3 |
| 004 | Access | Launch Access (Access.LaunchAccess) | 2 |
| 004 | CMD session | Wait for text on CMD session (Cmd.WaitForText) | 2 |
| 004 | Email | Retrieve email messages (Email.RetrieveEmails) | 2 |
| 005 | Exchange Server | Retrieve Exchange email messages (Exchange.RetrieveExchangeMessages) | 2 |
| 005 | Message boxes | Display message (Display.ShowMessageDialog) | 2 |
| 005 | Message boxes | Display select from list dialog (Display.SelectFromListDialog) | 2 |
| 006 | Outlook | Retrieve email messages from Outlook (Outlook.RetrieveEmailMessages) | 2 |
| 006 | Outlook | Send email message through Outlook (Outlook.SendEmailThroughOutlook) | 2 |
| 006 | AWS | Create EC2 session (AWS.CreateEc2Session) | 1 |
| 007 | Access | Run Access macro (Access.RunAccessMacro) | 1 |
| 007 | Access | Run Access query (Access.RunAccessQuery) | 1 |
| 007 | Active Directory | Connect to server (ActiveDirectory.ConnectToServer) | 1 |
| 008 | Azure | Attach disk (Azure.AttachDisk) | 1 |
| 008 | Browser automation | Hover mouse over element on web page (WebAutomation.HoverOverElement) | 1 |
| 008 | Browser automation | If web page contains (If.WebAutomation.IfWebPageContains) | 1 |
| 009 | Browser automation | Wait for web page content (Wait.WebAutomation.WaitForWebPageContent) | 1 |
| 009 | CMD session | Read from CMD session (Cmd.ReadFromCmdSession) | 1 |
| 009 | CMD session | Write to CMD session (Cmd.Write) | 1 |
| 010 | Email | Send email (Email.SendEmail) | 1 |
| 010 | Excel | Append cells in Excel worksheet (Excel.AppendCells) | 1 |
| 010 | Excel | Clear filters in Excel worksheet (Excel.ClearFilterFromExcel) | 1 |
| 011 | Excel | Get table range from Excel worksheet (Excel.GetTableRange) | 1 |
| 011 | Excel | Launch Excel (Excel.LaunchExcel) | 1 |
| 011 | Excel | Lookup range in Excel worksheet (Excel.LookupRange) | 1 |
| 012 | Excel | Sort cells in Excel worksheet (Excel.SortCellsFromExcel) | 1 |
| 012 | Exchange Server | Process Exchange email messages (Exchange.ProcessExchangeMessages) | 1 |
| 012 | Exchange Server | Send Exchange email message (Exchange.SendMessage) | 1 |
| 013 | FTP | Open FTP connection (FTP.OpenConnection) | 1 |
| 013 | File | Rename file(s) (File.RenameFiles) | 1 |
| 013 | File | Write text to file (File.WriteText) | 1 |
| 014 | Folder | Get files in folder (Folder.GetFiles) | 1 |
| 014 | Folder | Get subfolders in folder (Folder.GetSubfolders) | 1 |
| 014 | Message boxes | Display input dialog (Display.InputDialog) | 1 |
| 015 | Message boxes | Display select date dialog (Display.SelectDateDialog) | 1 |
| 015 | Message boxes | Display select folder dialog (Display.SelectFolder) | 1 |
| 015 | Mouse and keyboard | Block Input (MouseAndKeyboard.BlockInput) | 1 |
| 016 | Mouse and keyboard | Move mouse to image (MouseAndKeyboard.MoveMouseToImage) | 1 |
| 016 | Mouse and keyboard | Move mouse to text on screen (OCR) (MouseAndKeyboard.MoveMouseToTextOnScreenWithOCR) | 1 |
| 016 | Mouse and keyboard | Send keys (MouseAndKeyboard.SendKeys) | 1 |
| 017 | Mouse and keyboard | Send mouse click (MouseAndKeyboard.SendMouseClick) | 1 |
| 017 | Mouse and keyboard | Set key state (MouseAndKeyboard.SetKeyState) | 1 |
| 017 | Mouse and keyboard | Wait for shortcut key (MouseAndKeyboard.WaitForShortcutKey) | 1 |
| 018 | OCR | If text on screen (OCR) (If.OCR.IfTextOnScreen) | 1 |
| 018 | OCR | Wait for text on screen (OCR) (Wait.OCR.WaitForTextOnScreen) | 1 |
| 018 | PGP Cryptography | Encrypt file with PGP (PGP.PgpEncryptFile) | 1 |
| 019 | PowerPoint | Write to PowerPoint (PowerPoint.WriteToPowerPoint) | 1 |
| 019 | Scripting | Run DOS command (Scripting.RunDOSCommand) | 1 |
| 019 | Scripting | Run JavaScript (Scripting.RunJavascript) | 1 |
| 020 | Scripting | Run PowerShell script (Scripting.RunPowershellScript) | 1 |
| 020 | Scripting | Run VBScript (Scripting.RunVBScript) | 1 |
| 020 | System | If process (If.System.IfProcess) | 1 |
| 021 | System | Terminate process (System.TerminateProcess) | 1 |
| 021 | System | Wait for process (Wait.System.WaitForProcess) | 1 |
| 021 | Terminal emulation | Open terminal session (TerminalEmulation.OpenTerminalSession) | 1 |
| 022 | Terminal emulation | Search for text on terminal session (TerminalEmulation.FindTextFromTerminalSession) | 1 |
| 022 | Terminal emulation | Wait for text on terminal session (TerminalEmulation.WaitForTextOnTerminalSession) | 1 |
| 022 | Text | Convert number to text (Text.FromNumber) | 1 |
| 023 | Text | Convert text to datetime (Text.ConvertTextToDateTime) | 1 |
| 023 | Text | Crop text (Text.CropText) | 1 |
| 023 | UI automation | Click UI element in window (UIAutomation.Click) | 1 |
| 024 | UI automation | Expand/collapse tree node in window (UIAutomation.ExpandCollapseTreeNode) | 1 |
| 024 | UI automation | Extract data from table (UIAutomation.ExtractDataFromTable) | 1 |
| 024 | UI automation | Extract data from window (UIAutomation.ExtractDataFromWindow) | 1 |
| 025 | UI automation | Get details of the UI element in window (UIAutomation.GetElementDetails) | 1 |
| 025 | UI automation | Get details of window (UIAutomation.GetWindowDetails) | 1 |
| 025 | UI automation | Get selected checkboxes in window (UIAutomation.GetSelectedCheckboxesInWindow) | 1 |
| 026 | UI automation | Get selected radio button in window (UIAutomation.GetSelectedRadiobuttonInWindow) | 1 |
| 026 | UI automation | Get window (UIAutomation.GetWindow) | 1 |
| 026 | UI automation | If image (If.UIAutomation.IfImage) | 1 |
| 027 | UI automation | If window contains (If.UIAutomation.IfWindowContains) | 1 |
| 027 | UI automation | Populate text field in window (UIAutomation.PopulateTextField) | 1 |
| 027 | UI automation | Press button in window (UIAutomation.PressButton) | 1 |
| 028 | UI automation | Wait for image (Wait.UIAutomation.WaitForImage) | 1 |
| 028 | UI automation | Wait for window (Wait.UIAutomation.WaitForWindow) | 1 |
| 028 | UI automation | Wait for window content (Wait.UIAutomation.WaitForWindowContent) | 1 |
| 029 | Variables | Filter data table (Variables.FilterDataTable) | 1 |
| 029 | Variables | Filter list (Variables.FilterList) | 1 |
| 029 | Variables | Generate random number (Variables.GenerateRandomNumber) | 1 |
| 030 | Variables | Remove duplicate items from list (Variables.RemoveDuplicateItemsFromList) | 1 |
| 030 | Variables | Sort list (Variables.SortList) | 1 |
| 030 | Word | Launch Word (Word.LaunchWord) | 1 |
| 031 | Word | Write to Word document (Word.WriteToWord) | 1 |
| 031 | XML | Execute XPath expression (XML.ExecuteXPathQuery) | 1 |
| 031 | XML | Write XML to file (XML.WriteXmlToFile) | 1 |

Full control details and source references are in PAD_PHASE_05_UNIFIED_COLLECTION.json. Original batches retained.
