# MCP tool reference

[Project guide](README.md) | [Operations](Operations.md) | [Developer guide](Development.md)

Generated from the packaged server registry. All 50 names below belong to power_automate_mcp. Effects describe potential behavior. Check the actual settings, foreground window and confirmation requirements for each request. Expand a schema to see exact bounds, nested models and defaults. Additional runtime checks are documented in the operations guide.

## Designer Change

### pad_add_action

Append one adaptive native action; verify the sequence after saving its dialog.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| action | ActionSpec | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |
| expected_count | integer or null | Default null |

<details>
<summary>Exact input schema</summary>

```json
{
  "$defs": {
    "ActionSpec": {
      "additionalProperties": false,
      "properties": {
        "action": {
          "enum": [
            "Set variable",
            "Wait",
            "Get current date and time",
            "Generate random number",
            "Display message"
          ],
          "title": "Action",
          "type": "string"
        },
        "parameters": {
          "additionalProperties": {
            "type": "string"
          },
          "title": "Parameters",
          "type": "object"
        }
      },
      "required": [
        "action"
      ],
      "title": "ActionSpec",
      "type": "object"
    }
  },
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "action": {
      "$ref": "#/$defs/ActionSpec"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    },
    "expected_count": {
      "anyOf": [
        {
          "type": "integer"
        },
        {
          "type": "null"
        }
      ],
      "default": null,
      "title": "Expected Count"
    }
  },
  "required": [
    "hwnd",
    "action"
  ],
  "title": "pad_add_actionArguments",
  "type": "object"
}
```

</details>

### pad_apply_ui_change

Dry-run or explicitly confirmed supervised UIA edit. Native Edit text uses ValuePattern with password/read-only checks and verified readback; dry runs do not require Knowledge Base selector matching. Actual changes still require documented selector validation and invalidate evidence only immediately before mutation.

| Argument | Type or choices | Presence |
|---|---|---|
| change | UIChange | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "$defs": {
    "ControlRef": {
      "additionalProperties": false,
      "properties": {
        "hwnd": {
          "exclusiveMinimum": 0,
          "title": "Hwnd",
          "type": "integer"
        },
        "pid": {
          "exclusiveMinimum": 0,
          "title": "Pid",
          "type": "integer"
        },
        "process_created": {
          "exclusiveMinimum": 0,
          "title": "Process Created",
          "type": "number"
        },
        "path": {
          "items": {
            "type": "integer"
          },
          "maxItems": 32,
          "title": "Path",
          "type": "array"
        },
        "runtime_id": {
          "items": {
            "type": "integer"
          },
          "maxItems": 64,
          "minItems": 1,
          "title": "Runtime Id",
          "type": "array"
        },
        "name": {
          "maxLength": 1024,
          "title": "Name",
          "type": "string"
        },
        "automation_id": {
          "maxLength": 1024,
          "title": "Automation Id",
          "type": "string"
        },
        "control_type": {
          "maxLength": 128,
          "title": "Control Type",
          "type": "string"
        }
      },
      "required": [
        "hwnd",
        "pid",
        "process_created",
        "path",
        "runtime_id",
        "name",
        "automation_id",
        "control_type"
      ],
      "title": "ControlRef",
      "type": "object"
    },
    "Effect": {
      "additionalProperties": false,
      "properties": {
        "selector": {
          "$ref": "#/$defs/Selector"
        },
        "state": {
          "default": "present",
          "enum": [
            "present",
            "absent"
          ],
          "title": "State",
          "type": "string"
        }
      },
      "required": [
        "selector"
      ],
      "title": "Effect",
      "type": "object"
    },
    "Selector": {
      "additionalProperties": false,
      "properties": {
        "name": {
          "anyOf": [
            {
              "maxLength": 512,
              "minLength": 1,
              "type": "string"
            },
            {
              "type": "null"
            }
          ],
          "default": null,
          "title": "Name"
        },
        "automation_id": {
          "anyOf": [
            {
              "maxLength": 512,
              "minLength": 1,
              "type": "string"
            },
            {
              "type": "null"
            }
          ],
          "default": null,
          "title": "Automation Id"
        },
        "control_type": {
          "anyOf": [
            {
              "maxLength": 512,
              "minLength": 1,
              "type": "string"
            },
            {
              "type": "null"
            }
          ],
          "default": null,
          "title": "Control Type"
        }
      },
      "title": "Selector",
      "type": "object"
    },
    "UIChange": {
      "additionalProperties": false,
      "properties": {
        "target": {
          "$ref": "#/$defs/ControlRef"
        },
        "operation": {
          "enum": [
            "invoke",
            "expand",
            "collapse",
            "select",
            "set_text",
            "double_click",
            "click",
            "right_click"
          ],
          "title": "Operation",
          "type": "string"
        },
        "text": {
          "anyOf": [
            {
              "maxLength": 16384,
              "type": "string"
            },
            {
              "type": "null"
            }
          ],
          "default": null,
          "title": "Text"
        },
        "expected": {
          "anyOf": [
            {
              "$ref": "#/$defs/Effect"
            },
            {
              "type": "null"
            }
          ],
          "default": null
        },
        "dry_run": {
          "default": true,
          "title": "Dry Run",
          "type": "boolean"
        },
        "confirm": {
          "default": false,
          "title": "Confirm",
          "type": "boolean"
        }
      },
      "required": [
        "target",
        "operation"
      ],
      "title": "UIChange",
      "type": "object"
    }
  },
  "properties": {
    "change": {
      "$ref": "#/$defs/UIChange"
    }
  },
  "required": [
    "change"
  ],
  "title": "pad_apply_ui_changeArguments",
  "type": "object"
}
```

</details>

### pad_begin_discovered_action

Resolve an exact KB action ID, PAD automation ID or display name. Cache-miss dry runs return scan_required without PAD interaction; confirmed insertion scans the requested category and verifies a unique matching native leaf. A no-dialog action may insert immediately.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| category_id | string | Required |
| action_id | string | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "category_id": {
      "maxLength": 512,
      "minLength": 1,
      "title": "Category Id",
      "type": "string"
    },
    "action_id": {
      "maxLength": 512,
      "minLength": 1,
      "title": "Action Id",
      "type": "string"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd",
    "category_id",
    "action_id"
  ],
  "title": "pad_begin_discovered_actionArguments",
  "type": "object"
}
```

