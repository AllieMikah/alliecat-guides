---
title: "Home Assistant Splitting Configuration: Packages & secrets.yaml Guide"
date: "2026-12-18"
lane: "10"
slug: "home-assistant-splitting-configuration-packages-secrets-yaml-guide"
author: "AllieCat Productions"
description: "Split configuration.yaml into focused files with five !include tags, directory includes, homeassistant packages, and secrets.yaml !secret references."
tags: ["home-assistant", "yaml", "configuration", "packages", "secrets", "home-lab"]
draft: false
categories: ["Smart Home Utility"]
review_passes: 3
---

# Home Assistant Splitting Configuration: Packages & secrets.yaml Guide

Your `configuration.yaml` file can grow large over time. Home Assistant lets you split it into smaller, focused files using the `!include` directive, group whole features into packages, and move passwords and API keys into a separate `secrets.yaml`. This guide walks the documented mechanics end to end: the five include tags, indentation rules, multiple top-level keys, directory-level includes, packages with their merge rules, and the `!secret` workflow -- every snippet validated as parseable YAML.

## Quick Copy-Paste Summary

A starting layout that combines everything covered below:

`configuration.yaml`

```yaml
default_config:

# These files store automations, scripts, and scenes created in the UI.
automation: !include automations.yaml
script: !include scripts.yaml
scene: !include scenes.yaml

customize: !include customize.yaml

homeassistant:
  packages: !include_dir_named packages
```

Then create the referenced files:

`customize.yaml`

```yaml
light.living_room:
  friendly_name: "Living Room"
  icon: mdi:ceiling-light

switch.patio:
  friendly_name: "Patio Switch"
```

And a package under `packages/`:

`packages/patio.yaml`

```yaml
patio:
  switch:
    - platform: rest
      name: "Patio switch"
  light:
    - platform: rpi
      pin: 18
```

## How splitting works

The `configuration.yaml` file stays in place when you split it. You move parts of its content into separate files and reference them with the YAML tag `!include`. Use this tag where YAML expects a value, like the value of a key. The most common use for `!include` is as the value for a top-level key such as `script` or `sensor`.

A fresh `configuration.yaml` includes several entries that should not be removed:

```yaml
# Loads a standard set of integrations. Keep this entry.
default_config:

# These files store automations, scripts, and scenes created in the UI.
automation: !include automations.yaml
script: !include scripts.yaml
scene: !include scenes.yaml
```

If you have added customizations or packages, there may also be a `homeassistant:` key. Any `!include` statements under it, such as for `customize:` or `packages:`, should stay nested inside it.

The included file must contain valid YAML for the location where it is included. Do not repeat the parent key inside the included file, and do not indent the entire included file to match the indentation level in `configuration.yaml`.

For example, if `configuration.yaml` contains:

```yaml
customize: !include customize.yaml
```

Then `customize.yaml` contains only the entries that belong under `customize:`:

```yaml
light.living_room:
  friendly_name: "Living Room"
  icon: mdi:ceiling-light

switch.patio:
  friendly_name: "Patio Switch"
```

You can apply the same pattern to any integration:

```yaml
switch: !include switch.yaml
sensor: !include sensor.yaml
```

Give files names that match their purpose, so they are easier to find and maintain. Nesting `!include` statements also works: a file that is itself included can use `!include` to pull in further files.

## Indentation and comments

Home Assistant configuration files use YAML, where indentation is significant. Always use 2 spaces per level:

- Top-level keys (like `homeassistant:`, `mqtt:`, or `sensor:`) are fully left-aligned with no indent.
- Keys nested under a parent are indented 2 spaces.
- List items (`-`) are indented to the correct level, followed by a single space before the value.

```yaml
# Top-level key: no indent
template:
  # List item: 2 spaces
  - sensor:
      # Nested list item: 2 spaces more than its parent key
      - name: "Living room temperature"
        # Keys of a list item line up after the "- "
        state: "{{ states('sensor.living_room_temperature') }}"
```

Incorrect indentation is one of the most common reasons a configuration file fails to load.

