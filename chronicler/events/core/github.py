#
# Copyright (C) GrimoireLab Developers
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.
#

import logging
from typing import Any

from cloudevents.http import CloudEvent
from grimoirelab_toolkit.datetime import str_to_datetime
from grimoirelab_toolkit.identities import generate_uuid

from ...eventizer import Eventizer, uuid
from .events import (
    IdentityEvent,
    IssueClosed,
    IssueClosedBy,
    IssueCommented,
    IssueCommentedBy,
    IssueOpened,
    IssueOpenedBy,
)

GITHUB_DATASOURCE = "github"

logger = logging.getLogger(__name__)


class GitHubEventizer(Eventizer):
    """Eventize GitHub issues

    GitHub also lists the pull requests as issues. Those items are
    ignored because they will be eventized as pull requests.
    """

    def eventize_item(self, raw_item: dict[str, Any]) -> list[CloudEvent]:
        item_uuid = raw_item.get("uuid", None)

        if not item_uuid:
            raise ValueError("'uuid' attribute not found on item.")
        if raw_item["backend_name"].lower() != GITHUB_DATASOURCE:
            raise ValueError(f"Item {item_uuid} is not a '{GITHUB_DATASOURCE}' item.")
        if raw_item["category"] != "issue":
            raise ValueError(f"Invalid category '{raw_item['category']}' for '{item_uuid}' item.")

        issue = raw_item["data"]

        if "pull_request" in issue:
            logger.debug(f"Item '{item_uuid}' is a pull request. Skipping.")
            return []

        source = raw_item["origin"]
        issue_data = {
            "issue_id": str(issue["id"]),
            "issue_key": str(issue["number"]),
            "issue_url": issue["html_url"],
        }

        events = []

        opened_time = self._to_timestamp(issue["created_at"])
        opened = IssueOpened(
            id=uuid(item_uuid, "opened"),
            source=source,
            datasource=GITHUB_DATASOURCE,
            time=opened_time,
            title=issue["title"],
            description=issue.get("body", None),
            user=issue.get("user", None),
            created_at=issue["created_at"],
            updated_at=issue.get("updated_at", None),
            **issue_data,
        ).to_cloudevent()
        events.append(opened)

        events.extend(
            self._process_identity(
                IssueOpenedBy, source, opened_time, opened["id"], issue.get("user_data", None)
            )
        )

        if issue.get("closed_at", None):
            closed_time = self._to_timestamp(issue["closed_at"])
            closed = IssueClosed(
                id=uuid(item_uuid, "closed", issue["closed_at"]),
                source=source,
                datasource=GITHUB_DATASOURCE,
                time=closed_time,
                user=issue.get("closed_by", None),
                closed_at=issue["closed_at"],
                reason=issue.get("state_reason", None),
                **issue_data,
            ).to_cloudevent()
            events.append(closed)

            # Perceval does not get the data of this user, so we only have its login
            events.extend(
                self._process_identity(
                    IssueClosedBy, source, closed_time, closed["id"], issue.get("closed_by", None)
                )
            )

        for comment in issue.get("comments_data", None) or []:
            comment_id = comment.get("id", None)

            if not comment_id:
                logger.warning(f"Comment without 'id' in item '{item_uuid}'. Skipping.")
                continue

            comment_time = self._to_timestamp(comment["created_at"])
            commented = IssueCommented(
                id=uuid(item_uuid, "commented", str(comment_id)),
                source=source,
                datasource=GITHUB_DATASOURCE,
                time=comment_time,
                comment_id=str(comment_id),
                comment_url=comment["html_url"],
                comment_text=comment.get("body", None),
                user=comment.get("user", None),
                comment_updated_at=comment.get("updated_at", None),
                **issue_data,
            ).to_cloudevent()
            events.append(commented)

            events.extend(
                self._process_identity(
                    IssueCommentedBy,
                    source,
                    comment_time,
                    commented["id"],
                    comment.get("user_data", None),
                )
            )

        return events

    def _process_identity(
        self,
        event_class: type[IdentityEvent],
        source: str,
        time: float,
        parent_id: str,
        raw_identity: dict[str, Any] | None,
    ) -> list[CloudEvent]:
        """Obtain the identity event of a user.

        :param event_class: class of the identity event
        :param source: source of the event
        :param time: time of the event
        :param parent_id: identifier of the event where the user took part
        :param raw_identity: user as it is returned by GitHub

        :returns: a list with the event of the identity, or an empty list
            when there is no user or it cannot be identified
        """
        if not raw_identity:
            return []

        username = raw_identity.get("login", None)
        email = raw_identity.get("email", None)
        name = raw_identity.get("name", None)

        try:
            identity_id = generate_uuid(
                source=GITHUB_DATASOURCE,
                email=email,
                name=name,
                username=username,
            )
        except ValueError as e:
            logger.warning(
                f"Cannot generate UUID for identity '{raw_identity}' "
                f"in event '{parent_id}': {e}. Skipping."
            )
            return []

        role = event_class.TYPE.split(".")[-1]

        event = event_class(
            id=uuid(parent_id, role, identity_id),
            linkedevent=parent_id,
            source=source,
            datasource=GITHUB_DATASOURCE,
            time=time,
            name=name,
            username=username,
            email=email,
            uuid=identity_id,
        )

        return [event.to_cloudevent()]

    @staticmethod
    def _to_timestamp(date: str) -> float:
        """Convert a date returned by GitHub to a timestamp."""

        return str_to_datetime(date).timestamp()
