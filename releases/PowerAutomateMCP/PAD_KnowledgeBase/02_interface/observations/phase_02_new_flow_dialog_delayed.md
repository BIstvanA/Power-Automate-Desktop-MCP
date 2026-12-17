# phase_02_new_flow_dialog_delayed  Observed version: 2.75.152.26342  Historical evidence only. Resolve active window and require unique selector match.  | Automation ID | Role | Ancestors | |---|---|---|
| ConsoleMainWindow | ControlType.Window |  |
| DialogWindow | ControlType.Window | ConsoleMainWindow |
| DialogTitleHeading | ControlType.Text | ConsoleMainWindow > DialogWindow |
| PART_CloseButton | ControlType.Button | ConsoleMainWindow > DialogWindow |
| FlowNameLabel | ControlType.Text | ConsoleMainWindow > DialogWindow |
| NewFlowNameTextBox | ControlType.Edit | ConsoleMainWindow > DialogWindow |
| DesignerModeFlowDesignerCard | ControlType.CheckBox | ConsoleMainWindow > DialogWindow |
| FlowDesignerDescriptionText | ControlType.Text | ConsoleMainWindow > DialogWindow > DesignerModeFlowDesignerCard |
| DesignerModeFlowchartDesignerCard | ControlType.CheckBox | ConsoleMainWindow > DialogWindow |
| FlowchartDesignerDescriptionText | ControlType.Text | ConsoleMainWindow > DialogWindow > DesignerModeFlowchartDesignerCard |
| PowerFxEnabledToggleButton | ControlType.Button | ConsoleMainWindow > DialogWindow |
| PART_DraggingThumb | ControlType.Thumb | ConsoleMainWindow > DialogWindow > PowerFxEnabledToggleButton |
| PowerFxEnabledInfoButton | ControlType.Button | ConsoleMainWindow > DialogWindow |
| OKNewFlowButton | ControlType.Button | ConsoleMainWindow > DialogWindow |
| CancelNewFlowButton | ControlType.Button | ConsoleMainWindow > DialogWindow |
| AccountInfoButton | ControlType.Button | ConsoleMainWindow |
| ButtonText | ControlType.Text | ConsoleMainWindow > AccountInfoButton |
| PART_MinButton | ControlType.Button | ConsoleMainWindow |
| PART_MaxButton | ControlType.Button | ConsoleMainWindow |
| PART_CloseButton | ControlType.Button | ConsoleMainWindow |
| CreateNewDropDownButton | ControlType.Button | ConsoleMainWindow |
| RefreshFlowsButton | ControlType.Button | ConsoleMainWindow |
| GoPremiumProcessesToolBarButton | ControlType.Button | ConsoleMainWindow |
| TextBox | ControlType.Text | ConsoleMainWindow > GoPremiumProcessesToolBarButton |
| EnvironmentsButton | ControlType.Button | ConsoleMainWindow |
| EnvironmentText | ControlType.Text | ConsoleMainWindow > EnvironmentsButton |
| ActiveEnvironmentText | ControlType.Text | ConsoleMainWindow > EnvironmentsButton |
| SettingsToggleButton | ControlType.Button | ConsoleMainWindow |
| SettingsButton | ControlType.Text | ConsoleMainWindow > SettingsToggleButton |
| HelpButton | ControlType.Button | ConsoleMainWindow |
| CopilotToggleButton | ControlType.Button | ConsoleMainWindow |
| ProcessesTabControl | ControlType.Tab | ConsoleMainWindow |
| HomeTab | ControlType.TabItem | ConsoleMainWindow > ProcessesTabControl |
| FlowsTab | ControlType.TabItem | ConsoleMainWindow > ProcessesTabControl |
| TemplatesTab | ControlType.TabItem | ConsoleMainWindow > ProcessesTabControl |
| TestsTab | ControlType.TabItem | ConsoleMainWindow > ProcessesTabControl |
| ExamplesFlowsTab | ControlType.TabItem | ConsoleMainWindow > ProcessesTabControl |
| FlowsView | ControlType.Custom | ConsoleMainWindow |
| FlowsTitleTextBlock | ControlType.Text | ConsoleMainWindow > FlowsView |
| ProcessesTabControl | ControlType.Tab | ConsoleMainWindow > FlowsView |
| MyFlowsTab | ControlType.TabItem | ConsoleMainWindow > FlowsView > ProcessesTabControl |
| MyFlowsListGrid | ControlType.DataGrid | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsTab |
| PART_ColumnHeadersPresenter | ControlType.Header | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsTab > MyFlowsListGrid |
| ToggleSelectionForAllItemsButton | ControlType.HeaderItem | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsTab > MyFlowsListGrid > PART_ColumnHeadersPresenter |
| ToggleSelectionForAllItemsCheckbox | ControlType.CheckBox | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsTab > MyFlowsListGrid > PART_ColumnHeadersPresenter > ToggleSelectionForAllItemsButton |
| PART_RightHeaderGripper | ControlType.Thumb | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsTab > MyFlowsListGrid > PART_ColumnHeadersPresenter |
| PART_LeftHeaderGripper | ControlType.Thumb | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsTab > MyFlowsListGrid > PART_ColumnHeadersPresenter |
| PART_RightHeaderGripper | ControlType.Thumb | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsTab > MyFlowsListGrid > PART_ColumnHeadersPresenter |
| PART_LeftHeaderGripper | ControlType.Thumb | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsTab > MyFlowsListGrid > PART_ColumnHeadersPresenter |
| PART_RightHeaderGripper | ControlType.Thumb | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsTab > MyFlowsListGrid > PART_ColumnHeadersPresenter |
| PART_LeftHeaderGripper | ControlType.Thumb | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsTab > MyFlowsListGrid > PART_ColumnHeadersPresenter |
| PART_RightHeaderGripper | ControlType.Thumb | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsTab > MyFlowsListGrid > PART_ColumnHeadersPresenter |
| SharedFlowsTab | ControlType.TabItem | ConsoleMainWindow > FlowsView > ProcessesTabControl |
| MyFlowsExpandCollapseFiltersSectionButton | ControlType.Button | ConsoleMainWindow > FlowsView > ProcessesTabControl |
| ClearMyFlowsFiltersText | ControlType.Text | ConsoleMainWindow > FlowsView > ProcessesTabControl > MyFlowsExpandCollapseFiltersSectionButton |
| SearchFlowTextField | ControlType.Edit | ConsoleMainWindow > FlowsView > ProcessesTabControl |