</details>

### pad_cancel_discovered_action

Cancel the exact pending action dialog and verify the visible sequence is unchanged.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_cancel_discovered_actionArguments",
  "type": "object"
}
```

</details>

### pad_commit_discovered_action

Configure up to 200 documented native draft fields (16,384 Unicode characters each) and save the pending dialog. Supports literal text, choices, toggles and documented output-variable edits; it never grants execution.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| bindings | list of FieldBinding | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "$defs": {
    "FieldBinding": {
      "additionalProperties": false,
      "properties": {
        "automation_id": {
          "maxLength": 512,
          "minLength": 1,
          "title": "Automation Id",
          "type": "string"
        },
        "name": {
          "maxLength": 512,
          "title": "Name",
          "type": "string"
        },
        "operation": {
          "enum": [
            "text",
            "choice",
            "toggle"
          ],
          "title": "Operation",
          "type": "string"
        },
        "value": {
          "maxLength": 16384,
          "title": "Value",
          "type": "string"
        }
      },
      "required": [
        "automation_id",
        "name",
        "operation",
        "value"
      ],
      "title": "FieldBinding",
      "type": "object"
    }
  },
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "bindings": {
      "items": {
        "$ref": "#/$defs/FieldBinding"
      },
      "maxItems": 200,
      "title": "Bindings",
      "type": "array"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd",
    "bindings"
  ],
  "title": "pad_commit_discovered_actionArguments",
  "type": "object"
}
```

</details>

### pad_create_flow

Create a named disposable desktop flow through the native PAD console.

