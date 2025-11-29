import { useEffect, useState } from 'react';
import { api, DocumentInfo } from '../api/client';

interface DocumentSelectorProps {
  onDocumentSelect: (documentId: string) => void;
  currentDocumentId?: string;
}

export default function DocumentSelector({ onDocumentSelect, currentDocumentId }: DocumentSelectorProps) {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(currentDocumentId || null);

  useEffect(() => {
    loadDocuments();
  }, []);

  useEffect(() => {
    setSelectedId(currentDocumentId || null);
  }, [currentDocumentId]);

  const loadDocuments = async () => {
    try {
      const docs = await api.listDocuments();
      setDocuments(docs);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load documents');
    } finally {
      setLoading(false);
    }
  };

  const handleSelect = (documentId: string) => {
    setSelectedId(documentId);
    onDocumentSelect(documentId);
  };

  if (loading) {
    return <div style={{ padding: '20px' }}>Loading documents...</div>;
  }

  if (documents.length === 0) {
    return (
      <div style={{ marginBottom: '20px', padding: '20px', backgroundColor: 'white', borderRadius: '8px' }}>
        <h2 style={{ marginBottom: '15px' }}>Select Document</h2>
        <p style={{ color: '#666' }}>No documents available. Please upload a PDF first.</p>
      </div>
    );
  }

  return (
    <div style={{ marginBottom: '20px', padding: '20px', backgroundColor: 'white', borderRadius: '8px' }}>
      <h2 style={{ marginBottom: '15px' }}>Select Document</h2>
      {error && <p style={{ color: 'red', marginBottom: '10px' }}>{error}</p>}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
        {documents.map((doc) => (
          <button
            key={doc.id}
            onClick={() => handleSelect(doc.id)}
            style={{
              padding: '12px',
              backgroundColor: selectedId === doc.id ? '#28a745' : '#f8f9fa',
              color: selectedId === doc.id ? 'white' : '#333',
              border: '1px solid #ddd',
              borderRadius: '4px',
              cursor: 'pointer',
              textAlign: 'left',
            }}
          >
            {doc.name}
            {selectedId === doc.id && ' ✓'}
          </button>
        ))}
      </div>
    </div>
  );
}