A `#` symbol marks a comment. Anything after it on that line is ignored by Home Assistant. Comments are useful for adding context or temporarily disabling a line without deleting it:

```yaml
# Automations for public transport notifications
automation public transport: !include public-transport-automation.yaml
```

## Multiple top-level keys

Some integrations support multiple top-level keys, letting you split their configuration across several files. Each key must have a different label. This applies to IoT domain integrations such as `light`, `switch`, and `sensor`, as well as `automation`, `script`, and `template`. If an integration does not support multiple top-level keys, use packages instead.

Here is an example using `light`. The first key keeps some entries inline, and the other keys use `!include` to pull in separate files:

`configuration.yaml`

```yaml
light:
  - platform: group
    name: "Bedside Lights"
    entities:
      - light.left_bedside_light
      - light.right_bedside_light

# More light groups in a separate file
light groups: !include light-groups.yaml

# Light switch mappings in a different file
light switches: !include light-switches.yaml
```

`light-groups.yaml`

```yaml
- platform: group
  name: "Outside Lights"
  entities:
    - light.porch_lights
    - light.patio_lights
```

The same pattern works for `automation`:

```yaml
# Automations managed in the UI
automation ui: !include automations.yaml

# Automations written by hand
automation manual: !include automations_manual.yaml
```

## Including entire directories

You can also include entire directories at once using four directory-level include options. The directory-level options only scan for files with the `.yaml` extension. Files with the `.yml` extension are ignored. You can still use `!include` to load `.yml` files directly from within your `.yaml` files.

These work recursively -- a directory include pulls in files from subfolders too:

- `!include_dir_list` returns the content of a directory as a list with each file content being an entry in the list. The list entries are ordered based on the alphanumeric ordering of the names of the files.
- `!include_dir_named` returns the content of a directory as a dictionary that maps filenames to file contents.
- `!include_dir_merge_list` returns the content of a directory as a list by merging all files (which should contain a list) into a single list.
- `!include_dir_merge_named` returns the content of a directory as a dictionary by loading each file and merging it into a single dictionary.

### `!include_dir_list`

Each file must contain only one entry when using `!include_dir_list`. Inline automations in `configuration.yaml` can be turned into one file per automation:

`configuration.yaml`

```yaml
automation: !include_dir_list automation/presence/
```

`automation/presence/automation1.yaml`

```yaml
alias: "Automation 1"
triggers:
  - trigger: state
    entity_id: device_tracker.iphone
    to: "home"
actions:
  - action: light.turn_on
    target:
      entity_id: light.entryway
```

`automation/presence/automation2.yaml`

```yaml
alias: "Automation 2"
triggers:
  - trigger: state
    entity_id: device_tracker.iphone
    from: "home"
actions:
  - action: light.turn_off
    target:
      entity_id: light.entryway
```

### `!include_dir_named`

One file per key, with the filename becoming the key:

`configuration.yaml`

```yaml
alexa:
  intents: !include_dir_named alexa/
```

`alexa/LocateIntent.yaml`

```yaml
actions:
  action: notify.pushover
  data:
    message: "Your location has been queried via Alexa."
speech:
  type: plaintext
  text: >
    {%- for state in states.device_tracker -%}
      {%- if state.name.lower() == User.lower() -%}
        {{ state.name }} is at {{ state.state }}
      {%- endif -%}
    {%- else -%}
      I am sorry. Pootie! I do not know where {{User}} is.
    {%- endfor -%}
```

`alexa/WhereAreWeIntent.yaml`

```yaml
speech:
  type: plaintext
  text: >
    {%- if is_state('device_tracker.iphone', 'home') -%}
      iPhone is home.
    {%- else -%}
      iPhone is not home.
    {% endif %}
```

### `!include_dir_merge_list`

When using `!include_dir_merge_list`, you must include a list in each file (each list item is denoted with a hyphen (`-`)). Each file may contain one or more entries:

`configuration.yaml`

```yaml
automation: !include_dir_merge_list automation/
```

`automation/presence.yaml`

