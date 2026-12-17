# phase_02_shared_flows_tab  Observed version: 2.75.152.26342  Historical evidence only. Resolve active window and require unique selector match.  | Automation ID | Role | Ancestors | |---|---|---|
| ConsoleMainWindow | ControlType.Window |  |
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
| SharedFlowsTab | ControlType.TabItem | ConsoleMainWindow > FlowsView > ProcessesTabControl |
| GoPremiumListView | ControlType.Custom | ConsoleMainWindow > FlowsView > ProcessesTabControl > SharedFlowsTab |
| GoPremiumImage | ControlType.Image | ConsoleMainWindow > FlowsView > ProcessesTabControl > SharedFlowsTab > GoPremiumListView |
| SharedFlowsPremiumFeatureLabel | ControlType.Text | ConsoleMainWindow > FlowsView > ProcessesTabControl > SharedFlowsTab > GoPremiumListView |
| DescriptionText | ControlType.Text | ConsoleMainWindow > FlowsView > ProcessesTabControl > SharedFlowsTab > GoPremiumListView |
| FlowsListGoPremiumButton | ControlType.Button | ConsoleMainWindow > FlowsView > ProcessesTabControl > SharedFlowsTab > GoPremiumListView |
| SharedFlowsExpandCollapseFiltersSectionButton | ControlType.Button | ConsoleMainWindow > FlowsView > ProcessesTabControl |
| ClearSharedFlowsFiltersText | ControlType.Text | ConsoleMainWindow > FlowsView > ProcessesTabControl > SharedFlowsExpandCollapseFiltersSectionButton |
| SearchFlowTextField | ControlType.Edit | ConsoleMainWindow > FlowsView > ProcessesTabControl |
