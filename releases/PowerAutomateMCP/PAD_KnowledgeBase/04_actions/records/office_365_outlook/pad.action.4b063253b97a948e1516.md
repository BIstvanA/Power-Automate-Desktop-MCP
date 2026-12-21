# Get emails (V3)

Automation ID: `/providers/Microsoft.PowerApps/apis/shared_office365_GetEmailsV3`

Category: Office 365 Outlook

Verification status: `catalog_documented_configuration_uninspected`

Catalog description: This operation gets emails from a folder via graph apis. Please note that filtering related to these fields: To, Cc, To Or Cc, From, Importance, Fetch Only With Attachments, Subject Filter, is performed using first 250 items in a given mail folder. To avoid that limitation you can use 'Search Query' field.

## Limitations

Cloud connector configuration/sign-in inspection deferred; user requested safe completion and prior connection dialogs were not safely cancellable.

Configuration fields, defaults, types and execution behavior have **not** been verified. No flow execution occurred.

Evidence: `03_actions/ACTION_CATALOG.json`; `04_actions/archive/batch_evidence/REMAINING_114_CATALOG_COMPLETION.json`.