| Argument | Type or choices | Presence |
|---|---|---|
| name | string | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "name": {
      "maxLength": 512,
      "minLength": 1,
      "title": "Name",
      "type": "string"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "name"
  ],
  "title": "pad_create_flowArguments",
  "type": "object"
}
```

</details>

### pad_create_flow_from_spec

Create or resume an exact named structured plan from verified same-session parameter evidence. Dry runs return verified_prefix_count and remaining steps; each prefix is rechecked before append and Save. Never executes the flow.

| Argument | Type or choices | Presence |
|---|---|---|
| spec | FlowSpec | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |
| existing_hwnd | integer or null | Default null |

<details>
<summary>Exact input schema</summary>

```json
{
  "$defs": {
    "ActionSpec": {
      "additionalProperties": false,
      "properties": {
        "action": {
          "enum": [
            "Set variable",
            "Wait",
            "Get current date and time",
            "Generate random number",
            "Display message"
          ],
          "title": "Action",
          "type": "string"
        },
        "parameters": {
          "additionalProperties": {
            "maxLength": 16384,
            "type": "string"
          },
          "title": "Parameters",
          "type": "object"
        }
      },
      "required": [
        "action"
      ],
      "title": "ActionSpec",
      "type": "object"
    },
    "FlowSpec": {
      "additionalProperties": false,
      "properties": {
        "name": {
          "maxLength": 80,
          "minLength": 1,
          "title": "Name",
          "type": "string"
        },
        "actions": {
          "items": {
            "$ref": "#/$defs/ActionSpec"
          },
          "maxItems": 200,
          "minItems": 1,
          "title": "Actions",
          "type": "array"
        },
        "save_draft": {
          "default": true,
          "title": "Save Draft",
          "type": "boolean"
        }
      },
      "required": [
        "name",
        "actions"
      ],
      "title": "FlowSpec",
      "type": "object"
    }
  },
  "properties": {
    "spec": {
      "$ref": "#/$defs/FlowSpec"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    },
    "existing_hwnd": {
      "anyOf": [
        {
          "exclusiveMinimum": 0,
          "type": "integer"
        },
        {
          "type": "null"
        }
      ],
      "default": null,
      "title": "Existing Hwnd"
    }
  },
  "required": [
    "spec"
  ],
  "title": "pad_create_flow_from_specArguments",
  "type": "object"
}
```

</details>

### pad_reopen_flow

Find and open an existing exact flow in the native console; never creates or edits it.

| Argument | Type or choices | Presence |
|---|---|---|
| name | string | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "name": {
      "maxLength": 512,
      "minLength": 1,
      "title": "Name",
      "type": "string"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "name"
  ],
  "title": "pad_reopen_flowArguments",
  "type": "object"
}
```

</details>

### pad_save_flow

Save a verified semantic flow or an unchanged same-session native draft. Native draft saving is draft-only and does not create execution evidence or claim durable persistence.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_save_flowArguments",
  "type": "object"
}
```

</details>

## Execution

### pad_restore_execution_eligibility

Explicitly reauthorize a saved semantic flow after restart, checking DPAPI-protected evidence, exact live UI fingerprint, PAD version and runtime opt-in. Never runs it.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_restore_execution_eligibilityArguments",
  "type": "object"
}
```

</details>

### pad_run_flow

Request native Run for a flow created and authored in this session; local opt-in required.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_run_flowArguments",
  "type": "object"
}
```

</details>

### pad_stop_flow

Request native Stop when an active designer execution is evidenced; local opt-in required.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_stop_flowArguments",
  "type": "object"
}
```

</details>

## Inspection

### pad_check_compatibility

Inspect exact live designer controls without changing focus or flow state.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_check_compatibilityArguments",
  "type": "object"
}
```

</details>

### pad_find_control

Find exact observed UIA name or automation ID; multiple matches are possible.

| Argument | Type or choices | Presence |
|---|---|---|
| selector | Selector | Required |
| hwnd | integer or null | Default null |

<details>
<summary>Exact input schema</summary>

```json
{
  "$defs": {
    "Selector": {
      "additionalProperties": false,
      "properties": {
        "name": {
          "anyOf": [
            {
              "maxLength": 512,
              "minLength": 1,
              "type": "string"
            },
            {
              "type": "null"
            }
          ],
          "default": null,
          "title": "Name"
        },
        "automation_id": {
          "anyOf": [
            {
              "maxLength": 512,
              "minLength": 1,
              "type": "string"
            },
            {
              "type": "null"
            }
          ],
          "default": null,
          "title": "Automation Id"
        },
        "control_type": {
          "anyOf": [
            {
              "maxLength": 512,
              "minLength": 1,
              "type": "string"
            },
            {
              "type": "null"
            }
          ],
          "default": null,
          "title": "Control Type"
        }
      },
      "title": "Selector",
      "type": "object"
    }
  },
  "properties": {
    "selector": {
      "$ref": "#/$defs/Selector"
    },
    "hwnd": {
      "anyOf": [
        {
          "exclusiveMinimum": 0,
          "type": "integer"
        },
        {
          "type": "null"
        }
      ],
      "default": null,
      "title": "Hwnd"
    }
  },
  "required": [
    "selector"
  ],
  "title": "pad_find_controlArguments",
  "type": "object"
}
```

</details>

### pad_get_accessibility_tree

Read bounded live UIA metadata. Hidden controls may not be present.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer or null | Default null |
| depth | integer or null | Default null |
| limit | integer or null | Default null |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "anyOf": [
        {
          "exclusiveMinimum": 0,
          "type": "integer"
        },
        {
          "type": "null"
        }
      ],
      "default": null,
      "title": "Hwnd"
    },
    "depth": {
      "anyOf": [
        {
          "maximum": 30,
          "minimum": 1,
          "type": "integer"
        },
        {
          "type": "null"
        }
      ],
      "default": null,
      "title": "Depth"
    },
    "limit": {
      "anyOf": [
        {
          "maximum": 3000,
          "minimum": 1,
          "type": "integer"
        },
        {
          "type": "null"
        }
      ],
      "default": null,
      "title": "Limit"
    }
  },
  "title": "pad_get_accessibility_treeArguments",
  "type": "object"
}
```

