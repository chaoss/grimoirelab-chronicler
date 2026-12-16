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

import json
import unittest

from grimoirelab_toolkit.identities import generate_uuid

from chronicler.eventizer import eventize, uuid
from chronicler.events.core.events import (
    IssueClosed,
    IssueClosedBy,
    IssueCommented,
    IssueCommentedBy,
    IssueOpened,
    IssueOpenedBy,
)
from chronicler.events.core.github import GitHubEventizer

ITEM_UUID = "a548ead04e53ace59cbfc271849b23d00dc9d251"

USER = {"login": "example_user", "id": 51320071, "type": "User"}
USER_DATA = {**USER, "name": "Example User", "email": "example@example.com"}

COMMENT = {
    "id": 3767671300,
    "html_url": "https://github.com/example_user/tmp/issues/1#issuecomment-3767671300",
    "created_at": "2026-01-19T12:20:19Z",
    "updated_at": "2026-01-19T12:20:19Z",
    "body": "Comment 1",
    "user": USER,
    "user_data": USER_DATA,
}


def make_item(**data):
    """Create a GitHub issue item, with the given data updated."""

    item = {
        "backend_name": "GitHub",
        "backend_version": "1.0.0",
        "category": "issue",
        "origin": "https://github.com/example_user/tmp",
        "uuid": ITEM_UUID,
        "updated_on": 1768825230.0,
        "data": {
            "id": 3829113706,
            "number": 1,
            "title": "Test issue",
            "body": "Description issue",
            "html_url": "https://github.com/example_user/tmp/issues/1",
            "state": "open",
            "state_reason": None,
            "created_at": "2026-01-19T10:45:53Z",
            "updated_at": "2026-01-19T10:46:13Z",
            "closed_at": None,
            "closed_by": None,
            "user": USER,
            "user_data": USER_DATA,
            "comments_data": [],
        },
    }
    item["data"].update(data)

    return item


