# Events

## Overview

Each event is structured into two parts:

- Attributes: metadata providing contextual information about the event and present in
all types of events. The attributes are based on the CloudEvents specification.
- Data: other information specific to the event.


### Attributes

| Field       | Type           | Description                                               |
|------------ |---------------|-----------------------------------------------------------|
| id          | String         | Event identifier                                          |
| datasource  | String         | Name of the data source that generated the event          |
| linkedevent | String         | Optional. Identifier of the event this event derives from. It is omitted on events that do not derive from another event |
| source      | URI-reference  | URL to the repository                                     |
| specversion | String         | The version of the CloudEvents specification used         |
| time        | Timestamp      | Timestamp of when the event happened                      |
| type        | String         | Defines the event type. Prefixed by 'org.grimoirelab'     |


## Events

### Git

Git events are related to commits in git repositories.

#### Commit

- Event type: `org.grimoirelab.events.commit`

| Field         | Type                           | Description                                                                                                                                                                                                                             |
|---------------|--------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| author        | `String`                       | Author of the commit                                                                                                                                                                                                                    |
| author_date   | `String`                       | Date when the author originally made the commit                                                                                                                                                                                         |
| committer     | `String`                       | Committer of the changes                                                                                                                                                                                                                 |
| commit_date   | `String`                       | Date when the commit was last modified                                                                                                                                                                                                  |
| commit        | `String`                       | Commit hash                                                                                                                                                                                                                             |
| files         | `List` ([file](#file-objects)) | Information about the changed files                                                                                                                                                                                                     |
| message       | `String`                       | Commit message                                                                                                                                                                                                                          |
| parents       | `List (string)`                | Hashes of logical predecessors in the line of development. See [parent](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-aiddefparentaparent) in Git documentation                                                    |
| refs          | `List (string)`                | Git references. See [ref](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-aiddefrefaref) in Git documentation                                                                                                        |
| Signed-off-by | `String`                       | A trailer at the end of the commit message to certify that the committer has the rights to submit the work. See [--signoff](https://git-scm.com/docs/git-commit#Documentation/git-commit.txt-code--no-signoffcode) in Git documentation |

#### Merge commit

- Event type: `org.grimoirelab.events.commit.merge`

| Field      | Type                           | Description                                                                                                                                                                          |
|------------|--------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| author     | `String`                       | Author of the commit                                                                                                                                                                 |
| author_date | `String`                       | Date when the author originally made the commit                                                                                                                                      |
| committer  | `String`                       | Committer of the changes                                                                                                                                                              |
| commit_date | `String`                       | Date when the commit was last modified                                                                                                                                               |
| commit     | `String`                       | Commit hash                                                                                                                                                                          |
| files      | `List` ([file](#file-objects)) | List of files changed                                                                                                                                                                |
| merge      | `String`                       | The tips of the merged branches                                                                                                                                                      |
| message    | `String`                       | Commit message                                                                                                                                                                       |
| parents    | `List (string)`                | Hashes of logical predecessors in the line of development. See [parent](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-aiddefparentaparent) in Git documentation |
| refs       | `List (string)`                | Git references. See [ref](https://git-scm.com/docs/gitglossary#Documentation/gitglossary.txt-aiddefrefaref) in Git documentation                                                     |

#### Commit file actions

| Field         | Type            | Description                                                |
|---------------|-----------------|------------------------------------------------------------|
| commit        | `String`        | Commit hash                                                |
| filename      | `String`        | Name of the file                                           |
| modes         | `List (String)` | Git file modes                                             |
| indexes       | `List (String)` | Git indexes                                                |
| similarity    | `String`        | Percentage of unchanged lines in copied or replaced files. |
| new_filename  | `String`        | Name of the new file                                       |
| added_lines   | `String`        | Number of added lines in the commit                        |
| deleted_lines | `String`        | Number of deleted lines in the commit                      |

##### File added

- Event type: `org.grimoirelab.events.commit.file.added`

##### File modified

- Event type: `org.grimoirelab.events.commit.file.modified`

##### File deleted

- Event type: `org.grimoirelab.events.commit.file.deleted`

##### File replaced

- Event type: `org.grimoirelab.events.commit.file.replaced`

##### File copied

- Event type: `org.grimoirelab.events.commit.file.copied`

##### File type changed

- Event type: `org.grimoirelab.events.commit.file.typechanged`

#### File objects

File objects found in the `files` field of [commit](#commit) and [merge commit](#merge-commit) events.

| Field   | Type            | Description                         |
|---------|-----------------|-------------------------------------|
| action  | `String`        | Identifier of the action performed  |
| added   | `String`        | Number of added lines in the file   |
| file    | `String`        | File name                           |
| indexes | `List (String)` | Git indexes                         |
| modes   | `List (String)` | Git file modes                      |
| removed | `String`        | Number of deleted lines in the file |

#### Commit contributors

Information about contributors related to a commit. These events are linked to the
event of the commit through the attribute `linkedevent`, which is always set.

| Field    | Type     | Description                          |
|----------|----------|--------------------------------------|
| name     | `String` | Name of the contributor              |
| username | `String` | Username of the contributor          |
| email    | `String` | Email of the contributor             |
| uuid     | `String` | Unique identifier of the contributor |
| role     | `String` | Role of the contributor.             |

##### Author

Identifies the person who originally wrote the patch or commit.

- Event type: `org.grimoirelab.events.commit.authored_by`

##### Committer

Identifies the person who applied or committed the patch to the repository.

- Event type: `org.grimoirelab.events.commit.committed_by`

##### Acked-by

Identifies the person who is more familiar with the area the patch
attempts to modify and has approved the patch.

- Event type: `org.grimoirelab.events.commit.acked_by`

##### Co-authored-by

Identifies people who exchanged drafts of a patch before submitting it.

- Event type: `org.grimoirelab.events.commit.co_authored_by`

##### Helped-by

Identifies someone who suggested ideas for changes without providing the precise
changes in patch form.

- Event type: `org.grimoirelab.events.commit.helped_by`

##### Mentored-by

Identifies someone who helped develop a patch as part of a mentorship program
(e.g., GSoC or Outreachy).

- Event type: `org.grimoirelab.events.commit.mentored_by`

##### Reported-by

Identifies the person who found the bug that the patch attempts to fix.

- Event type: `org.grimoirelab.events.commit.reported_by`

##### Reviewed-by
Identifies the reviewer who, after a detailed analysis, is completely satisfied
with the patch.

- Event type: `org.grimoirelab.events.commit.reviewed_by`

##### Signed-off-by

Indicates that the committer certifies they have the rights to submit the work,
typically by adding a sign-off line in the commit message.

- Event type: `org.grimoirelab.events.commit.signed_off_by`

##### Suggested-by

Identifies the person who suggested the idea for a patch.

- Event type: `org.grimoirelab.events.commit.suggested_by`

##### Tested-by

Identifies the person who applied the patch and found it to have the desired effect.

- Event type: `org.grimoirelab.events.commit.tested_by`

### Issues

Issue events describe what happened in an issue of a bug tracker or a code
hosting platform. They only include the identifiers of the issue and facts
whose time is known. The events of an issue are not linked to each other; they
include the identifiers of the issue instead. Only the contributors are linked,
to the event where they took part.

#### Issue events

Fields shared by the events of an issue, except the contributors.

| Field     | Type     | Description                                                                                               |
|-----------|----------|-----------------------------------------------------------------------------------------------------------|
| issue_id  | `String` | Identifier of the issue in the data source                                                                |
| issue_key | `String` | Identifier of the issue in its repository, as shown to the users (e.g. `1` in GitHub, `PROJ-123` in Jira) |
| issue_url | `String` | URL of the issue                                                                                          |

##### Opened

The issue was created. The time of the event is the creation time.
This event is not linked to any other event.

- Event type: `org.grimoirelab.events.issue.opened`

| Field       | Type     | Description                                                                        |
|-------------|----------|------------------------------------------------------------------------------------|
| title       | `String` | Title of the issue                                                                 |
| description | `String` | Description of the issue                                                           |
| user        | `Object` | User who opened the issue, as returned by the data source                          |
| created_at  | `String` | Date when the issue was created, as returned by the data source                    |
| updated_at  | `String` | Date when the issue was last updated, as returned by the data source, if any       |

##### Closed

The issue was closed. The time of the event is the closing time.

- Event type: `org.grimoirelab.events.issue.closed`

| Field     | Type     | Description                                                    |
|-----------|----------|----------------------------------------------------------------|
| user      | `Object` | User who closed the issue, as returned by the data source      |
| closed_at | `String` | Date when the issue was closed, as returned by the data source |
| reason    | `String` | Reason why the issue was closed, when the data source has it   |

##### Commented

A comment was added to the issue. The time of the event is the time when the
comment was created.

- Event type: `org.grimoirelab.events.issue.commented`

| Field              | Type     | Description                                                                        |
|--------------------|----------|------------------------------------------------------------------------------------|
| comment_id         | `String` | Identifier of the comment                                                          |
| comment_url        | `String` | URL of the comment                                                                 |
| comment_text       | `String` | Text of the comment                                                                |
| user               | `Object` | User who commented, as returned by the data source                                 |
| comment_updated_at | `String` | Date when the comment was last updated, as returned by the data source, if any     |

#### Issue contributors

Information about contributors related to an issue. They have the same fields
as the [commit contributors](#commit-contributors). Each event is linked to the
event where the contributor took part, through the attribute `linkedevent`.

##### Opened by

Identifies the person who created the issue. Linked to the
[opened](#opened) event.

- Event type: `org.grimoirelab.events.issue.opened_by`

##### Closed by

Identifies the person who closed the issue. Linked to the [closed](#closed) event.

- Event type: `org.grimoirelab.events.issue.closed_by`

##### Commented by

Identifies the person who wrote a comment. Linked to the
[commented](#commented) event.

- Event type: `org.grimoirelab.events.issue.commented_by`
