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

import unittest

from chronicler.eventizer import GrimoireLabEvent
from chronicler.events.core import events


def all_event_classes(parent=GrimoireLabEvent):
    for kls in parent.__subclasses__():
        yield kls
        yield from all_event_classes(kls)


class EventTestCase(unittest.TestCase):
    """Unit tests for Event classes"""

    def test_to_cloudevent(self):
        """Check if attributes and data are split correctly"""

        event = events.CommitFileAdded(
            id="1234",
            linkedevent="abcd",
            source="https://example.git",
            datasource="git",
            time=1344966351.0,
            commit="c6ba8f7a",
            filename="ddd/finalthing",
            modes=["000000", "100644"],
            indexes=["0000000...", "e69de29..."],
        )

        cloudevent = event.to_cloudevent()

        self.assertEqual(cloudevent["id"], "1234")
        self.assertEqual(cloudevent["linkedevent"], "abcd")
        self.assertEqual(cloudevent["type"], "org.grimoirelab.events.commit.file.added")
        self.assertEqual(cloudevent["datasource"], "git")
        self.assertEqual(cloudevent["source"], "https://example.git")
        self.assertEqual(cloudevent["time"], 1344966351.0)

        self.assertEqual(
            cloudevent.data,
            {
                "commit": "c6ba8f7a",
                "filename": "ddd/finalthing",
                "modes": ["000000", "100644"],
                "indexes": ["0000000...", "e69de29..."],
                "similarity": None,
                "new_filename": None,
                "added_lines": None,
                "deleted_lines": None,
            },
        )

    def test_datasource_is_given_on_creation(self):
        """Check that the data source is set by whoever creates the event"""

        kwargs = {
            "id": "1234",
            "source": "https://example.git",
            "time": 1344966351.0,
            "commit": "c6ba8f7a",
            "filename": "ddd/finalthing",
            "modes": [],
            "indexes": [],
        }

        event = events.CommitFileAdded(datasource="git", **kwargs)
        self.assertEqual(event.to_cloudevent()["datasource"], "git")

        event = events.CommitFileAdded(datasource="other", **kwargs)
        self.assertEqual(event.to_cloudevent()["datasource"], "other")

        # The data source is an attribute, not part of the data
        self.assertNotIn("datasource", event.to_cloudevent().data)

    def test_datasource_is_required(self):
        """Check if it fails when the data source is not given"""

        with self.assertRaises(TypeError):
            events.CommitFileAdded(
                id="1234",
                source="https://example.git",
                time=1344966351.0,
                commit="c6ba8f7a",
                filename="ddd/finalthing",
                modes=[],
                indexes=[],
            )

    def test_linkedevent_is_optional(self):
        """Check that linkedevent is not set when it is not given"""

        event = events.Commit(
            id="1234",
            source="https://example.git",
            datasource="git",
            time=1344966351.0,
            author="John Smith <jsmith@example.com>",
            author_date="Tue Aug 14 14:45:51 2012 -0300",
            committer="John Smith <jsmith@example.com>",
            commit_date="Tue Aug 14 14:45:51 2012 -0300",
            commit="c6ba8f7a",
            files=[],
            message="Add one final file",
            parents=[],
            refs=[],
        )

        cloudevent = event.to_cloudevent()

        self.assertNotIn("linkedevent", cloudevent.get_attributes())

    def test_identity_event(self):
        """Check if identity events are generated with the right attributes and data"""

        event = events.CommitAuthoredBy(
            id="1234",
            linkedevent="abcd",
            source="https://example.git",
            datasource="git",
            time=1344966351.0,
            name="John Smith",
            username=None,
            email="jsmith@example.com",
            uuid="efgh",
        )

        cloudevent = event.to_cloudevent()

        self.assertEqual(cloudevent["type"], "org.grimoirelab.events.commit.authored_by")
        self.assertEqual(cloudevent["linkedevent"], "abcd")
        self.assertEqual(cloudevent["datasource"], "git")
        self.assertEqual(
            cloudevent.data,
            {
                "name": "John Smith",
                "username": None,
                "email": "jsmith@example.com",
                "uuid": "efgh",
                "role": "authored_by",
            },
        )

    def test_identity_event_requires_linkedevent(self):
        """Check if identity events fail when they are not linked to an event"""

        with self.assertRaisesRegex(ValueError, "'linkedevent' is required"):
            events.CommitAuthoredBy(
                id="1234",
                source="https://example.git",
                datasource="git",
                time=1344966351.0,
                name="John Smith",
                username=None,
                email="jsmith@example.com",
                uuid="efgh",
            )

    def test_issue_events(self):
        """Check if issue events are generated with the right attributes and data"""

        kwargs = {
            "source": "https://github.com/example/repo",
            "datasource": "github",
            "time": 1768819553.0,
            "issue_id": "3829113706",
            "issue_key": "1",
            "issue_url": "https://github.com/example/repo/issues/1",
        }
        issue_data = {
            "issue_id": "3829113706",
            "issue_key": "1",
            "issue_url": "https://github.com/example/repo/issues/1",
        }
        user = {"login": "example_user", "id": 51320071}

        opened = events.IssueOpened(
            id="1",
            title="Test issue",
            description="Description of the issue",
            user=user,
            created_at="2026-01-19T10:45:53Z",
            updated_at="2026-01-19T10:46:13Z",
            **kwargs,
        ).to_cloudevent()

        self.assertEqual(opened["type"], "org.grimoirelab.events.issue.opened")
        self.assertEqual(opened["datasource"], "github")
        self.assertNotIn("linkedevent", opened.get_attributes())
        self.assertEqual(
            opened.data,
            {
                **issue_data,
                "title": "Test issue",
                "description": "Description of the issue",
                "user": user,
                "created_at": "2026-01-19T10:45:53Z",
                "updated_at": "2026-01-19T10:46:13Z",
            },
        )

        # The update date is optional
        opened = events.IssueOpened(
            id="1",
            title="Test issue",
            description=None,
            user=None,
            created_at="2026-01-19T10:45:53Z",
            **kwargs,
        ).to_cloudevent()

        self.assertIsNone(opened.data["updated_at"])

        closed = events.IssueClosed(
            id="2",
            user=user,
            closed_at="2026-01-19T10:46:13Z",
            reason="completed",
            **kwargs,
        ).to_cloudevent()

        self.assertEqual(closed["type"], "org.grimoirelab.events.issue.closed")
        self.assertNotIn("linkedevent", closed.get_attributes())
        self.assertEqual(
            closed.data,
            {
                **issue_data,
                "user": user,
                "closed_at": "2026-01-19T10:46:13Z",
                "reason": "completed",
            },
        )

        closed = events.IssueClosed(
            id="3",
            user=None,
            closed_at="2026-01-19T10:46:13Z",
            **kwargs,
        ).to_cloudevent()

        self.assertIsNone(closed.data["user"])
        self.assertIsNone(closed.data["reason"])

        commented = events.IssueCommented(
            id="4",
            comment_id="3767671300",
            comment_url="https://github.com/example/repo/issues/1#issuecomment-3767671300",
            comment_text="Comment 1",
            user=user,
            comment_updated_at="2026-01-19T10:45:59Z",
            **kwargs,
        ).to_cloudevent()

        self.assertEqual(commented["type"], "org.grimoirelab.events.issue.commented")
        self.assertNotIn("linkedevent", commented.get_attributes())
        self.assertEqual(
            commented.data,
            {
                **issue_data,
                "comment_id": "3767671300",
                "comment_url": "https://github.com/example/repo/issues/1#issuecomment-3767671300",
                "comment_text": "Comment 1",
                "user": user,
                "comment_updated_at": "2026-01-19T10:45:59Z",
            },
        )

        # The update date is optional
        commented = events.IssueCommented(
            id="5",
            comment_id="3767671301",
            comment_url="https://github.com/example/repo/issues/1#issuecomment-3767671301",
            comment_text=None,
            user=None,
            **kwargs,
        ).to_cloudevent()

        self.assertIsNone(commented.data["comment_updated_at"])

    def test_issue_identity_events(self):
        """Check if the identities of issue events are generated with the right role"""

        expected = {
            events.IssueOpenedBy: ("org.grimoirelab.events.issue.opened_by", "opened_by"),
            events.IssueClosedBy: ("org.grimoirelab.events.issue.closed_by", "closed_by"),
            events.IssueCommentedBy: ("org.grimoirelab.events.issue.commented_by", "commented_by"),
        }

        for kls, (event_type, role) in expected.items():
            event = kls(
                id="1234",
                linkedevent="abcd",
                source="https://github.com/example/repo",
                datasource="github",
                time=1768819553.0,
                name=None,
                username="example_user",
                email=None,
                uuid="efgh",
            )

            cloudevent = event.to_cloudevent()

            self.assertEqual(cloudevent["type"], event_type)
            self.assertEqual(cloudevent["linkedevent"], "abcd")
            self.assertEqual(cloudevent["datasource"], "github")
            self.assertEqual(cloudevent.data["role"], role)
            self.assertEqual(cloudevent.data["username"], "example_user")

    def test_commit_extra_fields(self):
        """Check if the extra fields of a commit are merged into the data"""

        event = events.Commit(
            id="1234",
            source="https://example.git",
            datasource="git",
            time=1344966351.0,
            author="John Smith <jsmith@example.com>",
            author_date="Tue Aug 14 14:45:51 2012 -0300",
            committer="John Smith <jsmith@example.com>",
            commit_date="Tue Aug 14 14:45:51 2012 -0300",
            commit="c6ba8f7a",
            files=[],
            message="Add one final file",
            parents=[],
            refs=[],
            extra={"Signed-off-by": ["Jane Rae <jrae@example.com>"]},
        )

        data = event.to_cloudevent().data

        self.assertEqual(data["Signed-off-by"], ["Jane Rae <jrae@example.com>"])
        self.assertNotIn("extra", data)

    def test_missing_field(self):
        """Check if it fails when a required field is missing"""

        with self.assertRaises(TypeError):
            events.CommitFileAdded(
                id="1234",
                source="https://example.git",
                datasource="git",
                time=1344966351.0,
            )

    def test_unknown_field(self):
        """Check if it fails when an unknown field is given"""

        with self.assertRaises(TypeError):
            events.CommitFileAdded(
                id="1234",
                source="https://example.git",
                datasource="git",
                time=1344966351.0,
                commit="c6ba8f7a",
                filename="ddd/finalthing",
                modes=[],
                indexes=[],
                unknown="value",
            )

    def test_event_definitions(self):
        """Check that concrete events define their type and describe their fields"""

        types = []

        for kls in all_event_classes():
            if "TYPE" not in vars(kls):
                continue

            self.assertTrue(kls.TYPE.startswith("org.grimoirelab.events."), kls)

            for f in kls.data_fields():
                self.assertIn("description", f.metadata, f"{kls.__name__}.{f.name}")

            types.append(kls.TYPE)

        self.assertGreater(len(types), 0)
        self.assertEqual(len(types), len(set(types)), "duplicated event types")


if __name__ == "__main__":
    unittest.main()
