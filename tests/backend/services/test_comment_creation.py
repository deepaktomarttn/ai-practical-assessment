"""Unit tests for CommentService.add_comment and list_comments.

Ensures comments are only persisted when both the ticket and author exist.
"""

from unittest.mock import MagicMock

import pytest

from app.exceptions import NotFoundError
from app.models import Comment
from app.schemas import CommentCreateRequest
from app.services import CommentService
from factories import make_comment


class TestCommentCreation:
    def test_add_comment_persists_and_returns_response(
        self,
        comment_service: CommentService,
        mock_db: MagicMock,
        mock_ticket_repo: MagicMock,
        mock_comment_repo: MagicMock,
        mock_user_service: MagicMock,
        alice,
        open_ticket,
    ):
        saved_comment = make_comment(
            comment_id=50,
            ticket_id=open_ticket.id,
            message="Looking into it",
            author=alice,
        )
        mock_ticket_repo.exists.return_value = True
        mock_comment_repo.add.side_effect = lambda comment: _assign_comment_id(comment, saved_comment)
        mock_comment_repo.get_by_id_with_author.return_value = saved_comment

        result = comment_service.add_comment(
            open_ticket.id,
            alice.id,
            CommentCreateRequest(message="Looking into it"),
        )

        mock_user_service.require_user.assert_called_once_with(alice.id)
        mock_ticket_repo.exists.assert_called_once_with(open_ticket.id)
        mock_comment_repo.add.assert_called_once()
        saved: Comment = mock_comment_repo.add.call_args.args[0]
        assert saved.ticket_id == open_ticket.id
        assert saved.message == "Looking into it"
        assert saved.created_by_id == alice.id
        mock_db.commit.assert_called_once()
        assert result.id == 50
        assert result.message == "Looking into it"
        assert result.created_by.id == alice.id

    def test_add_comment_ticket_not_found(
        self,
        comment_service: CommentService,
        mock_ticket_repo: MagicMock,
        mock_comment_repo: MagicMock,
        mock_db: MagicMock,
        alice,
    ):
        mock_ticket_repo.exists.return_value = False

        with pytest.raises(NotFoundError, match="Ticket with id 999 not found"):
            comment_service.add_comment(
                999,
                alice.id,
                CommentCreateRequest(message="Orphan comment"),
            )

        mock_comment_repo.add.assert_not_called()
        mock_db.commit.assert_not_called()

    def test_add_comment_user_not_found(
        self,
        comment_service: CommentService,
        mock_ticket_repo: MagicMock,
        mock_comment_repo: MagicMock,
        mock_db: MagicMock,
        open_ticket,
    ):
        mock_ticket_repo.exists.return_value = True

        with pytest.raises(NotFoundError, match="User with id 999 not found"):
            comment_service.add_comment(
                open_ticket.id,
                999,
                CommentCreateRequest(message="Unknown author"),
            )

        mock_comment_repo.add.assert_not_called()
        mock_db.commit.assert_not_called()

    def test_list_comments_returns_ordered_responses(
        self,
        comment_service: CommentService,
        mock_ticket_repo: MagicMock,
        mock_comment_repo: MagicMock,
        alice,
        bob,
        open_ticket,
    ):
        mock_ticket_repo.exists.return_value = True
        mock_comment_repo.list_by_ticket_id.return_value = [
            make_comment(
                comment_id=1,
                ticket_id=open_ticket.id,
                message="First",
                author=bob,
            ),
            make_comment(
                comment_id=2,
                ticket_id=open_ticket.id,
                message="Second",
                author=alice,
            ),
        ]

        comments = comment_service.list_comments(open_ticket.id)

        assert len(comments) == 2
        assert comments[0].message == "First"
        assert comments[1].message == "Second"

    def test_list_comments_ticket_not_found(
        self,
        comment_service: CommentService,
        mock_ticket_repo: MagicMock,
        mock_comment_repo: MagicMock,
    ):
        mock_ticket_repo.exists.return_value = False

        with pytest.raises(NotFoundError, match="Ticket with id 999 not found"):
            comment_service.list_comments(999)

        mock_comment_repo.list_by_ticket_id.assert_not_called()


def _assign_comment_id(source: Comment, template: Comment) -> Comment:
    source.id = template.id
    source.created_at = template.created_at
    source.author = template.author
    return source