</details>

### pad_get_action_schema

Inspect actual UIA fields and labels of a caller-identified dialog. Does not infer requiredness or defaults.

| Argument | Type or choices | Presence |
|---|---|---|
| dialog | ControlRef | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "$defs": {
    "ControlRef": {
      "additionalProperties": false,
      "properties": {
        "hwnd": {
          "exclusiveMinimum": 0,
          "title": "Hwnd",
          "type": "integer"
        },
        "pid": {
          "exclusiveMinimum": 0,
          "title": "Pid",
          "type": "integer"
        },
        "process_created": {
          "exclusiveMinimum": 0,
          "title": "Process Created",
          "type": "number"
        },
        "path": {
          "items": {
            "type": "integer"
          },
          "maxItems": 32,
          "title": "Path",
          "type": "array"
        },
        "runtime_id": {
          "items": {
            "type": "integer"
          },
          "maxItems": 64,
          "minItems": 1,
          "title": "Runtime Id",
          "type": "array"
        },
        "name": {
          "maxLength": 1024,
          "title": "Name",
          "type": "string"
        },
        "automation_id": {
          "maxLength": 1024,
          "title": "Automation Id",
          "type": "string"
        },
        "control_type": {
          "maxLength": 128,
          "title": "Control Type",
          "type": "string"
        }
      },
      "required": [
        "hwnd",
        "pid",
        "process_created",
        "path",
        "runtime_id",
        "name",
        "automation_id",
        "control_type"
      ],
      "title": "ControlRef",
      "type": "object"
    }
  },
  "properties": {
    "dialog": {
      "$ref": "#/$defs/ControlRef"
    }
  },
  "required": [
    "dialog"
  ],
  "title": "pad_get_action_schemaArguments",
  "type": "object"
}
```

</details>

### pad_get_active_window

Check whether the foreground window belongs to PAD.

Arguments: `{}`

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {},
  "title": "pad_get_active_windowArguments",
  "type": "object"
}
```

</details>

### pad_get_capabilities

Includes knowledge_base status and counts.

Report actual scope and limitations; no placeholder authoring tools.

Arguments: `{}`

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {},
  "title": "pad_get_capabilitiesArguments",
  "type": "object"
}
```

</details>

### pad_get_execution_status

Observe designer status; no durable execution identity or run history.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_get_execution_statusArguments",
  "type": "object"
}
```

</details>

### pad_get_flow_actions

Inspect the visible native action sequence and count; single-subflow only.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_get_flow_actionsArguments",
  "type": "object"
}
```

</details>

### pad_get_flow_metadata

Inspect window-level metadata only; does not determine native flow ID or dirty state.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer or null | Default null |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "anyOf": [
        {
          "exclusiveMinimum": 0,
          "type": "integer"
        },
        {
          "type": "null"
        }
      ],
      "default": null,
      "title": "Hwnd"
    }
  },
  "title": "pad_get_flow_metadataArguments",
  "type": "object"
}
```

</details>

### pad_get_installed_version

Detect installed PAD versions and running candidate processes.

Arguments: `{}`

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {},
  "title": "pad_get_installed_versionArguments",
  "type": "object"
}
```

</details>

### pad_get_recovery_state

Identify PAD console/designers and dialog context after a window or session was lost.

Arguments: `{}`

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {},
  "title": "pad_get_recovery_stateArguments",
  "type": "object"
}
```