```yaml
- alias: "Automation 1"
  triggers:
    - trigger: state
      entity_id: device_tracker.iphone
      to: "home"
  actions:
    - action: light.turn_on
      target:
        entity_id: light.entryway
- alias: "Automation 2"
  triggers:
    - trigger: state
      entity_id: device_tracker.iphone
      from: "home"
  actions:
    - action: light.turn_off
      target:
        entity_id: light.entryway
```

You can combine this with a plain include so UI-created automations stay separate:

```yaml
# My own handmade automations
automation manual: !include_dir_merge_list automations/

# Automations I create in the UI
automation ui: !include automations.yaml
```

### `!include_dir_merge_named`

Each file is a dictionary merged into one dictionary:

`configuration.yaml`

```yaml
group: !include_dir_merge_named group/
```

`group/interior.yaml`

```yaml
bedroom:
  name: "Bedroom"
  entities:
    - light.bedroom_lamp
    - light.bedroom_overhead
hallway:
  name: "Hallway"
  entities:
    - light.hallway
    - thermostat.living_room
```

`group/exterior.yaml`

```yaml
front_yard:
  name: "Front Yard"
  entities:
    - light.front_porch
    - light.security
    - light.pathway
    - sensor.mailbox
    - camera.front_porch
```

If you have many configuration files, Home Assistant provides a CLI that shows how it interprets them. The check commands live in the common tasks for your install type: [Operating System](https://www.home-assistant.io/common-tasks/os/#configuration-check) or [Container](https://www.home-assistant.io/common-tasks/container/#configuration-check).

## Packages

Packages in Home Assistant provide a way to bundle configurations from multiple integrations. You can use packages to include multiple integrations, or parts of integrations, using any of the include directives above.

Packages are configured under the core `homeassistant/packages` in the configuration and take the format of a package name (no spaces, all lowercase) followed by a dictionary with the package configuration. For example, package `pack_1` would be created as:

```yaml
homeassistant:
  packages:
    pack_1:
      switch:
        - platform: rest
          name: "Patio switch"
      light:
        - platform: rpi
          pin: 18
```

The package configuration can include `switch`, `light`, `automation`, `groups`, or most other Home Assistant integrations including hardware platforms. It can be specified inline or in a separate YAML file using `!include`:

```yaml
homeassistant:
  packages:
    pack_1: !include my_package.yaml
```

The file `my_package.yaml` contains the "top-level" configuration:

```yaml
switch:
  - platform: rest
    name: "Patio switch"
light:
  - platform: rpi
    pin: 18
```

There are some rules for packages that will be merged:

1. Platform based integrations (`light`, `switch`, etc) can always be merged.
2. Integrations where entities are identified by a key that will represent the entity_id (`{key: config}`) need to have unique 'keys' between packages and the main configuration file. For example, if you have `input_boolean: my_input:` in the main configuration, you are not allowed to re-use "my_input" again for `input_boolean` in a package.
3. Any integration that is not a platform [rule 1], or dictionaries with Entity ID keys [rule 2], can only be merged if its keys, except those for lists, are solely defined once.

Integrations inside packages can only specify platform entries using configuration style 1, where all the platforms are grouped under the integration name.

### Create a packages folder

One way to organize packages is to create a folder named `packages` in your Home Assistant configuration directory, storing any number of packages in YAML files and subfolders as you see fit. With `!include_dir_named`, the filename is used as the package name. This means that file names must be globally unique, even across subfolders:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

The benefit of this approach is to pull all configurations required to integrate a system into one file, rather than keeping them spread across several files.

You can also use `!include_dir_merge_named` for packages. The two directives differ in how they handle the file contents. With `!include_dir_named`, each file's content is placed directly under the package name (which is the filename), so the content uses the same indentation as it would inside the `packages:` key in `configuration.yaml`. This means you can copy and paste elements from the main config file. With `!include_dir_merge_named`, the package name has to be the top-level key inside the file, so the content needs an additional level of indentation and you cannot directly copy and paste from the configuration file:

```yaml
homeassistant:
  packages: !include_dir_merge_named packages
```

and in `packages/subsystem1/functionality1.yaml`:

```yaml
subsystem1_functionality1:
  input_boolean:
    garage_motion:
      name: Garage motion
  automation:
    - alias: "Garage light"
      trigger:
        - trigger: state
          entity_id: input_boolean.garage_motion
```

### Customizing entities with packages

It is possible to customize entities within packages. Just create your customization entries under:

```yaml
homeassistant:
  customize:
    light.living_room:
      friendly_name: "Living Room"
```

One important placement rule: if you are moving configuration to packages, `auth_providers` must stay within your `configuration.yaml` file. Home Assistant processes the `auth_providers` configuration early during startup, before packages are processed. See the general documentation for [Authentication Providers](https://www.home-assistant.io/docs/authentication/providers/#configuring-auth-providers).

## Secrets with secrets.yaml

The `configuration.yaml` file is a plain-text file, thus it is readable by anyone who has access to the file. By using `!secret` you can remove any private information from your configuration files. This separation also helps you keep easier track of your passwords and API keys, as they are all stored in one place.

The workflow mirrors the splitting pattern: create a `secrets.yaml` file in your Home Assistant configuration directory. Entries that would otherwise carry a password or API key look like this:

```yaml
rest:
  - authentication: basic
    username: "admin"
    password: "YOUR_PASSWORD"
```

Those entries need to be replaced with `!secret` and an identifier:

```yaml
rest:
  - authentication: basic
    username: "admin"
    password: !secret rest_password
```

The `secrets.yaml` file contains the corresponding password assigned to the identifier:

```yaml
rest_password: "YOUR_PASSWORD"
```

### Where secrets resolve from

When you split your configuration into multiple files, secrets will be resolved in this order:

- A `secrets.yaml` in the same folder as the YAML file referencing the secret.
- Next, parent folders will be searched for a `secrets.yaml` file with the secret, stopping at the folder with the main `configuration.yaml`.

To see where secrets are being loaded from, add this to your `secrets.yaml` file:

```yaml
logger: debug
```

This will not print the actual secret's value to the log.

## Secrets in automations and scripts

Using secrets is not supported in the Home Assistant UI YAML editor for automations and scripts. If `!secret` is used in `automations.yaml` or `scripts.yaml`, you will not be able to edit or view any YAML automations or scripts in the UI.

You can split automations or scripts using secrets into a separate YAML file instead. These will be read-only in the frontend, and allow the rest of your automations to still be editable normally:

```yaml
# The main automations editable in the UI
automation ui: !include automations.yaml

# These automations may contain secrets, and will be read-only in the UI
automation secret: !include automations-secret.yaml
```

One caution: secrets used in automations will expose their secret value to administrators when viewed in the UI, such as in the YAML source viewer and the trace viewer.

## Common failure modes

- **Repeating the parent key.** The included file must contain valid YAML for the location where it is included -- do not repeat the parent key inside it.
- **Indentation drift.** Incorrect indentation is one of the most common reasons a configuration file fails to load. Always use 2 spaces per level.
- **`.yml` files silently skipped.** Directory-level includes only scan `.yaml`; `.yml` files are ignored. Use `!include` directly for a `.yml` file.
- **More than one entry per file with `!include_dir_list`.** Each file must contain only one entry.
- **Duplicate entity keys across packages.** Entity-keyed integrations need unique keys between packages and the main configuration file.
- **`auth_providers` moved into a package.** It must stay in `configuration.yaml` because it is processed early during startup.
- **`!secret` inside `automations.yaml` or `scripts.yaml`.** That locks the UI editor for ALL YAML automations and scripts; split them into separate includes instead.

Community example configurations are also worth a look when designing your own layout: there is a [list of example configurations on GitHub](https://github.com/search?q=topic%3Ahome-assistant-config&type=Repositories).

## Sources

- [Splitting the configuration file](https://www.home-assistant.io/docs/configuration/splitting_configuration/) (accessed 2026-12-18)
- [Configuration packages](https://www.home-assistant.io/docs/configuration/packages/) (accessed 2026-12-18)
- [Storing secrets in YAML](https://www.home-assistant.io/docs/configuration/secrets/) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