class GitHubEventizerTestCase(unittest.TestCase):
    """Unit tests for GitHubEventizer class"""

    def test_eventize_item_closed_issue(self):
        """Check if it produces the right events from a closed issue with comments"""

        eventizer = GitHubEventizer()

        raw_item = make_item(
            state="closed",
            state_reason="completed",
            closed_at="2026-01-19T12:20:30Z",
            closed_by=USER,
            comments_data=[COMMENT],
        )

        events = eventizer.eventize_item(raw_item)

        self.assertEqual(len(events), 6)

        opened = events[0]
        self.assertEqual(opened["id"], uuid(ITEM_UUID, "opened"))
        self.assertEqual(opened["type"], IssueOpened.TYPE)
        self.assertEqual(opened["source"], "https://github.com/example_user/tmp")
        self.assertEqual(opened["datasource"], "github")
        self.assertEqual(opened["time"], 1768819553.0)
        self.assertNotIn("linkedevent", opened.get_attributes())
        self.assertEqual(opened.data["issue_id"], "3829113706")
        self.assertEqual(opened.data["issue_key"], "1")
        self.assertEqual(opened.data["issue_url"], "https://github.com/example_user/tmp/issues/1")
        self.assertEqual(opened.data["title"], "Test issue")
        self.assertEqual(opened.data["description"], "Description issue")
        self.assertEqual(opened.data["user"], USER)
        self.assertEqual(opened.data["created_at"], "2026-01-19T10:45:53Z")
        self.assertEqual(opened.data["updated_at"], "2026-01-19T10:46:13Z")

        identity_id = generate_uuid(
            source="github",
            email="example@example.com",
            name="Example User",
            username="example_user",
        )

        opened_by = events[1]
        self.assertEqual(opened_by["id"], uuid(opened["id"], "opened_by", identity_id))
        self.assertEqual(opened_by["type"], IssueOpenedBy.TYPE)
        self.assertEqual(opened_by["linkedevent"], opened["id"])
        self.assertEqual(opened_by["datasource"], "github")
        self.assertEqual(opened_by["time"], 1768819553.0)
        self.assertEqual(opened_by.data["name"], "Example User")
        self.assertEqual(opened_by.data["username"], "example_user")
        self.assertEqual(opened_by.data["email"], "example@example.com")
        self.assertEqual(opened_by.data["uuid"], identity_id)
        self.assertEqual(opened_by.data["role"], "opened_by")

        closed = events[2]
        self.assertEqual(closed["id"], uuid(ITEM_UUID, "closed", "2026-01-19T12:20:30Z"))
        self.assertEqual(closed["type"], IssueClosed.TYPE)
        self.assertEqual(closed["datasource"], "github")
        self.assertEqual(closed["time"], 1768825230.0)
        self.assertNotIn("linkedevent", closed.get_attributes())
        self.assertEqual(closed.data["issue_id"], "3829113706")
        self.assertEqual(closed.data["issue_key"], "1")
        self.assertEqual(closed.data["user"], USER)
        self.assertEqual(closed.data["closed_at"], "2026-01-19T12:20:30Z")
        self.assertEqual(closed.data["reason"], "completed")

        # The user that closed the issue only has the login
        identity_id = generate_uuid(source="github", email=None, name=None, username="example_user")

        closed_by = events[3]
        self.assertEqual(closed_by["id"], uuid(closed["id"], "closed_by", identity_id))
        self.assertEqual(closed_by["type"], IssueClosedBy.TYPE)
        self.assertEqual(closed_by["linkedevent"], closed["id"])
        self.assertEqual(closed_by["time"], 1768825230.0)
        self.assertIsNone(closed_by.data["name"])
        self.assertEqual(closed_by.data["username"], "example_user")
        self.assertIsNone(closed_by.data["email"])
        self.assertEqual(closed_by.data["uuid"], identity_id)
        self.assertEqual(closed_by.data["role"], "closed_by")

        commented = events[4]
        self.assertEqual(commented["id"], uuid(ITEM_UUID, "commented", "3767671300"))
        self.assertEqual(commented["type"], IssueCommented.TYPE)
        self.assertEqual(commented["datasource"], "github")
        self.assertEqual(commented["time"], 1768825219.0)
        self.assertNotIn("linkedevent", commented.get_attributes())
        self.assertEqual(commented.data["issue_id"], "3829113706")
        self.assertEqual(commented.data["issue_key"], "1")
        self.assertEqual(
            commented.data["issue_url"], "https://github.com/example_user/tmp/issues/1"
        )
        self.assertEqual(commented.data["comment_id"], "3767671300")
        self.assertEqual(
            commented.data["comment_url"],
            "https://github.com/example_user/tmp/issues/1#issuecomment-3767671300",
        )
        self.assertEqual(commented.data["comment_text"], "Comment 1")
        self.assertEqual(commented.data["user"], USER)
        self.assertEqual(commented.data["comment_updated_at"], "2026-01-19T12:20:19Z")

        identity_id = generate_uuid(
            source="github",
            email="example@example.com",
            name="Example User",
            username="example_user",
        )

        commented_by = events[5]
        self.assertEqual(commented_by["id"], uuid(commented["id"], "commented_by", identity_id))
        self.assertEqual(commented_by["type"], IssueCommentedBy.TYPE)
        self.assertEqual(commented_by["linkedevent"], commented["id"])
        self.assertEqual(commented_by["time"], 1768825219.0)
        self.assertEqual(commented_by.data["uuid"], identity_id)
        self.assertEqual(commented_by.data["role"], "commented_by")

    def test_eventize_item_open_issue(self):
        """Check that an open issue only produces the events of its creation"""

        eventizer = GitHubEventizer()

        events = eventizer.eventize_item(make_item())

        self.assertEqual([e["type"] for e in events], [IssueOpened.TYPE, IssueOpenedBy.TYPE])

    def test_eventize_item_closed_without_user(self):
        """Check that an issue closed by an unknown user still produces the closed event"""

        eventizer = GitHubEventizer()

        raw_item = make_item(state="closed", closed_at="2026-01-19T12:20:30Z", closed_by=None)

        events = eventizer.eventize_item(raw_item)

        self.assertEqual(
            [e["type"] for e in events],
            [IssueOpened.TYPE, IssueOpenedBy.TYPE, IssueClosed.TYPE],
        )
        self.assertIsNone(events[2].data["user"])
        self.assertIsNone(events[2].data["reason"])

    def test_eventize_item_pull_request(self):
        """Check that the pull requests are ignored"""

        eventizer = GitHubEventizer()

        raw_item = make_item(
            html_url="https://github.com/example_user/tmp/pull/2",
            pull_request={"url": "https://api.github.com/repos/example_user/tmp/pulls/2"},
        )

        events = eventizer.eventize_item(raw_item)

        self.assertEqual(events, [])

    def test_eventize_item_without_identities(self):
        """Check that the users that cannot be identified are skipped"""

        eventizer = GitHubEventizer()

        raw_item = make_item(
            user_data={},
            comments_data=[{**COMMENT, "user_data": {"login": None}}],
        )

        with self.assertLogs("chronicler.events.core.github", level="WARNING") as logs:
            events = eventizer.eventize_item(raw_item)

        self.assertEqual([e["type"] for e in events], [IssueOpened.TYPE, IssueCommented.TYPE])
        self.assertEqual(len(logs.output), 1)
        self.assertIn("Cannot generate UUID for identity", logs.output[0])

    def test_eventize_item_comment_without_id(self):
        """Check that the comments without id are skipped"""

        eventizer = GitHubEventizer()

        raw_item = make_item(comments_data=[{**COMMENT, "id": None}])

        with self.assertLogs("chronicler.events.core.github", level="WARNING") as logs:
            events = eventizer.eventize_item(raw_item)

        self.assertEqual([e["type"] for e in events], [IssueOpened.TYPE, IssueOpenedBy.TYPE])
        self.assertIn("Comment without 'id'", logs.output[0])

    def test_eventize_item_invalid_backend(self):
        """Check if it fails when the item is not from GitHub"""

        eventizer = GitHubEventizer()

        raw_item = make_item()
        raw_item["backend_name"] = "Git"

        with self.assertRaisesRegex(ValueError, f"Item {ITEM_UUID} is not a 'github' item."):
            eventizer.eventize_item(raw_item)

    def test_eventize_item_invalid_category(self):
        """Check if it fails when the category is not an issue"""

        eventizer = GitHubEventizer()

        raw_item = make_item()
        raw_item["category"] = "repository"

        with self.assertRaisesRegex(ValueError, "Invalid category 'repository'"):
            eventizer.eventize_item(raw_item)

    def test_eventize_item_no_uuid(self):
        """Check if it fails when the item does not have an uuid"""

        eventizer = GitHubEventizer()

        raw_item = make_item()
        del raw_item["uuid"]

        with self.assertRaisesRegex(ValueError, "'uuid' attribute not found on item."):
            eventizer.eventize_item(raw_item)

    def test_eventize(self):
        """Check if it eventizes the items of a file, ignoring the pull requests"""

        with open("data/github_issues.txt", "r") as file:
            raw_items = [json.loads(line) for line in file]

        self.assertEqual(len(raw_items), 3)

        events = list(eventize("github", iter(raw_items)))

        self.assertEqual(
            [e["type"] for e in events],
            [
                IssueOpened.TYPE,
                IssueOpenedBy.TYPE,
                IssueCommented.TYPE,
                IssueCommentedBy.TYPE,
                IssueOpened.TYPE,
                IssueOpenedBy.TYPE,
                IssueClosed.TYPE,
                IssueClosedBy.TYPE,
                IssueCommented.TYPE,
                IssueCommentedBy.TYPE,
            ],
        )
        self.assertEqual({e["datasource"] for e in events}, {"github"})
        self.assertEqual(
            {e["source"] for e in events},
            {"https://github.com/example_user/tmp"},
        )


if __name__ == "__main__":
    unittest.main()