</details>

### pad_get_status

Return connection state or timeout quarantine error.

Arguments: `{}`

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {},
  "title": "pad_get_statusArguments",
  "type": "object"
}
```

</details>

### pad_get_version

Return server version.

Arguments: `{}`

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {},
  "title": "pad_get_versionArguments",
  "type": "object"
}
```

</details>

### pad_health_check

Read-only availability and worker state.

Arguments: `{}`

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {},
  "title": "pad_health_checkArguments",
  "type": "object"
}
```

</details>

### pad_inspect_action_dialog

Inspect an action dialog after interrupted authoring, even if the previous pending record was lost.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_inspect_action_dialogArguments",
  "type": "object"
}
```

</details>

### pad_inspect_control

Revalidate and inspect a control reference returned by a live tree.

| Argument | Type or choices | Presence |
|---|---|---|
| ref | ControlRef | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "$defs": {
    "ControlRef": {
      "additionalProperties": false,
      "properties": {
        "hwnd": {
          "exclusiveMinimum": 0,
          "title": "Hwnd",
          "type": "integer"
        },
        "pid": {
          "exclusiveMinimum": 0,
          "title": "Pid",
          "type": "integer"
        },
        "process_created": {
          "exclusiveMinimum": 0,
          "title": "Process Created",
          "type": "number"
        },
        "path": {
          "items": {
            "type": "integer"
          },
          "maxItems": 32,
          "title": "Path",
          "type": "array"
        },
        "runtime_id": {
          "items": {
            "type": "integer"
          },
          "maxItems": 64,
          "minItems": 1,
          "title": "Runtime Id",
          "type": "array"
        },
        "name": {
          "maxLength": 1024,
          "title": "Name",
          "type": "string"
        },
        "automation_id": {
          "maxLength": 1024,
          "title": "Automation Id",
          "type": "string"
        },
        "control_type": {
          "maxLength": 128,
          "title": "Control Type",
          "type": "string"
        }
      },
      "required": [
        "hwnd",
        "pid",
        "process_created",
        "path",
        "runtime_id",
        "name",
        "automation_id",
        "control_type"
      ],
      "title": "ControlRef",
      "type": "object"
    }
  },
  "properties": {
    "ref": {
      "$ref": "#/$defs/ControlRef"
    }
  },
  "required": [
    "ref"
  ],
  "title": "pad_inspect_controlArguments",
  "type": "object"
}
```

</details>

### pad_inspect_flow

Read visible action order with tentative English conditional nesting. No edits.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_inspect_flowArguments",
  "type": "object"
}
```

</details>

### pad_inspect_ui

Inspect a bounded subtree rooted at a freshly observed control.

| Argument | Type or choices | Presence |
|---|---|---|
| ref | ControlRef | Required |
| depth | integer or null | Default null |
| limit | integer or null | Default null |

<details>
<summary>Exact input schema</summary>

```json
{
  "$defs": {
    "ControlRef": {
      "additionalProperties": false,
      "properties": {
        "hwnd": {
          "exclusiveMinimum": 0,
          "title": "Hwnd",
          "type": "integer"
        },
        "pid": {
          "exclusiveMinimum": 0,
          "title": "Pid",
          "type": "integer"
        },
        "process_created": {
          "exclusiveMinimum": 0,
          "title": "Process Created",
          "type": "number"
        },
        "path": {
          "items": {
            "type": "integer"
          },
          "maxItems": 32,
          "title": "Path",
          "type": "array"
        },
        "runtime_id": {
          "items": {
            "type": "integer"
          },
          "maxItems": 64,
          "minItems": 1,
          "title": "Runtime Id",
          "type": "array"
        },
        "name": {
          "maxLength": 1024,
          "title": "Name",
          "type": "string"
        },
        "automation_id": {
          "maxLength": 1024,
          "title": "Automation Id",
          "type": "string"
        },
        "control_type": {
          "maxLength": 128,
          "title": "Control Type",
          "type": "string"
        }
      },
      "required": [
        "hwnd",
        "pid",
        "process_created",
        "path",
        "runtime_id",
        "name",
        "automation_id",
        "control_type"
      ],
      "title": "ControlRef",
      "type": "object"
    }
  },
  "properties": {
    "ref": {
      "$ref": "#/$defs/ControlRef"
    },
    "depth": {
      "anyOf": [
        {
          "maximum": 30,
          "minimum": 1,
          "type": "integer"
        },
        {
          "type": "null"
        }
      ],
      "default": null,
      "title": "Depth"
    },
    "limit": {
      "anyOf": [
        {
          "maximum": 3000,
          "minimum": 1,
          "type": "integer"
        },
        {
          "type": "null"
        }
      ],
      "default": null,
      "title": "Limit"
    }
  },
  "required": [
    "ref"
  ],
  "title": "pad_inspect_uiArguments",
  "type": "object"
}
```

