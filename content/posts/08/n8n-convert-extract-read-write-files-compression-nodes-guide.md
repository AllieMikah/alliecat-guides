---
title: "n8n Convert to File, Extract from File, Read/Write Files & Compression Nodes Guide"
date: "2026-12-18"
lane: "08"
slug: "n8n-convert-extract-read-write-files-compression-nodes-guide"
author: "AllieCat Productions"
description: "n8n file utility nodes guide: Convert to File operations, Extract from File, disk read/write with glob patterns, and Compression zip/gzip formats."
tags: ["n8n", "convert-to-file", "extract-from-file", "read-write-files", "compression", "workflow-automation"]
draft: false
categories: ["Workflow Automation"]
review_passes: 3
---

# n8n Convert to File, Extract from File, Read/Write Files & Compression Nodes Guide

Four core nodes move data between JSON and real files in n8n workflows: **Convert to File** turns input data into binary output, **Extract from File** pulls structured data back out of a file, **Read/Write Files from Disk** touches the machine n8n runs on, and **Compression** packs and unpacks archives. This guide walks through each node exactly as the official n8n documentation describes it, including every operation, parameter, and option the docs list. Everything here is doc-grounded from the official n8n documentation as of 2026-12-18; nothing in this post is runtime-tested.

## Convert to File: input data out as a file

"Use the Convert to File node to take input data and output it as a file. This converts the input JSON data into a binary format." The node exposes ten operations:

- **Convert to CSV**
- **Convert to HTML**
- **Convert to ICS**
- **Convert to JSON**
- **Convert to ODS**
- **Convert to RTF**
- **Convert to Text File**
- **Convert to XLS**
- **Convert to XLSX**
- **Move Base64 String to File**

"Node parameters and options depend on the operation you select."

### CSV, HTML, RTF, XLS, XLSX, and ODS

Most spreadsheet and document operations share the same core parameter: **Put Output File in Field** -- "Enter the name of the field in the output data to contain the file." Their options differ slightly:

- **CSV, HTML, RTF**: a **File Name** option, plus **Header Row** -- "If the first row of the file contains header names, turn on the **Header Row** option."
- **XLS**: **File Name**, **Header Row**, and **Sheet Name** -- "Enter the Sheet Name to create in the spreadsheet."
- **XLSX**: the same three, plus **Compression** -- "Choose whether to compress and reduce the file's output size."
- **ODS**: the same set as XLSX (**File Name**, **Compression**, **Header Row**, **Sheet Name**).

### ICS calendar events

The ICS operation takes **Event Title**, **Start**, and **End** ("If unset, the node uses the start date"), plus **All Day** ("All-day events ignore the time"). Options flesh the event out: **Attendees** (each with **Name**, **Email**, and **RSVP** -- whether the attendee must confirm), **Busy Status** (**Busy** or **Tentative**, for Microsoft applications like Outlook), **Calendar Name**, **Description**, **Geolocation** (Latitude and Longitude), **Location**, **Recurrence Rule** (an RRULE string), **Organizer** (Name and Email), **Sequence** (the revision number when sending an update for an event with the same UID), **Status** (**Confirmed**, **Cancelled**, or **Tentative**), **UID** ("The node automatically generates a UID if you don't enter one"), **URL**, and **Use Workflow Timezone** -- "Whether to use UTC time zone (turned off) or the workflow's timezone (turned on)."

### JSON output modes

Convert to JSON asks you to "Choose the best output **Mode**": **All Items to One File** ("Send all input items to a single file") or **Each Item to Separate File** ("Create a file for every input item"). Options: **File Name**, **Format** ("Choose whether to format the JSON for easier reading"), and **Encoding** -- "The default is **utf8**."

### Text and Base64 inputs

Convert to Text File takes a **Text Input Field** "that contains a string to convert to a file. Use dot-notation for deep fields, for example `level1.level2.currentKey`." Options: **File Name** and **Encoding** (default **utf8**). Move Base64 String to File takes a **Base64 Input Field** with the same dot-notation support, plus **File Name** and **MIME Type** options.

## Extract from File: data back out of a file

The mirror-image node works in the opposite direction: "The Extract From File node extracts data from a binary format file and converts it to JSON, which can then be easily manipulated by the rest of your workflow." Its operations:

- **Extract From CSV**: "The 'Comma Separated Values' file type is commonly used for tabulated data."
- **Extract From HTML**: extract fields from standard web page HTML format files
- **Extract From JSON**: extract JSON data from a binary file
- **Extract From ICS**: extract fields from iCalendar format files
- **Extract From ODS**: extract fields from ODS spreadsheet files
- **Extract From PDF**: extract fields from Portable Document Format files
- **Extract From RTF**: extract fields from Rich Text Format files
- **Extract From Text File**: extract fields from a standard text file format
- **Extract From XLS**: "a Microsoft Excel file (older format)"
- **Extract From XLSX**: extract fields from a Microsoft Excel file
- **Move File to Base64 String**: "Converts binary data to a text-friendly base64 format."

Two parameters control the flow. **Input Binary Field**: "Enter the name of the field from the node input data that contains the binary file. The default is 'data'." **Destination Output Field** names the output field holding the extracted data, and it is "only available for these operations: Extract From JSON, Extract From ICS, Extract From Text File, Move File to Base64 String."

