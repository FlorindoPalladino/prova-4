"""
Tests for document endpoints.
"""

import pytest
from app.models.document import Document


def test_create_document(client, auth_headers, test_user):
    """Test creating a new document."""
    document_data = {
        "title": "Test Historical Document",
        "content": "This is test content about historical events.",
        "author": "Test Author",
        "source": "Test Archive",
        "historical_date": "1789",
        "language": "it",
    }

    response = client.post(
        "/api/documents/",
        json=document_data,
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == document_data["title"]
    assert data["author"] == document_data["author"]
    assert data["owner_id"] == test_user.id


def test_get_documents(client, auth_headers, db, test_user):
    """Test retrieving list of documents."""
    # Create test documents
    doc1 = Document(
        title="Document 1",
        content="Content 1",
        owner_id=test_user.id,
        historical_date="1789",
    )
    doc2 = Document(
        title="Document 2",
        content="Content 2",
        owner_id=test_user.id,
        historical_date="1800",
    )
    db.add_all([doc1, doc2])
    db.commit()

    response = client.get("/api/documents/", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_document_by_id(client, auth_headers, db, test_user):
    """Test retrieving a specific document."""
    doc = Document(
        title="Test Document",
        content="Test content",
        owner_id=test_user.id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    response = client.get(f"/api/documents/{doc.id}", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == doc.id
    assert data["title"] == doc.title


def test_update_document(client, auth_headers, db, test_user):
    """Test updating a document."""
    doc = Document(
        title="Original Title",
        content="Original content",
        owner_id=test_user.id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    update_data = {
        "title": "Updated Title",
        "summary": "AI generated summary",
    }

    response = client.put(
        f"/api/documents/{doc.id}",
        json=update_data,
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["summary"] == "AI generated summary"


def test_delete_document(client, auth_headers, db, test_user):
    """Test deleting a document."""
    doc = Document(
        title="To Delete",
        content="Delete me",
        owner_id=test_user.id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    response = client.delete(f"/api/documents/{doc.id}", headers=auth_headers)

    assert response.status_code == 204

    # Verify deletion
    deleted_doc = db.query(Document).filter(Document.id == doc.id).first()
    assert deleted_doc is None


def test_get_document_stats(client, auth_headers, db, test_user):
    """Test retrieving document statistics."""
    # Create test documents
    docs = [
        Document(
            title=f"Doc {i}",
            content=f"Content {i}",
            owner_id=test_user.id,
            historical_date="1789" if i % 2 == 0 else "1800",
            source="Test Archive",
        )
        for i in range(5)
    ]
    db.add_all(docs)
    db.commit()

    response = client.get("/api/documents/stats", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["total_documents"] == 5
    assert "documents_by_period" in data
    assert "documents_by_source" in data


def test_unauthorized_access(client):
    """Test that endpoints require authentication."""
    response = client.get("/api/documents/")
    assert response.status_code == 401
