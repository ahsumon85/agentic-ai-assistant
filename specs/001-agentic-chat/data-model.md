# Data model

## Conversation

| Field | Type | Notes |
| --- | --- | --- |
| id | string (uuid) | Created by `POST /chat` when omitted |
| messages | list | Append-only for a turn's stored records |

### Message

| Field | Type | Notes |
| --- | --- | --- |
| role | `user` \| `assistant` \| `tool` | `tool` is a summary for the UI |
| content | string | |
| name | string or null | Tool name when role is `tool` |

Replay to the model uses `user` and `assistant` only, latest 30.

Validation: user content length 1–8000 at the API. Ids are opaque strings.

## Todo

Scoped by `conversation_id`. Deleted with the conversation.

| Field | Type | Notes |
| --- | --- | --- |
| id | string | 8 hex characters |
| title | string | 1–200, trimmed |
| done | bool | false until `complete` |

## Document

Shared index, not owned by a conversation.

| Field | Type | Notes |
| --- | --- | --- |
| document_id | string (uuid) | |
| filename | string | Basename only |
| chunks | text[] | About 800 characters, 100 overlap |

Chroma metadata per chunk: `document_id`, `filename`, `chunk_index`.
Chunk id: `{document_id}:{chunk_index}`.

## Agent run (not persisted)

See the state table in `specs/agent.md`. Only the resulting messages are
stored on the conversation.

## Relationships

- A conversation has many messages and many todos.
- Documents are global for the process.
- A chat turn reads one conversation, optionally writes todos, and reads the
  document index.