A worked example in the docs receives a CSV through a Webhook node. The tip: "Select the Webhook Node's **Add Options** button and select **Raw body**, then enable that setting to get the node to output the binary file that the subsequent node is expecting." In CSV mode the node outputs rows as JSON objects keyed by column index:

Conceptual shape (not pasteable workflow-export JSON -- this is just the row structure the docs show):

```json
{
  "row": {
    "0": "apple",
    "1": "1",
    "2": "2",
    "3": "3"
  }
}
```

The docs also warn that "The CSV parser is strict. It reads the first row to learn how many columns the file has, then requires every following row to have exactly that many fields. Two of the most common failures are silent, so check the output rather than the workflow status." The troubleshooting section covers errors like "Invalid Record Length: expect 7, got 8 on line 12", rows collapsing into a single column with no error, and rows merging or data stopping partway through.

## Read/Write Files from Disk: the machine n8n runs on

"Use the Read/Write Files from Disk node to read and write files from/to the machine where n8n is running." Two operations: **Read File(s) From Disk** ("retrieve one or more files from the computer that runs n8n") and **Write File to Disk** ("create a binary file on the computer that runs n8n").

### Reading

**File(s) Selector** takes the path of the file to read; to enter multiple files, enter a glob path pattern. The glob characters the docs list:

- `*`: "Matches any character zero or more times, excluding path separators."
- `**`: "Matches any character zero or more times, including path separators."
- `?`: "Matches any character except for path separators one time."
- `[]`: matches any characters inside the brackets -- "[abc] would match the characters a, b, or c, and nothing else."

Read options: **File Extension** ("Enter the extension for the file in the node output"), **File Name**, **MIME Type**, and **Put Output File in Field** ("Enter the name of the field in the output data to contain the file").

### Writing

Write takes **File Path and Name** ("Enter the destination for the file, the file's name, and the file's extension") and **Input Binary Field** ("Enter the name of the field in the node input data that will contain the binary file"). It has exactly one option: **Append**, which decides "whether to **Append** data to an existing file instead of creating a new one (turned on) or to create a new file instead of appending to existing (turned off)."

### Deployment path rules

"The paths this node can access depend on your n8n deployment."

- **n8n Cloud**: "the node can only access paths under `/home/node/`. Paths outside this directory (for example, `/tmp/` or `/data/`) fail with an access error." The default field placeholders (such as `/home/user/Pictures/**/*.png` and `/data/example.jpg`) are examples only -- on Cloud, replace them with paths under `/home/node/`. Files this node writes on Cloud may not persist across workflow executions, worker restarts, or instance redeploys, so don't use this node to store files you need to keep. "n8n reserves the `/home/node/.n8n/` directory for its internal state. Don't write your own files there." For persistence on Cloud, use a cloud storage node such as AWS S3, Google Drive, or FTP.
- **Self-hosted**: the default depends on your n8n version. n8n 1.x is open by default -- "by default the node can access any path the n8n process can reach" -- with no restriction applied unless you set the `N8N_RESTRICT_FILE_ACCESS_TO` environment variable "to one or more allowed directories (semicolon-separated)." Starting in n8n 2.0, `N8N_RESTRICT_FILE_ACCESS_TO` defaults to `~/.n8n-files` instead; to allow file operations elsewhere, set the variable explicitly.
- **Docker**: "paths refer to the n8n container's filesystem, not the Docker host. To make host directories available to this node, mount them as volumes into the container." And: "n8n recommends using absolute file paths to prevent errors."

## Compression: zip, gzip, tar, and tar.gz

"Use the Compression node to compress and decompress files. Supports Zip, Gzip, Tar, and Tar.gz formats." Choose **Compress** ("Create a compressed file from your input data") or **Decompress** ("Decompress an existing compressed file").

### Compress

Parameters: **Input Binary Field(s)** -- "Enter the name of the fields in the input data that contain the binary files you want to compress. To compress more than one file, use a comma-separated list." **Output Format** -- "Choose whether to format the compressed output as **Zip**, **Gzip**, **Tar**, or **Tar (Gzip)**." **File Name** -- "Enter the name of the compressed file the node creates." And **Put Output File in Field**, same as the other nodes.

### Decompress

"The Decompress operation detects the archive format from the file extension," supporting `.zip`, `.gz` and `.gzip`, `.tar`, and `.tar.gz` and `.tgz`. "When you decompress a `.tar.gz` or `.tgz` archive, the node extracts all member files in a single step. You don't need to decompress the gzip layer separately." **Input Binary Field(s)** again accepts a comma-separated list for multiple files, and **Output Prefix** works like this: "Enter a prefix to add to the output file name. The node uses this prefix, followed by an incrementing index, to name each extracted file."

One hard failure mode is documented: "If you pass a file with an unsupported extension, the node throws an error instead of silently producing empty output. Supported formats are `zip`, `gzip`, `tar`, `tar.gz`, and `tgz`."

## Sources

- [Convert to File node -- n8n Documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.converttofile) (accessed 2026-12-18)
- [Extract from File node -- n8n Documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.extractfromfile) (accessed 2026-12-18)
- [Read/Write Files from Disk node -- n8n Documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.readwritefile) (accessed 2026-12-18)
- [Compression node -- n8n Documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.compression) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