</details>

### pad_list_action_categories

List labels supplied by the caller during observed catalog refreshes.

Arguments: `{}`

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {},
  "title": "pad_list_action_categoriesArguments",
  "type": "object"
}
```

</details>

### pad_list_authoring_actions

List the five adaptive semantic action adapters, not the full PAD library.

Arguments: `{}`

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {},
  "title": "pad_list_authoring_actionsArguments",
  "type": "object"
}
```

</details>

### pad_list_console_flows

List currently visible PAD My flows names without changing the console; incomplete for virtualized grids.

| Argument | Type or choices | Presence |
|---|---|---|
| query | string | Default "" |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "query": {
      "default": "",
      "title": "Query",
      "type": "string"
    }
  },
  "title": "pad_list_console_flowsArguments",
  "type": "object"
}
```

</details>

### pad_list_windows

List visible PAD console and designer top-level windows.

Arguments: `{}`

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {},
  "title": "pad_list_windowsArguments",
  "type": "object"
}
```

</details>

### pad_observe_pane

Read candidate tree/list/data items from a caller-identified pane, not a complete flow inventory.

| Argument | Type or choices | Presence |
|---|---|---|
| ref | ControlRef | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "$defs": {
    "ControlRef": {
      "additionalProperties": false,
      "properties": {
        "hwnd": {
          "exclusiveMinimum": 0,
          "title": "Hwnd",
          "type": "integer"
        },
        "pid": {
          "exclusiveMinimum": 0,
          "title": "Pid",
          "type": "integer"
        },
        "process_created": {
          "exclusiveMinimum": 0,
          "title": "Process Created",
          "type": "number"
        },
        "path": {
          "items": {
            "type": "integer"
          },
          "maxItems": 32,
          "title": "Path",
          "type": "array"
        },
        "runtime_id": {
          "items": {
            "type": "integer"
          },
          "maxItems": 64,
          "minItems": 1,
          "title": "Runtime Id",
          "type": "array"
        },
        "name": {
          "maxLength": 1024,
          "title": "Name",
          "type": "string"
        },
        "automation_id": {
          "maxLength": 1024,
          "title": "Automation Id",
          "type": "string"
        },
        "control_type": {
          "maxLength": 128,
          "title": "Control Type",
          "type": "string"
        }
      },
      "required": [
        "hwnd",
        "pid",
        "process_created",
        "path",
        "runtime_id",
        "name",
        "automation_id",
        "control_type"
      ],
      "title": "ControlRef",
      "type": "object"
    }
  },
  "properties": {
    "ref": {
      "$ref": "#/$defs/ControlRef"
    }
  },
  "required": [
    "ref"
  ],
  "title": "pad_observe_paneArguments",
  "type": "object"
}
```

</details>

### pad_read_test_outputs

Observe only the four known test variable previews in the native Variables pane.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_read_test_outputsArguments",
  "type": "object"
}
```

</details>

### pad_search_actions

Search previously observed candidates; not a complete PAD library.

| Argument | Type or choices | Presence |
|---|---|---|
| query | string | Default "" |
| version | string or null | Default null |
| limit | integer | Default 100 |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "query": {
      "default": "",
      "maxLength": 512,
      "title": "Query",
      "type": "string"
    },
    "version": {
      "anyOf": [
        {
          "maxLength": 512,
          "minLength": 1,
          "type": "string"
        },
        {
          "type": "null"
        }
      ],
      "default": null,
      "title": "Version"
    },
    "limit": {
      "default": 100,
      "maximum": 500,
      "minimum": 1,
      "title": "Limit",
      "type": "integer"
    }
  },
  "title": "pad_search_actionsArguments",
  "type": "object"
}
```

</details>

### pad_search_native_actions

Search and paginate the session's observed native action inventory, not inferred semantic schemas.

| Argument | Type or choices | Presence |
|---|---|---|
| query | string | Default "" |
| offset | integer | Default 0 |
| limit | integer | Default 100 |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "query": {
      "default": "",
      "title": "Query",
      "type": "string"
    },
    "offset": {
      "default": 0,
      "title": "Offset",
      "type": "integer"
    },
    "limit": {
      "default": 100,
      "title": "Limit",
      "type": "integer"
    }
  },
  "title": "pad_search_native_actionsArguments",
  "type": "object"
}
```

