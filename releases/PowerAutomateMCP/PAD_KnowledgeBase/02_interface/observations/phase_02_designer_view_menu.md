# phase_02_designer_view_menu  Observed version: 2.75.152.26342  Historical evidence only. Resolve active window and require unique selector match.  | Automation ID | Role | Ancestors | |---|---|---|
| DesignerMainWindow | ControlType.Window |  |
| TopMenu_View_ShowErrors | ControlType.MenuItem | DesignerMainWindow |
| TopMenu_View_ShowResults | ControlType.MenuItem | DesignerMainWindow |
| TopMenu_View_ShowChatBot | ControlType.MenuItem | DesignerMainWindow |
| AnalysisMenuItem | ControlType.MenuItem | DesignerMainWindow |
| TopMenu_View_ShowVariables | ControlType.MenuItem | DesignerMainWindow |
| TopMenu_View_ShowVersionHistory | ControlType.MenuItem | DesignerMainWindow |
| TopMenu_View_ToggleGraphView | ControlType.MenuItem | DesignerMainWindow |
| TopMenu_View | ControlType.MenuItem | DesignerMainWindow |
| TopMenu_View_ShowErrors | ControlType.MenuItem | DesignerMainWindow > TopMenu_View |
| TopMenu_View_ShowResults | ControlType.MenuItem | DesignerMainWindow > TopMenu_View |
| TopMenu_View_ShowChatBot | ControlType.MenuItem | DesignerMainWindow > TopMenu_View |
| AnalysisMenuItem | ControlType.MenuItem | DesignerMainWindow > TopMenu_View |
| TopMenu_View_ShowVariables | ControlType.MenuItem | DesignerMainWindow > TopMenu_View |
| TopMenu_View_ShowVersionHistory | ControlType.MenuItem | DesignerMainWindow > TopMenu_View |
| TopMenu_View_ToggleGraphView | ControlType.MenuItem | DesignerMainWindow > TopMenu_View |
| FlowTypeChip | ControlType.Text | DesignerMainWindow |
| CoPresenceControl | ControlType.Group | DesignerMainWindow |
| PART_MinButton | ControlType.Button | DesignerMainWindow |
| PART_MaxButton | ControlType.Button | DesignerMainWindow |
| PART_CloseButton | ControlType.Button | DesignerMainWindow |
| SaveDraftFlowButton | ControlType.Custom | DesignerMainWindow |
| Button | ControlType.Button | DesignerMainWindow > SaveDraftFlowButton |
| PublishFlowButton | ControlType.Custom | DesignerMainWindow |
| Button | ControlType.Button | DesignerMainWindow > PublishFlowButton |
| StartFlowButton | ControlType.SplitButton | DesignerMainWindow |
| StopFlowButton | ControlType.Custom | DesignerMainWindow |
| Button | ControlType.Button | DesignerMainWindow > StopFlowButton |
| StepFlowButton | ControlType.Custom | DesignerMainWindow |
| Button | ControlType.Button | DesignerMainWindow > StepFlowButton |
| UIRecorderButton | ControlType.Custom | DesignerMainWindow |
| Button | ControlType.Button | DesignerMainWindow > UIRecorderButton |
| AssetsLibrary | ControlType.Custom | DesignerMainWindow |
| Button | ControlType.Button | DesignerMainWindow > AssetsLibrary |
| SearchToolbarTextBox | ControlType.Edit | DesignerMainWindow |
| ActionsSidePanelItem | ControlType.Group | DesignerMainWindow |
| LeftSidePanelCollapseButton | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem |
| ActionsSidePanelItemTextBlock | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem |
| SearchActionsSearchBox | ControlType.Edit | DesignerMainWindow > ActionsSidePanelItem |
| ActionsPaneTabControl | ControlType.Tab | DesignerMainWindow > ActionsSidePanelItem |
| HomeTab | ControlType.TabItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl |
| AllTabTextBlock | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab |
| ActionsTreeView | ControlType.Tree | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab |
| Variables | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Variables |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Variables |
| LanguageConstructs.Conditionals | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > LanguageConstructs.Conditionals |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > LanguageConstructs.Conditionals |
| LanguageConstructs.Loops | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > LanguageConstructs.Loops |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > LanguageConstructs.Loops |
| FlowControl | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > FlowControl |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > FlowControl |
| LanguageConstructs.RunFlow | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > LanguageConstructs.RunFlow |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > LanguageConstructs.RunFlow |
| System | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > System |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > System |
| Workstation | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Workstation |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Workstation |
| Scripting | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Scripting |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Scripting |
| File | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > File |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > File |
| Folder | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Folder |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Folder |
| Compression | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Compression |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Compression |
| UIAutomation | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > UIAutomation |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > UIAutomation |
| Web | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Web |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Web |
| WebAutomation | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > WebAutomation |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > WebAutomation |
| Triggers | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Triggers |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Triggers |
| WorkQueues | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > WorkQueues |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > WorkQueues |
| PremiumActionGoPremiumDropDownButton | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > WorkQueues |
| Excel | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Excel |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Excel |
| Word | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Word |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Word |
| PowerPoint | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > PowerPoint |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > PowerPoint |
| LanguageConstructs.AIBuilder | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > LanguageConstructs.AIBuilder |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > LanguageConstructs.AIBuilder |
| CloudConnectorGoPremiumDropDownButton | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > LanguageConstructs.AIBuilder |
| Database | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Database |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Database |
| Access | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Access |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Access |
| Email | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Email |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Email |
| Exchange | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Exchange |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Exchange |
| Outlook | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Outlook |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Outlook |
| Display | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Display |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Display |
| MouseAndKeyboard | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > MouseAndKeyboard |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > MouseAndKeyboard |
| Clipboard | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Clipboard |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Clipboard |
| Text | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Text |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Text |
| DateTime | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > DateTime |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > DateTime |
| Pdf | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Pdf |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Pdf |
| Cmd | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Cmd |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Cmd |
| TerminalEmulation | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > TerminalEmulation |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > TerminalEmulation |
| OCR | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > OCR |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > OCR |
| Cryptography | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Cryptography |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Cryptography |
| Services | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Services |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Services |
| XML | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > XML |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > XML |
| FTP | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > FTP |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > FTP |
| CyberArk | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > CyberArk |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > CyberArk |
| ActiveDirectory | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > ActiveDirectory |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > ActiveDirectory |
| AWS | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > AWS |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > AWS |
| Azure | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Azure |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Azure |
| GoogleCognitive | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > GoogleCognitive |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > GoogleCognitive |
| IBMCognitive | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > IBMCognitive |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > IBMCognitive |
| MicrosoftCognitive | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > MicrosoftCognitive |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > MicrosoftCognitive |
| Logging | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Logging |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Logging |
| PremiumActionGoPremiumDropDownButton | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > Logging |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| CloudConnectorGoPremiumDropDownButton | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| LLM | ControlType.TreeItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > LLM |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView > LLM |
| Expander | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| Text | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > HomeTab > ActionsTreeView |
| FavoritesTab | ControlType.TabItem | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl |
| FavoritesTabTextBlock | ControlType.Text | DesignerMainWindow > ActionsSidePanelItem > ActionsPaneTabControl > FavoritesTab |
| SeeMoreActionsTextBlock | ControlType.Button | DesignerMainWindow > ActionsSidePanelItem |
| PART_Thumb | ControlType.Thumb | DesignerMainWindow > ActionsSidePanelItem |
| SubflowTabControl | ControlType.Tab | DesignerMainWindow |
| SubFlowDropDownButton | ControlType.Button | DesignerMainWindow > SubflowTabControl |
| SubFlowsTextBlock | ControlType.Text | DesignerMainWindow > SubflowTabControl > SubFlowDropDownButton |
| ProgramItemsListBoxActions | ControlType.List | DesignerMainWindow > SubflowTabControl |
| EmptyState | ControlType.Image | DesignerMainWindow > SubflowTabControl |
| EmptyFunctionLabel | ControlType.Text | DesignerMainWindow > SubflowTabControl |
| FunctionsAreaViewNewSubFlowButton | ControlType.Button | DesignerMainWindow > SubflowTabControl |
| RightSidePanel | ControlType.Tab | DesignerMainWindow |
| CopilotSidePanelItem | ControlType.Group | DesignerMainWindow > RightSidePanel |
| VariablesSidePanelItem | ControlType.Group | DesignerMainWindow > RightSidePanel |
| SidePanelCollapseButton | ControlType.Button | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem |
| VariablesTitle | ControlType.Text | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem |
| VariablesPanelSearchVariablesSearchBox | ControlType.Edit | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem |
| VariablesPanelFilterButton | ControlType.Button | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem |
| VariablesPanelTabControl | ControlType.Tab | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem |
| GlobalTab | ControlType.TabItem | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem > VariablesPanelTabControl |
| GlobalTabTextBlock | ControlType.Text | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem > VariablesPanelTabControl > GlobalTab |
| LocalTab | ControlType.TabItem | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem > VariablesPanelTabControl |
| LocalTabTextBlock | ControlType.Text | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem > VariablesPanelTabControl > LocalTab |
| VariablesPanelInputOutputVariablesAddArgumentButton | ControlType.Button | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem > VariablesPanelTabControl |
| VariablesContextButton | ControlType.Button | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem > VariablesPanelTabControl |
| PART_Thumb | ControlType.Thumb | DesignerMainWindow > RightSidePanel > VariablesSidePanelItem |
| ControlsRepoSidePanelItem | ControlType.Group | DesignerMainWindow > RightSidePanel |
| ImagesRepoSidePanelItem | ControlType.Group | DesignerMainWindow > RightSidePanel |
| VersionsHistorySidePanelItem | ControlType.Group | DesignerMainWindow > RightSidePanel |
| BottomPanelErrorsTab | ControlType.TabItem | DesignerMainWindow |
| ErrorsListTitle | ControlType.Text | DesignerMainWindow > BottomPanelErrorsTab |
| StatusBar | ControlType.StatusBar | DesignerMainWindow |
| NormalStatusBarItem | ControlType.Text | DesignerMainWindow > StatusBar |
| Flow_status_ready | ControlType.Text | DesignerMainWindow > StatusBar > NormalStatusBarItem |
| ProgramDetailsStatusBarItem | ControlType.Text | DesignerMainWindow > StatusBar |
| ExecutionDelayTextBlock | ControlType.Text | DesignerMainWindow > StatusBar > ProgramDetailsStatusBarItem |
| ExecutionDelayMillisecondsAbbreviation | ControlType.Custom | DesignerMainWindow > StatusBar > ProgramDetailsStatusBarItem |
| ExecutionDelayEditorDelayNumericUpDown | ControlType.Spinner | DesignerMainWindow > StatusBar > ProgramDetailsStatusBarItem > ExecutionDelayMillisecondsAbbreviation |
| PART_TextBox | ControlType.Edit | DesignerMainWindow > StatusBar > ProgramDetailsStatusBarItem > ExecutionDelayMillisecondsAbbreviation > ExecutionDelayEditorDelayNumericUpDown |
| PART_NumericUp | ControlType.Button | DesignerMainWindow > StatusBar > ProgramDetailsStatusBarItem > ExecutionDelayMillisecondsAbbreviation > ExecutionDelayEditorDelayNumericUpDown |
| PART_NumericDown | ControlType.Button | DesignerMainWindow > StatusBar > ProgramDetailsStatusBarItem > ExecutionDelayMillisecondsAbbreviation > ExecutionDelayEditorDelayNumericUpDown |
