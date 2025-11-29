import { useState } from 'react';
import Upload from './components/Upload';
import DocumentSelector from './components/DocumentSelector';
import Chat from './components/Chat';

function App() {
  const [currentDocumentId, setCurrentDocumentId] = useState<string | undefined>(undefined);

  const handleDocumentReady = (documentId: string) => {
    setCurrentDocumentId(documentId);
  };

  return (
    <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '20px' }}>
      <h1 style={{ textAlign: 'center', marginBottom: '30px', color: '#333' }}>
        LangChain RAG Chatbot
      </h1>
      
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '20px', marginBottom: '20px' }}>
        <div>
          <Upload onUploadSuccess={handleDocumentReady} />
          <DocumentSelector 
            onDocumentSelect={handleDocumentReady} 
            currentDocumentId={currentDocumentId}
          />
        </div>
        <div>
          {currentDocumentId ? (
            <Chat documentId={currentDocumentId} />
          ) : (
            <div
              style={{
                padding: '40px',
                backgroundColor: 'white',
                borderRadius: '8px',
                textAlign: 'center',
                color: '#666',
              }}
            >
              Please upload a PDF or select an existing document to start chatting.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;