</details>

### pad_tool_inventory

List registered tools, potential effects, settings and optional input schemas.

| Argument | Type or choices | Presence |
|---|---|---|
| include_schemas | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "include_schemas": {
      "default": false,
      "title": "Include Schemas",
      "type": "boolean"
    }
  },
  "title": "pad_tool_inventoryArguments",
  "type": "object"
}
```

</details>

### pad_validate_flow

Check PAD's visible Errors list and single-subflow inventory, plus separate `passes_semantic_checks` and `native_draft_save_available` fields. Neither is runtime validation.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_validate_flowArguments",
  "type": "object"
}
```

</details>

## Local State

### pad_connect

Connect to a specific PAD window without taking focus.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_connectArguments",
  "type": "object"
}
```

</details>

### pad_disconnect

Clear the connected window reference.

Arguments: `{}`

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {},
  "title": "pad_disconnectArguments",
  "type": "object"
}
```

</details>

### pad_recover_action_dialog

Reattach to one exactly named action dialog; never restores automatic execution eligibility.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| expected_title | string | Required |
| dry_run | boolean | Default true |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "expected_title": {
      "maxLength": 512,
      "minLength": 1,
      "title": "Expected Title",
      "type": "string"
    },
    "dry_run": {
      "default": true,
      "title": "Dry Run",
      "type": "boolean"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd",
    "expected_title"
  ],
  "title": "pad_recover_action_dialogArguments",
  "type": "object"
}
```

</details>

### pad_refresh_action_catalog

Observe candidates from the selected installed designer pane. Category is supplied by caller.

| Argument | Type or choices | Presence |
|---|---|---|
| pane | ControlRef | Required |
| category | string | Required |

<details>
<summary>Exact input schema</summary>

```json
{
  "$defs": {
    "ControlRef": {
      "additionalProperties": false,
      "properties": {
        "hwnd": {
          "exclusiveMinimum": 0,
          "title": "Hwnd",
          "type": "integer"
        },
        "pid": {
          "exclusiveMinimum": 0,
          "title": "Pid",
          "type": "integer"
        },
        "process_created": {
          "exclusiveMinimum": 0,
          "title": "Process Created",
          "type": "number"
        },
        "path": {
          "items": {
            "type": "integer"
          },
          "maxItems": 32,
          "title": "Path",
          "type": "array"
        },
        "runtime_id": {
          "items": {
            "type": "integer"
          },
          "maxItems": 64,
          "minItems": 1,
          "title": "Runtime Id",
          "type": "array"
        },
        "name": {
          "maxLength": 1024,
          "title": "Name",
          "type": "string"
        },
        "automation_id": {
          "maxLength": 1024,
          "title": "Automation Id",
          "type": "string"
        },
        "control_type": {
          "maxLength": 128,
          "title": "Control Type",
          "type": "string"
        }
      },
      "required": [
        "hwnd",
        "pid",
        "process_created",
        "path",
        "runtime_id",
        "name",
        "automation_id",
        "control_type"
      ],
      "title": "ControlRef",
      "type": "object"
    }
  },
  "properties": {
    "pane": {
      "$ref": "#/$defs/ControlRef"
    },
    "category": {
      "maxLength": 512,
      "minLength": 1,
      "title": "Category",
      "type": "string"
    }
  },
  "required": [
    "pane",
    "category"
  ],
  "title": "pad_refresh_action_catalogArguments",
  "type": "object"
}
```

</details>

## Screenshot

### pad_get_screen

Capture a foreground PAD window image only when locally enabled; may show sensitive content.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer or null | Default null |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "anyOf": [
        {
          "exclusiveMinimum": 0,
          "type": "integer"
        },
        {
          "type": "null"
        }
      ],
      "default": null,
      "title": "Hwnd"
    }
  },
  "title": "pad_get_screenArguments",
  "type": "object"
}
```

</details>

## Ui Navigation

### pad_list_native_categories

Passively list rendered categories without focus/search changes; confirm=true permits library-only focus and search navigation even when flow editing is disabled.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd"
  ],
  "title": "pad_list_native_categoriesArguments",
  "type": "object"
}
```

</details>

### pad_scan_action_library

With explicit confirmation, expand one observed native category and nested groups and collect exact action leaf IDs. Does not require flow-write authorization or insert actions.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| category_id | string | Required |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "category_id": {
      "maxLength": 512,
      "minLength": 1,
      "title": "Category Id",
      "type": "string"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd",
    "category_id"
  ],
  "title": "pad_scan_action_libraryArguments",
  "type": "object"
}
```

</details>

### pad_scan_native_action_batch

Scan 1-5 distinct observed native categories; use pad_search_native_actions to page the session cache.

| Argument | Type or choices | Presence |
|---|---|---|
| hwnd | integer | Required |
| category_ids | list of string | Required |
| confirm | boolean | Default false |

<details>
<summary>Exact input schema</summary>

```json
{
  "properties": {
    "hwnd": {
      "exclusiveMinimum": 0,
      "title": "Hwnd",
      "type": "integer"
    },
    "category_ids": {
      "items": {
        "maxLength": 512,
        "minLength": 1,
        "type": "string"
      },
      "title": "Category Ids",
      "type": "array"
    },
    "confirm": {
      "default": false,
      "title": "Confirm",
      "type": "boolean"
    }
  },
  "required": [
    "hwnd",
    "category_ids"
  ],
  "title": "pad_scan_native_action_batchArguments",
  "type": "object"
}
```

</details>


## Offline inspection

### pad_kb_search

Search the bundled action index with a required query of 1 to 256 characters. Set kind to actions, selectors or syntax. The optional limit defaults to 8 and accepts 1 to 20. Results include the total match count, action IDs and index verification status.

### pad_kb_get_action

Pass an exact action_id from the search results (1 to 160 characters). The record includes observed fields, output variables, limitations and the action inspection status. The index and detailed record describe separate verification stages. Neither tool interacts with PAD.


## PAD Intelligence progressive authoring

`pad_intelligence_plan` discovers catalogue actions and returns an editable multi-step plan where a recognized recipe applies. The builder's per-step strategy resolver is exposed in the planning response (strategy, exact action identity, warnings, preserved parameters and missing information).

For `discovered_native` steps, reuse the existing tools in order: `pad_begin_discovered_action(hwnd, category_id, action_id)`, inspect returned fields or call `pad_inspect_action_dialog(hwnd)`, then `pad_commit_discovered_action(hwnd, bindings)`. Bindings must match supported Knowledge Base observations and the live dialog. Do not invent requiredness/defaults. An action inserted/saved through this workflow is draft-only. `pad_save_flow` remains the native draft save route; it does not grant execution eligibility. The legacy `pad_intelligence_author_flow` remains for fully configured semantic-adapter-only plans.


## PAD Intelligence tools and readiness

- pad_intelligence_plan is read-only. It accepts natural language and optional typed RequestedOperation entries. It returns per-operation discovery, graph validation, authoring strategies, readiness, skill invocation lifecycle and unresolved work.
- pad_intelligence_skills reports manifests and registered runtime handlers.
- A planning response with readiness plan_incomplete or ready_for_inspection is not an authoring or execution approval.
- pad_intelligence_author_flow remains for fully configured semantic-only plans. It rejects mixed/structural/incomplete plans instead of flattening dependencies or dropping unsupported semantics.
- Discovered native authoring remains the explicit begin -> inspect -> bind -> commit flow. The native PAD worker, binding checks, confirmation and draft-save policy remain authoritative.


### pad_intelligence_plan

Read-only planning tool. Arguments: request (1-512 characters), optional flow_name and pad_version, execution_requested (planning intent only), up to 200 typed RequestedOperation entries, optional caller context, and candidate_limit (1-50). Each operation can carry a stable operation_id, action_semantics, inputs, expected_outputs, dependencies, constraints, conditions, risk_class, required_capabilities and unresolved_information. Returns the plan, readiness, validation report, authoring strategies and skill lifecycle. It does not write to PAD.

### pad_intelligence_skills

Read-only skill registry inspection. Reports packaged manifests, dependency validation, instruction availability and whether the corresponding runtime handler is registered. Handler registration is not PAD execution authority.
